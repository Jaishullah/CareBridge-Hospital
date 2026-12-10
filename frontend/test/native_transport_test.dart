@TestOn('vm')
library;

import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:dio/dio.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/core/mobile_endpoint.dart';
import 'package:hospital_platform/core/native_session.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  HttpOverrides.global = null; // Allow the in-process loopback fixture.
  test('Retired endpoints discard delayed data and cookies', () async {
    final messenger=TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    final writes=<dynamic>[];
    messenger.setMockMethodCallHandler(vault,(call) async {
      if(call.method=='store') writes.add(call.arguments);
      return null;
    });
    addTearDown(()=>messenger.setMockMethodCallHandler(vault,null));
    final server=await HttpServer.bind(InternetAddress.loopbackIPv4,0);
    addTearDown(()=>server.close(force:true));
    final dio=Dio(BaseOptions(baseUrl:'http://127.0.0.1:${server.port}/api/v1/'));
    bool active=true;
    configureNative(dio,dio.options.baseUrl,active:()=>active);
    addTearDown(()=>dio.close(force:true));
    final incoming=server.first;
    final pending=expectLater(dio.get('private/'),throwsA(isA<DioException>()));
    final request=await incoming;
    active=false;
    request.response.headers.add('set-cookie','sessionid=old; Path=/');
    request.response.write('old patient');
    await request.response.close(); await pending;
    expect(writes,isEmpty);
  });
  test('Self-signed HTTPS fails before sending credentials', () async {
    final tmp=await Directory.systemTemp.createTemp('cb-tls');
    addTearDown(()=>tmp.delete(recursive:true));
    final cert='${tmp.path}/cert.pem',key='${tmp.path}/key.pem';
    final generated=await Process.run('openssl',['req','-x509','-newkey','rsa:2048','-nodes',
      '-days','1','-subj','/CN=localhost','-keyout',key,'-out',cert]);
    expect(generated.exitCode,0);
    final server=await HttpServer.bindSecure(InternetAddress.loopbackIPv4,0,
        SecurityContext()..useCertificateChain(cert)..usePrivateKey(key));
    int requests=0;
    server.listen((request){requests++;request.response.close();});
    addTearDown(()=>server.close(force:true));
    final api=Api(dio:Dio(BaseOptions(baseUrl:'https://127.0.0.1:${server.port}/api/v1/')));
    addTearDown(api.close);
    await expectLater(api.post('auth/login/',{'username':'test','password':'fixture'}),throwsA(isA<ApiError>()));
    expect(requests,0);
  });
  test('A lost write acknowledgement is never replayed automatically',() async {
    final server=await HttpServer.bind(InternetAddress.loopbackIPv4,0);
    int writes=0;
    server.listen((r) async {
      if(r.method=='POST'){writes++;return;}
      r.response.headers.contentType=ContentType.json;
      r.response.write('{"csrfToken":"synthetic"}');
      await r.response.close();
    });
    addTearDown(()=>server.close(force:true));
    final api=Api(dio:Dio(BaseOptions(baseUrl:'http://127.0.0.1:${server.port}/api/v1/',
        receiveTimeout:const Duration(milliseconds:350))));
    addTearDown(api.close);
    await expectLater(api.post('appointments/',{'slot':1}),throwsA(isA<ApiError>().having(
        (e)=>e.message,'message',contains('confirm this change'))));
    expect(writes,1);
  });
  test('A disconnected request reports an error and the same client can retry', () async {
    final reserved = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    final port = reserved.port;
    await reserved.close(force:true);
    final api = Api(dio:Dio(BaseOptions(baseUrl:'http://127.0.0.1:$port/api/v1/')));
    addTearDown(api.close);
    await expectLater(api.get('health/'), throwsA(isA<ApiError>().having(
        (e) => e.message, 'message', contains('Unable to reach'))));
    final restored = await HttpServer.bind(InternetAddress.loopbackIPv4, port);
    addTearDown(() => restored.close(force:true));
    restored.listen((r) async {
      r.response.headers.contentType = ContentType.json;
      r.response.write('{"status":"ok"}');
      await r.response.close();
    });
    expect((await api.get('health/'))['status'], 'ok');
  });
  test('Native session travels with CSRF, survives a new client and is removed on logout', () async {
    final cookies = <String,String>{};
    final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(vault, (MethodCall c) async {
      if (c.method == 'cookies') return cookies.entries.map((e) => '${e.key}=${e.value}').join('; ');
      final args = c.arguments as Map;
      final key = args['name'] as String;
      if (args['value'] == '') { cookies.remove(key); } else { cookies[key] = args['value']; }
      return null;
    });
    addTearDown(() => messenger.setMockMethodCallHandler(vault, null));
    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    addTearDown(() => server.close(force:true));
    final started=Completer<void>(), release=Completer<void>();
    final origin = 'http://127.0.0.1:${server.port}';
    server.listen((r) async {
      final path = r.uri.path;
      final authorized = r.headers.value('cookie')?.contains('sessionid=demo') == true;
      final csrf = r.headers.value('X-CSRFToken') == 'masked' && r.headers.value('origin') == origin &&
          r.headers.value('cookie')?.contains('csrftoken=csrf') == true;
      final out = r.response;
      out.headers.contentType = ContentType.json;
      if (path.endsWith('delayed/')) {
        started.complete(); await release.future;
        out.headers.add('set-cookie','sessionid=stale; Path=/');
      } else if (path.endsWith('me/')) {
        out.headers.add('set-cookie','csrftoken=csrf; Path=/; HttpOnly');
      } else if (path.endsWith('login/') && csrf) {
        out.headers.add('set-cookie','sessionid=demo; Path=/; Max-Age=3600; HttpOnly');
      } else if (path.endsWith('logout/') && csrf && authorized) {
        out.headers.add('set-cookie','sessionid=; Path=/; Max-Age=0');
      } else if (!authorized) { out.statusCode = 403; }
      out.write(jsonEncode({'csrfToken':'masked'}));
      await out.close();
    });
    Api connect() {
      final dio = Dio(BaseOptions(baseUrl:'$origin/api/v1/'));
      configureNative(dio, dio.options.baseUrl);
      return Api(dio:dio);
    }
    final first = connect();
    await first.post('auth/login/');
    first.close();
    final second = connect();
    addTearDown(second.close);
    await second.get('pharmacy/stock/');
    final stale=expectLater(second.get('delayed/'),throwsA(isA<ApiError>()));
    await started.future;
    await second.post('auth/logout/');
    release.complete(); await stale;
    expect(cookies.containsKey('sessionid'),isFalse);
    await expectLater(second.get('pharmacy/stock/'), throwsA(isA<ApiError>()));
  });
}

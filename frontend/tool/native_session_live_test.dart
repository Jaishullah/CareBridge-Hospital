@TestOn('vm')
library;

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
    const origin = 'http://127.0.0.1:8032';
    final password = Platform.environment['MOBILE_PASSWORD']!;
    Api connect() {
      final dio = Dio(BaseOptions(baseUrl:'$origin/api/v1/'));
      configureNative(dio, dio.options.baseUrl);
      return Api(dio:dio);
    }
    final first = connect();
    final details = {'username':'native-patient','password':password,'email':'native@example.invalid',
      'first_name':'Demo','last_name':'Patient'};
    await first.post('auth/register/', details);
    await first.post('auth/logout/');
    await first.post('auth/login/', details);
    first.close();
    final second = connect();
    addTearDown(second.close);
    expect((await second.get('auth/me/'))['user']['username'], 'native-patient');
    await second.get('appointments/');
    await second.post('auth/logout/');
    final staff = {'username':'android-staff','password':password};
    await expectLater(second.post('auth/login/',staff),throwsA(isA<ApiError>()));
    await second.post('auth/login/',{...staff,'otp':Platform.environment['MOBILE_OTP']});
    await second.get('admin/audit/');
    await expectLater(second.get('admin/users/'),throwsA(isA<ApiError>()));
    await second.post('auth/logout/');
    expect((await second.get('auth/me/'))['user'], isNull);
  });
}

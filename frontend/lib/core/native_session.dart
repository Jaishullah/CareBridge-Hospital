import 'dart:io';
import 'package:dio/dio.dart';
import 'mobile_endpoint.dart';

void configureNative(Dio client, String base, {bool Function()? active}) {
  final origin = Uri.parse(base).origin;
  int epoch = 0;
  void requireCurrent(RequestOptions r) {
    if (!(active?.call() ?? true) || r.extra['sessionEpoch'] != epoch) {
      throw StateError('The hospital session changed.');
    }
  }
  client.options.followRedirects = false;
  client.interceptors.add(InterceptorsWrapper(onRequest: (r, h) async {
    try {
      if (r.uri.origin != origin) throw StateError('Unexpected API origin');
      if (['auth/login/', 'auth/logout/', 'auth/register/'].contains(r.path)) epoch++;
      r.extra['sessionEpoch'] = epoch;
      requireCurrent(r);
      final cookies = await vault.invokeMethod<String>('cookies', origin);
      requireCurrent(r);
      if (cookies != null && cookies.isNotEmpty) r.headers['Cookie'] = cookies;
      r.headers['Origin'] = origin;
      h.next(r);
    } catch (e) {
      h.reject(DioException(requestOptions: r, error: e));
    }
  }, onResponse: (response, handler) async {
    try {
      requireCurrent(response.requestOptions);
      for (final line in response.headers['set-cookie'] ?? <String>[]) {
        final c = Cookie.fromSetCookieValue(line);
        if (!['sessionid','csrftoken'].contains(c.name) || c.secure && !origin.startsWith('https:')) continue;
        final expiry = c.maxAge == null ? c.expires :
            DateTime.now().add(Duration(seconds: c.maxAge!));
        requireCurrent(response.requestOptions);
        await vault.invokeMethod('store', {'origin': origin, 'name': c.name,
          'value': c.value, 'until': expiry?.millisecondsSinceEpoch ?? 0});
      }
      handler.next(response);
    } catch (e) {
      handler.reject(DioException(requestOptions: response.requestOptions, error: e));
    }
  }));
}

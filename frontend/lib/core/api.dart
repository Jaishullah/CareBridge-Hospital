import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'mobile_endpoint.dart';
import 'native_stub.dart' if (dart.library.io) 'native_session.dart';

final apiProvider = Provider<Api>((ref) {
  final api = Api();
  ref.onDispose(api.close);
  return api;
});

class ApiError implements Exception {
  final String message;
  final int? status;
  const ApiError(this.message, [this.status]);
  @override
  String toString() => message;
}

/// Same-origin browser requests carry the HttpOnly session cookie automatically.
class Api {
  final Dio client;
  bool _closed = false;
  int _identityVersion = 0;
  Api({Dio? dio})
    : client =
          dio ??
          Dio(
            BaseOptions(
              baseUrl: androidClient && mobileBase.isNotEmpty ? mobileBase : const String.fromEnvironment(
                'API_BASE_URL',
                defaultValue: '/api/v1/',
              ),
              connectTimeout: const Duration(seconds: 12),
              receiveTimeout: const Duration(seconds: 20),
              headers: {'Accept': 'application/json'},
            ),
          ) {
    if (dio == null && androidClient && mobileBase.isNotEmpty) configureNative(client, mobileBase, active: () => !_closed);
  }

  void close() {
    _closed = true;
    client.close(force: true);
  }
  Future<List<int>> imageBytes(String path) async {
    final response=await client.get<List<int>>(path,options:Options(responseType:ResponseType.bytes,headers:{'Accept':'*/*'}));
    return response.data!;
  }

  Future<dynamic> get(String path, {Map<String, dynamic>? query}) =>
      _send('GET', path, query: query);
  Future<dynamic> post(String path, [Map<String, dynamic>? data]) =>
      _send('POST', path, data: data);
  Future<dynamic> patch(String path, [Map<String, dynamic>? data]) =>
      _send('PATCH', path, data: data);
  Future<Uint8List> download(String path,String mimeType) async {
    final bytes=await _send("GET",path,downloadType:mimeType);
    return Uint8List.fromList(List<int>.from(bytes as List));
  }

  Future<dynamic> delete(String path) => _send('DELETE', path);

  Future<dynamic> _send(
    String method,
    String path, {
    String? downloadType,
    Map<String, dynamic>? data,
    Map<String, dynamic>? query,
  }) async {
    if (method == 'POST' && const {'auth/login/', 'auth/logout/', 'auth/register/'}.contains(path)) {
      _identityVersion++;
    }
    final version = _identityVersion;
    void ensureCurrent() {
      if (_closed || version != _identityVersion) throw const ApiError('Your session changed. Reopen the record before continuing.');
    }
    bool sentWrite = false;
    try {
      final headers = <String, dynamic>{};
      if (method != 'GET') {
        final token = await client.get('auth/me/');
        ensureCurrent();
        headers['X-CSRFToken'] = token.data['csrfToken'];
      }
      if(downloadType!=null) headers['Accept']='*/*';
      sentWrite = method != 'GET';
      final result = await client.request(
        path,
        data: data,
        queryParameters: query,
        options: Options(method: method, headers: headers,responseType:downloadType==null?null:ResponseType.bytes),
      );
      ensureCurrent();
      if(downloadType!=null && result.headers.value('content-type')?.split(';').first.trim()!=downloadType) throw const ApiError('Unexpected file type.');
      return result.data;
    } on DioException catch (e) {
      final body = e.response?.data;
      if (body is List && body.isNotEmpty && body.every((item) => item is String)) {
        throw ApiError(body.join(' '), e.response?.statusCode);
      }
      if (body is Map && body.isNotEmpty) {
        final detail = body['detail'] ?? body['error'];
        final message = detail is String
            ? detail
            : body.entries
                  .map(
                    (v) =>
                        '${v.key}: ${v.value is List ? (v.value as List).join(' ') : v.value}',
                  )
                  .join(' ');
        throw ApiError(message, e.response?.statusCode);
      }
      throw ApiError(
        e.type == DioExceptionType.badCertificate
            ? 'Certificate verification failed. Check the trusted hospital address.'
            : sentWrite && e.response == null
            ? 'The server could not confirm this change. Check the current record before submitting again.'
            : e.response == null
            ? 'Unable to reach the hospital server. Please try again.'
            : 'The server could not complete this request.',
        e.response?.statusCode,
      );
    }
  }
}

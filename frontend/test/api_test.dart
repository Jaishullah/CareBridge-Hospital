import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';

void main() {
  test('The API sends the session CSRF token and surfaces a stock validation message', () async {
    final dio = Dio(BaseOptions(baseUrl: 'http://test.invalid/api/v1/'));
    final seen = <String>[];
    dio.interceptors.add(InterceptorsWrapper(onRequest:(request, handler) {
      seen.add(request.path);
      if (request.path == 'auth/me/') {
        handler.resolve(Response(requestOptions:request,data:{'csrfToken':'test-token'}));
        return;
      }
      expect(request.headers['X-CSRFToken'], 'test-token');
      handler.reject(DioException.badResponse(statusCode:400,requestOptions:request,
        response: Response(requestOptions:request,statusCode:400,data:['Insufficient usable stock.'])));
    }));
    final api=Api(dio:dio);
    addTearDown(api.close);
    await expectLater(api.post('pharmacy/orders/1/process/',{'decision':'Dispense'}),
      throwsA(isA<ApiError>().having((e)=>e.message,'message','Insufficient usable stock.').having((e)=>e.status,'status',400)));
    expect(seen,['auth/me/','pharmacy/orders/1/process/']);
  });
}

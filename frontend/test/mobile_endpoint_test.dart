import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/mobile_endpoint.dart';

void main() {
  test('TLS endpoint and restricted debug addresses', () {
    expect(validateEndpoint('https://clinic.example', debug:false), 'https://clinic.example/api/v1/');
    for (final host in ['10.0.2.2', '127.0.0.1', '192.168.1.9']) {
      expect(validateEndpoint('http://$host:8080', debug:true), 'http://$host:8080/api/v1/');
      expect(() => validateEndpoint('http://$host:8080', debug:false), throwsFormatException);
    }
    for (final url in ['http://example.org', 'https://user@clinic.example', 'https://clinic.example/path', '/api/v1/']) {
      expect(() => validateEndpoint(url, debug:true), throwsFormatException);
    }
  });
}

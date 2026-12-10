import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

const vault = MethodChannel('org.carebridge.hospital/session');
const configuredApi = String.fromEnvironment('API_BASE_URL');
bool get androidClient => !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
String mobileBase = '';

String validateEndpoint(String input, {required bool debug}) {
  final u = Uri.tryParse(input.trim());
  if (u == null || !u.hasAuthority || u.host.isEmpty || u.userInfo.isNotEmpty ||
      u.hasQuery || u.hasFragment || !['', '/', '/api/v1', '/api/v1/'].contains(u.path)) {
    throw const FormatException('Enter a server origin or an /api/v1/ URL.');
  }
  final octets = u.host.split('.').map(int.tryParse).toList();
  final ipv4 = octets.length == 4 && octets.every((n) => n != null && n >= 0 && n <= 255);
  final local = u.host == 'localhost' || u.host == '::1' || ipv4 &&
      (octets.first == 10 || octets.first == 127 ||
       octets.first == 192 && octets[1] == 168 ||
       octets.first == 172 && octets[1]! >= 16 && octets[1]! <= 31);
  if (u.scheme != 'https' && !(debug && u.scheme == 'http' && local)) {
    throw const FormatException('HTTPS is required. Debug HTTP requires a private IP or loopback.');
  }
  return u.replace(path: '/api/v1/').toString();
}

import 'package:flutter/services.dart';

Future<bool> saveLabFile(Uint8List bytes, String name, String mimeType) async =>
    await const MethodChannel('org.carebridge.hospital/documents')
        .invokeMethod<bool>('save', {'bytes': bytes, 'name': name, 'type': mimeType}) ?? false;

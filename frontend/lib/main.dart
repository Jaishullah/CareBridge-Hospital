import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'app.dart';
import 'core/mobile_endpoint.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  if (!androidClient) {
    runApp(const ProviderScope(child: CareBridgeApp()));
    return;
  }
  final saved = kDebugMode ? await vault.invokeMethod<String>('endpoint') : null;
  try {
    mobileBase = validateEndpoint(saved ?? configuredApi, debug: kDebugMode);
  } on FormatException {
    mobileBase = '';
  }
  runApp(const MobileRoot());
}

class MobileRoot extends StatefulWidget {
  const MobileRoot({super.key});
  @override
  State<MobileRoot> createState() => _MobileRootState();
}

class _MobileRootState extends State<MobileRoot> {
  bool editing = false;
  @override
  Widget build(BuildContext context) {
    if (mobileBase.isEmpty || editing) {
      return MaterialApp(home: kDebugMode ? ServerSettings(onDone: () => setState(() => editing = false)) :
          const Scaffold(body: Center(child: Text('A secure hospital server must be configured for this build.'))));
    }
    return ProviderScope(key: ValueKey(mobileBase), child: DebugServerAccess(
      open: () => setState(() => editing = true), child: const CareBridgeApp()));
  }
}

class DebugServerAccess extends InheritedWidget {
  final VoidCallback open;
  const DebugServerAccess({super.key, required this.open, required super.child});
  @override
  bool updateShouldNotify(DebugServerAccess oldWidget) => false;
}

class ServerSettings extends StatefulWidget {
  final VoidCallback onDone;
  const ServerSettings({super.key, required this.onDone});
  @override
  State<ServerSettings> createState() => _ServerSettingsState();
}
class _ServerSettingsState extends State<ServerSettings> {
  final address = TextEditingController(text: mobileBase);
  String error = '';
  bool checking = false;
  @override
  void dispose() { address.dispose(); super.dispose(); }
  Future<void> connect() async {
    setState(() {checking = true; error = '';});
    final probe = Dio(BaseOptions(connectTimeout: const Duration(seconds: 8),
        receiveTimeout: const Duration(seconds: 8), followRedirects: false));
    try {
      final base = validateEndpoint(address.text, debug: kDebugMode);
      final r = await probe.get('${base}health/');
      if (r.data is! Map || r.data['status'] != 'ok') throw const FormatException('Unexpected health response.');
      await vault.invokeMethod('setEndpoint', base);
      mobileBase = base;
      if (mounted) widget.onDone();
    } catch (e) {
      if (mounted) setState(() => error = e is FormatException ? e.message : 'Connection failed. Check the address and network.');
    } finally {
      probe.close();
      if (mounted) setState(() => checking = false);
    }
  }
  @override
  Widget build(BuildContext context) => Scaffold(appBar: AppBar(title: const Text('Development server')),
    body: SafeArea(child: ListView(padding: const EdgeInsets.all(24), children: [
      const Text('Enter the HTTPS address supplied by your hospital. For a private test server, connect to its network first.'),
      TextField(keyboardType: TextInputType.url, autocorrect: false, controller: address, decoration: const InputDecoration(labelText: 'Trusted hospital API address')),
      Semantics(liveRegion: true, child: Text(error)), FilledButton(onPressed: checking ? null : connect, child: Text(checking ? 'Connecting…' : 'Test and connect')),
      if (mobileBase.isNotEmpty) TextButton(onPressed: checking ? null : widget.onDone, child: const Text('Cancel')),
    ])));
}

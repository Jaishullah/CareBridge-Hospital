import 'dart:js_interop';

@JS('window.open')
external JSObject? _open(JSString url, JSString target, JSString features);
const canDownloadReport = true;
void downloadReport(int id) {
  final base=const String.fromEnvironment('API_BASE_URL',defaultValue:'/api/v1/');
  final url=Uri.base.resolve(base).resolve('radiology/reports/$id/pdf/');
  if(url.origin!=Uri.base.origin) throw StateError('Report downloads require the authenticated same-origin deployment.');
  _open(url.toString().toJS,'_blank'.toJS,'noopener,noreferrer'.toJS);
}

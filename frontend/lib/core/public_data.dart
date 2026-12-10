import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'api.dart';

typedef RowData = Map<String, dynamic>;
List<RowData> rows(dynamic body) {
  final values = body is Map ? body['results'] : body;
  return values is List
      ? values.map((x) => Map<String, dynamic>.from(x as Map)).toList()
      : [];
}

/// Cancels stale consumers through autoDispose. Successful reference lists stay in
/// memory for the lifetime of the portal to avoid reloading on every navigation.
final publicData = FutureProvider.autoDispose.family<dynamic, String>((
  ref,
  url,
) async {
  final value = await ref.watch(apiProvider).get(url);
  if (url == 'settings/' || url == 'locations/' || url == 'departments/?page_size=4')
    ref.keepAlive();
  return value;
});
String pathFor(String resource, Map<String, String> args) {
  final query = Map.of(args)..removeWhere((k, v) => v.trim().isEmpty);
  return query.isEmpty
      ? resource
      : '$resource?${Uri(queryParameters: query).query}';
}

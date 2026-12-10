import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/features/public.dart';

class BookingApi implements Api {
  final List<Uri> seen = [];

  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    final uri = Uri.parse(path);
    seen.add(uri);
    switch (uri.path) {
      case 'auth/me/':
        return {
          'user': {'id': 7, 'role': 'patient', 'username': 'demo'}
        };
      case 'doctors/9/':
        return {
          'name': 'Dr Example',
          'department_name': 'Medicine',
          'location_name': 'North campus'
        };
      case 'slots/':
        if (uri.queryParameters['page'] == '2') {
          return {'count': 1, 'results': [], 'next': null};
        }
        return {
          'count': 2,
          'results': [
            {'id': 4, 'start': '2035-01-02T09:00:00Z'}
          ],
          'next': 'second'
        };
      default:
        return {'count': 0, 'results': [], 'next': null};
    }
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  test('Date bounds include local midnight and exclude next local midnight',
      () {
    final day = DateTime(2030, 12, 31, 17);
    final bounds = localDayBounds(day);
    expect(DateTime.parse(bounds['start_from']!).toLocal(),
        DateTime(2030, 12, 31));
    expect(DateTime.parse(bounds['start_before']!).toLocal(),
        DateTime(2031, 1, 1));
    expect(DateTime.parse(bounds['start_from']!).isUtc, isTrue);
    expect(localTime('invalid timestamp'), 'Time unavailable');
  });

  testWidgets(
      'Booking clears a stale selection on paging and can return from an empty page',
      (tester) async {
    final api = BookingApi();
    await tester.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(
            home: Scaffold(
                body: SingleChildScrollView(child: BookingPage(id: '9'))))));
    await tester.pumpAndSettle();
    expect(find.text('North campus'), findsOneWidget);
    await tester.tap(find.byType(ChoiceChip));
    await tester.pumpAndSettle();
    final review = find.widgetWithText(FilledButton, 'Review request');
    expect(tester.widget<FilledButton>(review).onPressed, isNotNull);
    await tester.tap(find.text('Later slots'));
    await tester.pumpAndSettle();
    expect(tester.widget<FilledButton>(review).onPressed, isNull);
    await tester.tap(find.text('Earlier slots'));
    await tester.pumpAndSettle();
    expect(find.byType(ChoiceChip), findsOneWidget);
    expect(tester.widget<FilledButton>(review).onPressed, isNull);
    expect(
        api.seen
            .where((uri) => uri.path == 'slots/')
            .every((u) => u.queryParameters['doctor'] == '9'),
        isTrue);
  });
}

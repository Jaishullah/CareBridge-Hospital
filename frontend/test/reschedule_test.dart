import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/core/local_day.dart';
import 'package:hospital_platform/features/account.dart';

class RescheduleFixture implements Api {
  final slotQueries = <Map<String, dynamic>>[];
  final saved = Completer<Map<String, dynamic>>();
  final acknowledge = Completer<void>();

  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'auth/me/') {
      return {
        'user': {'id': 7, 'role': 'patient', 'username': 'fictional'}
      };
    }
    if (path == 'appointments/') {
      return {
        'count': 1,
        'results': [
          {
            'id': 4,
            'doctor': 3,
            'doctor_name': 'Dr Fiction',
            'location_name': 'North',
            'status': 'Confirmed',
            'start': '2034-01-01T10:00:00Z',
            'reference': 'DEMO'
          }
        ]
      };
    }
    if (path == 'slots/') {
      slotQueries.add(query!);
      final second = query['page'] == '2';
      return {
        'count': 2,
        'next': second ? null : 'next',
        'results': [
          {
            'id': second ? 13 : 1,
            'start': second ? '2034-04-03T10:00:00Z' : '2034-04-02T10:00:00Z'
          }
        ]
      };
    }
    return {'count': 0, 'results': []};
  }

  @override
  Future<dynamic> post(String path, [Map<String, dynamic>? data]) async {
    expect(path, 'appointments/4/change/');
    saved.complete(data!);
    await acknowledge.future;
    return {};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  testWidgets(
      'Patient selects a later slot page and waits for write confirmation',
      (t) async {
    final api = RescheduleFixture();
    await t.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(
            home: Scaffold(
                body: SingleChildScrollView(child: DashboardScreen())))));
    await t.pumpAndSettle();
    Future<void> tap(Finder item) async {
      await t.ensureVisible(item);
      await t.tap(item);
      await t.pumpAndSettle();
    }

    await tap(find.text('Reschedule'));
    await tap(find.text('OK'));
    await tap(find.text('Select new appointment time'));
    final dialog = find.byType(AlertDialog).last;
    await tap(
        find.descendant(of: dialog, matching: find.byTooltip('Next page')));
    expect(api.slotQueries.last, containsPair('doctor', '3'));
    for (final entry in localDayBounds(DateTime.now()).entries) {
      expect(api.slotQueries.last[entry.key], entry.value);
    }
    await tap(
        find.descendant(of: dialog, matching: find.byType(ListTile)).first);
    await tap(find.text('Save'));
    expect(await api.saved.future, {'slot': 13});
    await t.binding.handlePopRoute();
    await t.pumpAndSettle();
    expect(find.text('Saving…'), findsOneWidget);
    api.acknowledge.complete();
    await t.pumpAndSettle();
    expect(find.text('Reschedule appointment'), findsNothing);
  });
}

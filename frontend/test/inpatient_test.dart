import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/features/account.dart';

class IpdFixture implements Api {
  final String role;
  IpdFixture(this.role);
  Map<String, dynamic>? capabilities;
  Completer<void>? recordsGate;
  bool failOnce = false;
  final writes = <Map<String, dynamic>>[];
  final urls = <String>[];
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    urls.add('$path?$query');
    if (path == 'auth/me/')
      return {
        'user': {'id': 8, 'role': role, 'username': 'Training', 'location': 1}
      };
    if (path == 'inpatient/workspace/')
      return capabilities ??
          {
            'resources': role == 'housekeeping'
                ? ['turnover']
                : ['beds', 'availability'],
            'actions': role == 'housekeeping'
                ? {
                    'turnover-step': {
                      'turnover': 'id',
                      'step': ['start', 'cleaned'],
                      'reason': 500
                    }
                  }
                : {
                    'set-bed-status': {
                      'bed': 'id',
                      'status': ['operational', 'blocked'],
                      'reason': 500
                    }
                  }
          };
    await recordsGate?.future;
    return {
      'count': 1,
      'results': [
        {
          'id': 1,
          'code': 'Training-bed',
          'state': 'available',
          'campus': 'Training campus',
          'occupied': false,
          'reserved': false,
          'hygiene': 'ready',
          'operational': 'operational',
          'ward': 'East',
          'room_number': '2'
        }
      ]
    };
  }

  @override
  Future<dynamic> post(String path, [Map<String, dynamic>? data]) async {
    writes.add({...?data});
    if (failOnce) {
      failOnce = false;
      throw const ApiError('Confirmation unavailable.');
    }
    return {'id': 1};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Future<void> open(WidgetTester t, IpdFixture api, double width) async {
  t.view.devicePixelRatio = 1;
  t.view.physicalSize = Size(width, 800);
  addTearDown(t.view.resetDevicePixelRatio);
  addTearDown(t.view.resetPhysicalSize);
  await t.pumpWidget(ProviderScope(
      overrides: [apiProvider.overrideWithValue(api)],
      child: const MaterialApp(
          home: Scaffold(
              body: SingleChildScrollView(child: DashboardScreen())))));
  await t.pumpAndSettle();
}

Future<void> press(WidgetTester t, String label) async {
  final f = find.text(label).last;
  await t.ensureVisible(f);
  await t.tap(f);
  await t.pumpAndSettle();
}

void main() {
  for (final scenario in [
    ('transfers', 'accept-transfer', 'transfer'),
    ('discharges', 'depart', 'stay'),
    ('admission-requests', 'admit', 'request')
  ]) {
    testWidgets('Inpatient ${scenario.$2} retains its retry identity',
        (t) async {
      final api = IpdFixture('admissions')..failOnce = true;
      final spec = {
        scenario.$3: 'id',
        if (scenario.$2 == 'depart' || scenario.$2 == 'admit')
          'verified_patient': 'id',
        if (scenario.$2 == 'admit') 'bed': 'id'
      };
      api.capabilities = {
        'resources': [scenario.$1],
        'actions': {scenario.$2: spec}
      };
      await open(t, api, 390);
      final title = {
        'accept-transfer': 'Accept transfer',
        'depart': 'Depart',
        'admit': 'Admit'
      }[scenario.$2]!;
      await press(t, title);
      final boxes = find.byType(TextFormField);
      for (var i = 0; i < boxes.evaluate().length; i++) {
        await t.enterText(boxes.at(i), '1');
      }
      await press(t, title);
      expect(find.text('Confirmation unavailable.'), findsOneWidget);
      await press(t, title);
      expect(api.writes.length, 2);
      expect(api.writes.first['request_key'], api.writes.last['request_key']);
    });
  }
  testWidgets('Changing the bed filter requests the server-calculated state',
      (t) async {
    final api = IpdFixture('bed_manager');
    await open(t, api, 390);
    await press(t, 'All states');
    await press(t, 'Available');
    expect(api.urls.any((url) => url.contains('state: available')), isTrue);
  });
  for (final width in [390.0, 1024.0]) {
    testWidgets('Bed board and validated operational form at $width',
        (t) async {
      final api = IpdFixture('bed_manager');
      await open(t, api, width);
      expect(find.text('Training-bed'), findsOneWidget);
      await press(t, 'Table view');
      expect(find.byType(DataTable), findsOneWidget);
      expect(find.text('Training-bed'), findsOneWidget);
      expect(find.text('Training campus'), findsOneWidget);
      expect(find.text('Unreserved'), findsOneWidget);
      expect(find.text('Ready'), findsOneWidget);
      await press(t, 'Card view');
      await press(t, 'Set bed status');
      await press(t, 'Set bed status');
      expect(api.writes, isEmpty);
      expect(find.textContaining('Enter Bed'), findsOneWidget);
    });
  }
  testWidgets('Bed board shows loading until the records arrive', (t) async {
    final api = IpdFixture('bed_manager')..recordsGate = Completer<void>();
    await t.pumpWidget(ProviderScope(overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(home: Scaffold(body: SingleChildScrollView(child: DashboardScreen())))));
    for (var i = 0; i < 8; i++) {
      await t.pump(const Duration(milliseconds: 20));
    }
    expect(find.byType(LinearProgressIndicator), findsWidgets);
    expect(find.text('Training-bed'), findsNothing);
    api.recordsGate!.complete();
    await t.pumpAndSettle();
    expect(find.text('Training-bed'), findsOneWidget);
  });

  testWidgets('Housekeeping submits the start of an assigned cleaning task', (t) async {
    final api = IpdFixture('housekeeping');
    await open(t, api, 390);
    await press(t, 'Turnover step');
    await t.enterText(find.byType(TextFormField).first, '1');
    await t.enterText(find.byType(TextFormField).last, 'Synthetic cleaning assignment');
    final selection = find.byType(DropdownButtonFormField<String>).last;
    await t.ensureVisible(selection);
    await t.tap(selection);
    await t.pumpAndSettle();
    await press(t, 'Start');
    await press(t, 'Turnover step');
    expect(api.writes.single['step'], 'start');
    expect(api.writes.single['turnover'], 1);
  });

  testWidgets('Housekeeping receives only its turnover tools', (t) async {
    await open(t, IpdFixture('housekeeping'), 390);
    expect(find.text('Turnover step'), findsOneWidget);
    expect(find.text('Authorize discharge'), findsNothing);
    expect(find.text('Pharmacy'), findsNothing);
  });
}

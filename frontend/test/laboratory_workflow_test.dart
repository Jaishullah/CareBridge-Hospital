
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/features/account.dart';

typedef Row = Map<String, dynamic>;

class LaboratoryFixture implements Api {
  LaboratoryFixture(this.role);
  final String role;
  final requests = <Uri>[];
  bool loseConfirmation = false;
  final writes = <(String, Row)>[];
  final responses = <String, dynamic>{};
  Future<dynamic> Function(Uri)? onRead;

  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    final parsed = Uri.parse(path);
    final uri = parsed.replace(queryParameters: {
      ...parsed.queryParameters,
      for (final q in (query ?? {}).entries) q.key: q.value.toString(),
    });
    requests.add(uri);
    if (uri.path == 'auth/me/') {
      return {'user': {'id': 7, 'role': role, 'location': 21, 'username': 'synthetic'}};
    }
    if (uri.path == 'appointments/') {
      return page([{
        'id': 45, 'doctor': 9, 'doctor_name': 'Fictional physician',
        'patient_name': 'Fictional patient', 'location_name': 'Fictional campus',
        'status': 'Confirmed', 'reference': 'DEMO', 'start': '2035-10-30T08:30:00Z',
      }]);
    }
    if (responses.containsKey(uri.path)) return responses[uri.path];
    if (onRead != null) return onRead!(uri);
    return page([]);
  }

  @override
  Future<dynamic> post(String path, [Map<String, dynamic>? data]) async {
    writes.add((path, {...?data}));
    if (loseConfirmation) {
      loseConfirmation = false;
      throw const ApiError('Confirmation unavailable. Check order history.');
    }
    return {'id': 321, 'reference': 'SIM-321'};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Row page(List<Row> rows, {String? next, int? total}) =>
    {'count': total ?? rows.length, 'results': rows, 'next': next, 'previous': null};

Future<void> openWorkspace(WidgetTester t, LaboratoryFixture api, {double width = 390}) async {
  t.view.devicePixelRatio = 1;
  t.view.physicalSize = Size(width, 844);
  addTearDown(t.view.resetDevicePixelRatio);
  addTearDown(t.view.resetPhysicalSize);
  await t.pumpWidget(ProviderScope(overrides: [apiProvider.overrideWithValue(api)],
      child: const MaterialApp(home: Scaffold(body: SingleChildScrollView(child: DashboardScreen())))));
  await t.pumpAndSettle();
}

Future<void> tapText(WidgetTester t, String label) async {
  final f = find.text(label).last;
  await t.ensureVisible(f);
  await t.tap(f);
  await t.pumpAndSettle();
}

void main() {
  testWidgets('Technician records a campus quality incident from the phone layout',(t) async {
    final api = LaboratoryFixture('lab_tech');
    await openWorkspace(t,api);
    await tapText(t,'Quality incidents');
    await tapText(t,'Record quality incident');
    await t.enterText(find.widgetWithText(TextFormField,'Nonconformity or incident'),'Synthetic label mismatch');
    await tapText(t,'Save');
    expect(api.writes.single.$1,'laboratory/quality-incidents/');
    expect(api.writes.single.$2['description'],'Synthetic label mismatch');
  });
  testWidgets('Technician can select the overdue work queue',(t) async {
    final api=LaboratoryFixture('lab_tech');
    await openWorkspace(t,api);
    await tapText(t,'All work');
    await tapText(t,'Overdue');
    expect(api.requests.any((uri)=>uri.path=='laboratory/worklist/' && uri.queryParameters['queue']=='overdue'),isTrue);
  });
  for (final width in [390.0, 1080.0]) {
    testWidgets('Doctor reviews order and retries the original submission at width $width', (t) async {
      final api = LaboratoryFixture('doctor')..loseConfirmation = true;
      api.responses['laboratory/tests/'] = page([
        {'id': 12, 'name': 'Fictional test', 'code': 'SIM', 'campus': 21, 'campus_name': 'East'}
      ]);
      await openWorkspace(t, api, width: width);
      await tapText(t, 'Order laboratory tests');
      await tapText(t, 'Review order');
      expect(find.text('Choose at least one test or panel.'), findsOneWidget);
      await tapText(t, 'Add test');
      await tapText(t, 'SIM · Fictional test · East');
      await tapText(t, 'Review order');
      expect(api.writes, isEmpty);
      await tapText(t, 'Submit order');
      expect(find.text('Confirmation unavailable. Check order history.'), findsOneWidget);
      await tapText(t, 'Submit order');
      expect(api.writes.length, 2);
      expect(api.writes.last.$1, 'laboratory/orders/');
      expect(api.writes.last.$2['appointment'], 45);
      expect(api.writes.last.$2['tests'], [12]);
      expect(api.writes.last.$2['request_key'], isNotEmpty);
      expect(api.writes.last.$2, api.writes.first.$2);
      expect(t.takeException(), isNull);
    });
  }
  testWidgets('Patient dashboard offers laboratory results without an ordering action', (t) async {
    final api = LaboratoryFixture('patient');
    await openWorkspace(t, api);
    await tapText(t, 'Laboratory results');
    expect(find.text('Order laboratory tests'), findsNothing);
    expect(api.requests.any((u) => u.path.startsWith('laboratory/')), isTrue);
    expect(t.takeException(), isNull);
  });
}

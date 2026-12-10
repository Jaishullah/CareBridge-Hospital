import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/features/account.dart';

class ChartApi implements Api {
  final String role;
  ChartApi(this.role);
  final writes = <Map<String, dynamic>>[];
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'auth/me/')
      return {
        'user': {'id': 8, 'role': role}
      };
    return {
      'patient': 'Synthetic patient',
      'campus': 'Demo campus',
      'doctor': 'Demo doctor',
      'appointment': 'Synthetic reference',
      'can_open': false,
      'medication_snapshot':'test-revision',
      'previous': [],
      'radiology_reports':[{'procedure':'Training CT','version':2,'accession':'TEST','findings':'Training finding','impression':'Training impression'}],
      'findings': [],
      'prescriptions': [],
      'visit': {
        'started': '2026-01-01T10:00:00Z',
        'signed': role == 'patient' ? '2026-01-01T10:10:00Z' : null,
        'entries': [],
        'revision': writes.length,
        'export_allowed': false
      }
    };
  }

  @override
  Future<dynamic> post(String path, [Map<String, dynamic>? data]) async {
    writes.add({'path': path, ...?data});
    return {'revision': writes.length};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  Future<void> open(WidgetTester tester, ChartApi api) async {
    await tester.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(
            home: Scaffold(
                body: SingleChildScrollView(
                    child: EhrChart(appointment: '7'))))));
    await tester.pumpAndSettle();
  }

  testWidgets('visible radiology report opens in the encounter chart',(tester) async {
    await open(tester,ChartApi('doctor'));
    final title=find.text('Radiology reports');
    await tester.ensureVisible(title);
    await tester.tap(title);
    await tester.pumpAndSettle();
    expect(find.text('Training CT · version 2'),findsOneWidget);
    expect(find.textContaining('Training impression'),findsOneWidget);
  });
  testWidgets('doctor records a note at the revision displayed',
      (tester) async {
    final api = ChartApi('doctor');
    await open(tester, api);
    final button = find.text('Clinical note');
    await tester.ensureVisible(button);
    await tester.tap(button);
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextFormField).first, 'Synthetic note');
    await tester.enterText(find.byType(TextFormField).last, 'Fictional detail');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(api.writes.single, {
      'path': 'ehr/appointments/7/entries/',
      'revision': 0,
      'kind': 'note',
      'fields': {'subject': 'Synthetic note', 'detail': 'Fictional detail'}
    });
  });
  testWidgets('patient can authorize export and cannot create notes',
      (tester) async {
    final api = ChartApi('patient');
    await open(tester, api);
    expect(find.text('Clinical note'), findsNothing);
    await tester.tap(find.text('Authorize export'));
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Authorize export'));
    await tester.pumpAndSettle();
    expect(api.writes.single, {
      'path': 'ehr/appointments/7/consent/',
      'revision': 0,
      'granted': true
    });
  });
  testWidgets('phone chart submits reconciliation against the displayed snapshot', (tester) async {
    tester.view.physicalSize=const Size(390,844);
    tester.view.devicePixelRatio=1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final api=ChartApi('doctor');
    await open(tester,api);
    final section=find.text('Medication reconciliation');
    await tester.ensureVisible(section);
    await tester.tap(section);
    await tester.pumpAndSettle();
    final start=find.text('Record medication review');
    await tester.ensureVisible(start);
    await tester.tap(start);
    await tester.pumpAndSettle();
    await tester.tap(find.byType(DropdownButtonFormField<String>).last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('discrepancy').last);
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextFormField).last,'Synthetic discrepancy');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(api.writes.single,{'path':'ehr/appointments/7/medication-reviews/','revision':0,'snapshot':'test-revision',
      'outcome':'discrepancy','explanation':'Synthetic discrepancy'});
    expect(tester.takeException(),isNull);
  });

  testWidgets('patient chart exposes no clinician document write or assignment controls',(tester) async {
    await open(tester,ChartApi('patient'));
    final section=find.text('Clinical documents');
    await tester.ensureVisible(section);await tester.tap(section);await tester.pumpAndSettle();
    expect(find.text('Create document'),findsNothing);
    expect(find.text('Nursing assignments'),findsNothing);
    expect(find.text('Assign nurse'),findsNothing);
  });

}

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hospital_platform/features/account.dart';
import 'package:hospital_platform/core/api.dart';

class PharmacyFixture implements Api {
  final String role;
  final queries = <String>[];
  final stockFilters = <Map<String, dynamic>?>[];
  PharmacyFixture([this.role = 'pharmacist']);
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    queries.add(path);
    if (path == 'pharmacy/stock/') stockFilters.add(query);
    if (path == 'pharmacy/dashboard/')
      return {'low_stock_lines': 17, 'recent_movements': []};
    if (path == 'auth/me/')
      return {
        'user': {'id': 2, 'role': role, 'location': 1, 'username': 'demo'}
      };
    return {'count': 0, 'results': [], 'next': null};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  testWidgets('Campus auditor opens a read-only audit workspace', (tester) async {
    final api = PharmacyFixture('auditor');
    await tester.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(home: Scaffold(
            body: SingleChildScrollView(child: DashboardScreen())))));
    await tester.pumpAndSettle();
    expect(find.text('Campus audit workspace'), findsOneWidget);
    expect(find.text('No audit events in your scope.'), findsOneWidget);
    expect(find.text('Directory management'), findsNothing);
    expect(find.text('Schedule'), findsNothing);
    expect(find.text('Pharmacy'), findsNothing);
    expect(api.queries.any((path) => path.startsWith('admin/audit/')), isTrue);
  });

  for (final width in [375, 1200]) {
    testWidgets('Pharmacist opens inventory and receipt at ${width}px',
        (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = Size(width.toDouble(), 900);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetPhysicalSize);
      await tester.pumpWidget(ProviderScope(
          overrides: [apiProvider.overrideWithValue(PharmacyFixture())],
          child: const MaterialApp(
              home: Scaffold(
                  body: SingleChildScrollView(child: DashboardScreen())))));
      await tester.pumpAndSettle();
      expect(find.text('Pharmacy workspace'), findsOneWidget);
      await tester.tap(find.text('Inventory'));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Receive stock'));
      await tester.tap(find.text('Receive stock'));
      await tester.pumpAndSettle();
      expect(find.text('Batch number'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets(
      'Technician reads live totals and purchase requests without clinical queue',
      (tester) async {
    final api = PharmacyFixture('pharmacy_tech');
    await tester.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(
            home: Scaffold(
                body: SingleChildScrollView(child: DashboardScreen())))));
    await tester.pumpAndSettle();
    expect(find.text('17'), findsOneWidget);
    expect(find.text('Prescriptions'), findsNothing);
    await tester.ensureVisible(find.text('Pharmacy operations'));
    await tester.tap(find.text('Pharmacy operations'));
    await tester.pumpAndSettle();
    expect(api.queries, contains('pharmacy/purchases/'));
    expect(find.text('Request purchase'), findsOneWidget);
    expect(find.text('Approve purchase'), findsNothing);
    await tester.ensureVisible(find.text('Transfers'));
    await tester.tap(find.text('Transfers'));
    await tester.pumpAndSettle();
    expect(api.queries, contains('pharmacy/transfers/'));
    expect(find.text('Request transfer'), findsNothing);
  });

  testWidgets('Manager can open transfer request with two store endpoints',
      (tester) async {
    final api = PharmacyFixture('pharmacy_manager');
    await tester.pumpWidget(ProviderScope(
        overrides: [apiProvider.overrideWithValue(api)],
        child: const MaterialApp(
            home: Scaffold(
                body: SingleChildScrollView(child: DashboardScreen())))));
    await tester.pumpAndSettle();
    for (final label in [
      'Pharmacy operations',
      'Transfers',
      'Request transfer'
    ]) {
      await tester.ensureVisible(find.text(label));
      await tester.tap(find.text(label));
      await tester.pumpAndSettle();
    }
    expect(find.text('Destination store'), findsOneWidget);
    expect(find.text('Source batch'), findsOneWidget);
    await tester.ensureVisible(find.text('Select source batch'));
    await tester.tap(find.text('Select source batch'));
    await tester.pumpAndSettle();
    expect(api.stockFilters.last, containsPair('filter', 'usable'));
    expect(tester.takeException(), isNull);
  });
}

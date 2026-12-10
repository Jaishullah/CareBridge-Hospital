import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hospital_platform/app.dart';
import 'package:hospital_platform/main.dart' show DebugServerAccess;
import 'package:hospital_platform/core/api.dart';

class FixtureApi implements Api {
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'auth/me/') return {'user': null, 'csrfToken': 'test'};
    if (path == 'settings/') return {'name': 'CareBridge Hospital'};
    return {'count': 0, 'results': [], 'next': null};
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  testWidgets('Phone debug navigation at 160% text', (tester) async {
    tester.view.devicePixelRatio=1;
    tester.view.physicalSize=const Size(375,800);
    tester.platformDispatcher.textScaleFactorTestValue=1.6;
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    bool opened=false;
    await tester.pumpWidget(ProviderScope(overrides:[apiProvider.overrideWithValue(FixtureApi())],
        child:DebugServerAccess(open:()=>opened=true,child:const CareBridgeApp())));
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Open navigation menu'));
    await tester.pumpAndSettle();
    expect(find.widgetWithText(ListTile,'Find a doctor'),findsOneWidget);
    await tester.tap(find.widgetWithText(ListTile,'Development server'));
    await tester.pumpAndSettle();
    expect(opened,isTrue);
    expect(tester.takeException(),isNull);
  });
  for (final width in [375, 768, 1024, 1440]) {
    testWidgets('Patient homepage and directory at ${width}px', (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = Size(width.toDouble(), 900);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetPhysicalSize);
      await tester.pumpWidget(
        ProviderScope(
          overrides: [apiProvider.overrideWithValue(FixtureApi())],
          child: const CareBridgeApp(),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Find the right care team.'), findsOneWidget);
      expect(tester.takeException(), isNull);
      final cta = find.text('Book an appointment');
      await tester.ensureVisible(cta);
      await tester.tap(cta);
      await tester.pumpAndSettle();
      expect(
        find.text('No matches. Try a different search or location.'),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
    });
  }
}

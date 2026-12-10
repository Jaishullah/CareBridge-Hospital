import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:hospital_platform/core/api.dart';
import 'package:hospital_platform/features/account.dart';

class LoginFixture implements Api {
  @override
  Future<dynamic> post(String path, [Map<String,dynamic>? data]) async =>
      {'user': {'id':7, 'role':'patient'}};
  @override
  Future<dynamic> get(String path, {Map<String,dynamic>? query}) async =>
      throw const ApiError('Server offline after confirmed login');
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main(){
  testWidgets('Confirmed login survives a failed follow-up read', (tester) async {
    final router = GoRouter(routes:[
      GoRoute(path:'/',builder:(_,__)=>const Scaffold(body:SingleChildScrollView(child:AuthScreen()))),
      GoRoute(path:'/dashboard',builder:(_,__)=>const Text('Dashboard destination')),
    ]);
    addTearDown(router.dispose);
    await tester.pumpWidget(ProviderScope(overrides:[apiProvider.overrideWithValue(LoginFixture())],
        child:MaterialApp.router(routerConfig:router)));
    await tester.pumpAndSettle();
    await tester.enterText(find.byKey(const ValueKey('username')),'fictional');
    await tester.enterText(find.byKey(const ValueKey('password')),'test-only');
    final submit = find.widgetWithText(FilledButton,'Sign in');
    await tester.ensureVisible(submit);
    await tester.tap(submit); await tester.pumpAndSettle();
    expect(find.text('Dashboard destination'),findsOneWidget);
  });
}

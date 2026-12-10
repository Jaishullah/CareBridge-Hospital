import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../account.dart';
export '../account.dart' show sessionProvider;

final accountRoutes = <GoRoute>[
  GoRoute(path: '/ehr/:appointment', builder: (context, state) =>
    EhrChart(key: ValueKey(state.uri.path), appointment: state.pathParameters['appointment']!)),
  GoRoute(
      path: '/login',
      builder: (context, state) => AuthScreen(
          key: const ValueKey('login'),
          next: state.uri.queryParameters['next'])),
  GoRoute(
      path: '/register',
      builder: (context, state) => AuthScreen(
          key: const ValueKey('register'),
          register: true,
          next: state.uri.queryParameters['next'])),
  GoRoute(
      path: '/dashboard', builder: (context, state) => const DashboardScreen()),
  GoRoute(path: '/profile', builder: (context, state) => const ProfileScreen()),
  GoRoute(
      path: '/verify',
      builder: (context, state) => VerificationScreen(
          uid: state.uri.queryParameters['uid'],
          token: state.uri.queryParameters['token'])),
  GoRoute(
      path: '/password-reset',
      builder: (context, state) => PasswordResetScreen(
          uid: state.uri.queryParameters['uid'],
          token: state.uri.queryParameters['token'])),
];

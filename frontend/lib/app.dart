import 'package:flutter/foundation.dart';
import 'main.dart' show DebugServerAccess;
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'core/public_data.dart';
import 'features/account/routes.dart';
import 'features/public.dart';
import 'ui/design.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final router = GoRouter(
    routes: [
      for (final page in <GoRoute>[
        GoRoute(path: '/', builder: (c, s) => const HomePage()),
        GoRoute(
          path: '/doctors',
          builder: (c, s) => DirectoryPage(
            key: ValueKey(s.uri.toString()),
            kind: 'doctors',
            initial: s.uri.queryParameters['search'] ?? '',
            department: s.uri.queryParameters['department'] ?? '',
            initialLocation: s.uri.queryParameters['location'] ?? '',
          ),
        ),
        GoRoute(
          path: '/departments',
          builder: (c, s) => const DirectoryPage(kind: 'departments'),
        ),
        GoRoute(
          path: '/doctors/:id',
          builder: (c, s) => DoctorPage(id: s.pathParameters['id']!),
        ),
        GoRoute(
          path: '/departments/:id',
          builder: (c, s) => DepartmentPage(id: s.pathParameters['id']!),
        ),
        GoRoute(
          path: '/book/:id',
          builder: (c, s) => BookingPage(id: s.pathParameters['id']!),
        ),
        GoRoute(path: '/locations', builder: (c, s) => const LocationsPage()),
        GoRoute(path: '/contact', builder: (c, s) => const ContactPage()),
        for (final kind in ['pages', 'articles']) ...[
          GoRoute(
            path: '/$kind',
            builder: (c, s) => ContentPage(kind: kind),
          ),
          GoRoute(
            path: '/$kind/:id',
            builder: (c, s) =>
                ContentPage(kind: kind, id: s.pathParameters['id']!),
          ),
        ],
        ...accountRoutes,
      ])
        GoRoute(
          path: page.path,
          builder: (context, state) =>
              HospitalShell(child: page.builder!(context, state)),
        ),
    ],
    errorBuilder: (c, s) => Scaffold(
      body: Center(
        child: FilledButton(
          onPressed: () => c.go('/'),
          child: const Text('Page unavailable · Return home'),
        ),
      ),
    ),
  );
  ref.onDispose(router.dispose);
  return router;
});

class CareBridgeApp extends ConsumerWidget {
  const CareBridgeApp({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final settings = ref.watch(publicData('settings/')).asData?.value;
    return MaterialApp.router(
      debugShowCheckedModeBanner: false,
      title: settings?['name'] ?? 'CareBridge Hospital',
      theme: appTheme(settings is RowData ? settings : null),
      routerConfig: ref.watch(appRouterProvider),
      supportedLocales: const [Locale('en')],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
    );
  }
}

class HospitalShell extends ConsumerWidget {
  final Widget child;
  const HospitalShell({super.key, required this.child});
  static const nav = {
    'Find a doctor': '/doctors',
    'Departments': '/departments',
    'Locations': '/locations',
    'Visitor guide': '/pages',
  };
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final width = MediaQuery.sizeOf(context).width;
    final path=GoRouterState.of(context).uri.path;
    bool current(String href)=>path==href || (href!='/' && path.startsWith('$href/'));
    final data = ref.watch(publicData('settings/')).asData?.value;
    final name = data?['name']?.toString() ?? 'CareBridge Hospital';
    final logo = data?['logo_url']?.toString() ?? '';
    final user = ref.watch(sessionProvider).asData?.value;
    final logged = user != null;
    final staffWorkspace = user != null && user['role'] != 'patient' &&
        (path == '/dashboard' || path.startsWith('/ehr/'));
    final portal = logged ? 'My dashboard' : 'Sign in';
    final serverSettings = kDebugMode ? context.getInheritedWidgetOfExactType<DebugServerAccess>()?.open : null;
    void open(String path) => context.go(path);
    return Scaffold(
      appBar: AppBar(
        toolbarHeight: 68,
        backgroundColor: Colors.white,
        surfaceTintColor: Colors.white,
        titleSpacing: width < 940 ? 0 : 24,
        centerTitle: false,
        title: InkWell(
          onTap: () => open('/'),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (logo.startsWith('https://'))
                Image.network(
                  logo,
                  width: 32,
                  height: 32,
                  errorBuilder: (_, __, ___) =>
                      const Icon(Icons.local_hospital),
                )
              else
                const Icon(
                  Icons.local_hospital,
                  color: AppColors.teal,
                  size: 30,
                ),
              const SizedBox(width: 7),
              Flexible(
                child: Text(
                  name,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: width < 600 ? 16 : 21,
                    fontWeight: FontWeight.w700,
                    color: AppColors.navy,
                  ),
                ),
              ),
            ],
          ),
        ),
        actions: [
          if (width >= 940 && serverSettings != null)
            IconButton(icon: const Icon(Icons.dns_outlined), tooltip: 'Development server', onPressed: serverSettings),
          if (width >= 940)
            for (final link in nav.entries)
              Semantics(selected:current(link.value),child:TextButton(
                style:TextButton.styleFrom(backgroundColor:current(link.value)?AppColors.pale:null),
                onPressed: () => open(link.value),
                child: Text(link.key),
              )),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8),
            child: OutlinedButton(
              onPressed: () => open(logged ? '/dashboard' : '/login'),
              child: Text(portal),
            ),
          ),
        ],
      ),
      drawer: width >= 940
          ? null
          : Drawer(
              child: SafeArea(
                child: ListView(
                  children: [
                    ListTile(title: Text(name, style: AppTypography.title)),
                    if (serverSettings != null)
                      ListTile(leading: const Icon(Icons.dns_outlined), title: const Text('Development server'),
                        onTap: () { Navigator.pop(context); serverSettings(); }),
                    for (final l in {
                      'Home': '/',
                      ...nav,
                      'Health library': '/articles',
                      'Contact': '/contact',
                    }.entries)
                      ListTile(
                        title: Text(l.key),
                        selected:current(l.value),
                        onTap: () {
                          Navigator.pop(context);
                          open(l.value);
                        },
                      ),
                  ],
                ),
              ),
            ),
      body: SingleChildScrollView(
        key: ValueKey(GoRouterState.of(context).uri.path),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            child,
            if (!staffWorkspace) ColoredBox(
              color: AppColors.navy,
              child: PageBody(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      name,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const Text(
                      'Demonstration hospital · Fictional records only',
                      style: TextStyle(color: Colors.white70),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      children: [
                        for (final l in {
                          'Patient information': '/pages',
                          'Health library': '/articles',
                          'Contact us': '/contact',
                          'Patient portal': '/dashboard',
                        }.entries)
                          TextButton(
                            style: TextButton.styleFrom(
                              foregroundColor: Colors.white,
                            ),
                            onPressed: () => open(l.value),
                            child: Text(l.key),
                          ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

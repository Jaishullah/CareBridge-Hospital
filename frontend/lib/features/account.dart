import 'dart:typed_data';
import 'dart:convert';
import '../core/request_key.dart';
import '../core/lab_file.dart';
import '../core/report_download.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../core/api.dart';
import '../core/local_day.dart';
import '../ui/design.dart';

part 'account/dashboard.dart';
part 'account/laboratory.dart';
part 'account/laboratory_order.dart';
part 'account/laboratory_operations.dart';
part 'inpatient/workspace.dart';
part 'nursing/workspace.dart';
part 'radiology/workspace.dart';
part 'emergency/workspace.dart';
part 'account/ehr.dart';
part 'account/ehr_workflows.dart';
part 'account/pharmacy.dart';
part 'account/pharmacy_operations.dart';
part 'account/pharmacy_reports.dart';
part 'account/lookup.dart';
part 'account/forms.dart';
part 'account/verification.dart';
part 'account/admin.dart';

typedef Json = Map<String, dynamic>;

final sessionProvider = FutureProvider<Json?>((ref) async {
  final response = await ref.watch(apiProvider).get('auth/me/');
  return response['user'] as Json?;
});

final _resource = FutureProvider.autoDispose.family<Json, String>((ref, url) async {
  final uri = Uri.parse(url);
  final value = await ref.watch(apiProvider).get(
    uri.path,
    query: uri.queryParameters.isEmpty ? null : uri.queryParameters,
  );
  return Map<String, dynamic>.from(value as Map);
});

List<Json> _rows(Json response) => (response['results'] as List? ?? [])
    .map((row) => Map<String, dynamic>.from(row as Map)).toList();

String _url(String path, Map<String, dynamic> parameters) =>
    Uri(path: path, queryParameters: {
      for (final entry in parameters.entries)
        if (entry.value != null && entry.value.toString().isNotEmpty)
          entry.key: entry.value.toString(),
    }).toString();

String _error(Object error) {
  final message = error.toString().replaceFirst(RegExp(r'^Exception: '), '');
  return message.length <= 420 ? message : 'The server could not complete the request. Refresh the page and try again.';
}

String _date(DateTime value) => [
  value.year.toString(), value.month.toString().padLeft(2, '0'),
  value.day.toString().padLeft(2, '0'),
].join('-');

String _when(dynamic value) {
  final instant = DateTime.tryParse(value?.toString() ?? '')?.toLocal();
  if (instant == null) return 'Time unavailable';
  return '${_date(instant)} · ${instant.hour.toString().padLeft(2, '0')}:${instant.minute.toString().padLeft(2, '0')}';
}

class _PageFrame extends StatelessWidget {
  final String title;
  final String description;
  final Widget child;
  final double maxWidth;
  const _PageFrame(this.title, this.description, this.child, {this.maxWidth = 1080});
  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.topCenter,
    child: ConstrainedBox(
      constraints: BoxConstraints(maxWidth: maxWidth),
      child: Padding(
        padding: EdgeInsets.symmetric(horizontal: MediaQuery.sizeOf(context).width < 600 ? 16 : 28, vertical: 28),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          mainAxisSize: MainAxisSize.min,
          children: [
              Semantics(header: true, child: Text(title, style: AppTypography.title)),
              const SizedBox(height: 8),
              Text(description, style: AppTypography.body),
              const SizedBox(height: 20),
              child,
          ],
        ),
      ),
    ),
  );
}

class _Panel extends StatelessWidget {
  final Widget child;
  const _Panel(this.child);
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: Panel(padding: 18, child: child),
  );
}

class _Notice extends StatelessWidget {
  final String message;
  final VoidCallback? retry;
  const _Notice(this.message, {this.retry});
  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Wrap(spacing: 8, crossAxisAlignment: WrapCrossAlignment.center, children: [
        Text(message), if (retry != null) TextButton(onPressed: retry, child: const Text('Try again')),
      ]),
    ),
  );
}

class _Data extends ConsumerWidget {
  final String url;
  final Widget Function(Json) builder;
  const _Data(this.url, this.builder);
  @override
  Widget build(BuildContext context, WidgetRef ref) => ref.watch(_resource(url)).when(
    data: builder,
    error: (error, _) => _Notice(_error(error), retry: () => ref.invalidate(_resource(url))),
    loading: () => const LinearProgressIndicator(semanticsLabel: 'Loading records'),
  );
}

class _Pager extends StatelessWidget {
  final Json data;
  final int page;
  final ValueChanged<int> changed;
  const _Pager(this.data, this.page, this.changed);
  @override
  Widget build(BuildContext context) => Wrap(
    alignment: WrapAlignment.end, crossAxisAlignment: WrapCrossAlignment.center, spacing: 8,
    children: [
      Text('${data['count']} records · Page $page'),
      IconButton(tooltip: 'Previous page', onPressed: page > 1 ? () => changed(page - 1) : null, icon: const Icon(Icons.chevron_left)),
      IconButton(tooltip: 'Next page', onPressed: data['next'] != null ? () => changed(page + 1) : null, icon: const Icon(Icons.chevron_right)),
    ],
  );
}

bool _localRoute(String? value) {
  if (value == null) return false;
  final uri = Uri.tryParse(value);
  return uri != null && !uri.hasScheme && !uri.hasAuthority && value.startsWith('/') && !value.contains('\\');
}

class AuthScreen extends ConsumerStatefulWidget {
  final bool register;
  final String? next;
  const AuthScreen({super.key, this.register = false, this.next});
  @override
  ConsumerState<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends ConsumerState<AuthScreen> {
  final _key = GlobalKey<FormState>();
  final fields = <String, String>{};
  bool busy = false;
  String? message;

  Widget field(String name, String label, {bool secret = false, bool optional = false}) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: TextFormField(
      key: ValueKey(name), obscureText: secret,
      autocorrect: false, enableSuggestions: !secret,
      keyboardType: name == 'email' ? TextInputType.emailAddress : TextInputType.text,
      decoration: InputDecoration(labelText: label, border: const OutlineInputBorder()),
      validator: (value) => !optional && (value ?? '').trim().isEmpty ? 'Enter $label' : null,
      onSaved: (value) => fields[name] = secret ? (value ?? '') : (value ?? '').trim(),
    ),
  );

  Future<void> submit() async {
    if (!(_key.currentState?.validate() ?? false)) return;
    _key.currentState!.save();
    setState(() { busy = true; message = null; });
    try {
      final data = Map<String, dynamic>.from(fields)..removeWhere((key,value) => key == 'otp' && value == '');
      final result = await ref.read(apiProvider).post(widget.register ? 'auth/register/' : 'auth/login/', data);
      if (result['verification_required'] == true) {
        if (mounted) {
          setState(() => message = 'Check your email for a verification link before signing in.');
        }
        return;
      }
      ref.invalidate(sessionProvider);
      ref.invalidate(_resource);
      ref.invalidate(_appointmentLookup);
      final user = result['user'];
      if (!mounted) return;
      if (user == null) {
        setState(() => message = 'Your account was created. Verify your email if prompted, then sign in.');
      } else {
        context.go(_localRoute(widget.next) ? widget.next! : '/dashboard');
      }
    } catch (error) { if (mounted) setState(() => message = _error(error)); }
    finally { if (mounted) setState(() => busy = false); }
  }

  @override
  Widget build(BuildContext context) {
    final alternate = Uri(path: widget.register ? '/login' : '/register',
        queryParameters: widget.next == null ? null : {'next': widget.next}).toString();
    return _PageFrame(widget.register ? 'Create a patient account' : 'Sign in',
      widget.register ? 'Use fictional contact details for this demonstration.' : 'Access appointments and your hospital workspace.',
      _Panel(Form(key: _key, child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        if (widget.register) ...[field('first_name','First name'), field('last_name','Last name'), field('email','Email address')],
        field('username','Username'), field('password','Password', secret: true),
        if (!widget.register) field('otp','Authenticator code (if enabled)', optional: true),
        if (message != null) _Notice(message!),
        FilledButton(onPressed: busy ? null : submit, child: Text(busy ? 'Please wait…' : widget.register ? 'Create account' : 'Sign in')),
        TextButton(onPressed: busy ? null : () => context.go(alternate), child: Text(widget.register ? 'Already registered? Sign in' : 'Create patient account')),
        if (!widget.register) TextButton(onPressed: () => context.go('/password-reset'), child: const Text('Forgot password?')),
        TextButton(onPressed: () => context.go('/verify'), child: const Text('Resend verification email')),
      ]))), maxWidth: 560);
  }
}

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) => ref.watch(sessionProvider).when(
    loading: () => const LinearProgressIndicator(semanticsLabel: 'Loading records'),
    error: (error, _) => _Notice(_error(error), retry: () => ref.invalidate(sessionProvider)),
    data: (user) => user == null ? const AuthScreen(next:'/profile') : _PageFrame('Account settings',
      'Manage your contact information and password.', Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _Panel(Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('${user['first_name']} ${user['last_name']}', style: Theme.of(context).textTheme.titleLarge),
          Text('${user['email']}'), Text('Username: ${user['username']}'),
          Wrap(spacing:8, children:[
            TextButton(onPressed: () async {
              final saved = await _edit(context, ref, 'Edit profile', 'auth/profile/', [
                _Field('first_name','First name'), _Field('last_name','Last name'), _Field('email','Email address'),
              ], original:user, patch:true);
              if (saved && context.mounted) ref.invalidate(sessionProvider);
            }, child: const Text('Edit profile')),
            TextButton(onPressed:()=>_edit(context,ref,'Change password','auth/password/',[
              _Field('old_password','Current password', secret:true), _Field('password','New password', secret:true),
            ]),child:const Text('Change password')),
          ]),
        ])),
        Align(alignment: Alignment.centerLeft,child: OutlinedButton(onPressed:()=>context.go('/dashboard'),child:const Text('Back to dashboard'))),
      ]), maxWidth:760)
  );
}

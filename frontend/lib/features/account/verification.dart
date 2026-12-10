part of '../account.dart';

class VerificationScreen extends ConsumerStatefulWidget {
  final String? uid, token;
  const VerificationScreen({super.key, this.uid, this.token});

  @override
  ConsumerState<VerificationScreen> createState() => _VerificationState();
}

class _VerificationState extends ConsumerState<VerificationScreen> {
  final email = TextEditingController();
  bool busy = false, done = false;
  String? message;

  bool get confirming => widget.uid != null && widget.token != null;

  @override
  void dispose() {
    email.dispose();
    super.dispose();
  }

  Future<void> submit() async {
    if (busy || done) return;
    if (!confirming && email.text.trim().isEmpty) {
      setState(() => message = 'Enter the address on your account.');
      return;
    }
    setState(() { busy = true; message = null; });
    try {
      final result = await ref.read(apiProvider).post(
        confirming ? 'auth/verify/' : 'auth/verify/resend/',
        confirming ? {'uid': widget.uid, 'token': widget.token} : {'email': email.text.trim()},
      );
      if (mounted) {
        setState(() { done = true; message = result['detail'] as String; });
      }
    } catch (e) {
      if (mounted) setState(() => message = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => _PageFrame(
    'Verify your email',
    confirming ? 'Confirm the address linked to your patient account.' : 'Request another account verification message.',
    _Panel(Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (!confirming && !done)
        TextField(controller: email, keyboardType: TextInputType.emailAddress,
          decoration: const InputDecoration(labelText: 'Email address')),
      if (message != null) _Notice(message!),
      const SizedBox(height: 12),
      if (!done) FilledButton(onPressed: busy ? null : submit,
        child: Text(confirming ? 'Verify email address' : 'Request verification email')),
      TextButton(onPressed: () => context.go('/login'), child: const Text('Back to sign in')),
    ])),
    maxWidth: 560,
  );
}

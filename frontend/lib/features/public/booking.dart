part of '../public.dart';

String dateText(DateTime d) => [
      d.year,
      d.month.toString().padLeft(2, '0'),
      d.day.toString().padLeft(2, '0'),
    ].join('-');
String localTime(dynamic raw) {
  final date = DateTime.tryParse(raw?.toString() ?? '')?.toLocal();
  if (date == null) return 'Time unavailable';
  return '${dateText(date)} · ${date.hour.toString().padLeft(2, '0')}:${date.minute.toString().padLeft(2, '0')}';
}

class BookingPage extends ConsumerStatefulWidget {
  final String id;
  const BookingPage({super.key, required this.id});
  @override
  ConsumerState<BookingPage> createState() => _BookingState();
}

class _BookingState extends ConsumerState<BookingPage> {
  final phone = TextEditingController();
  DateTime? day;
  RowData? selected;
  String message = '';
  bool busy = false, review = false;
  @override
  void dispose() {
    phone.dispose();
    super.dispose();
  }

  String get slotPath => pathFor('slots/', {
        'doctor': widget.id,
        if (day != null) ...localDayBounds(day!),
        'page': '$page',
      });
  int page = 1;
  (Object?, Object?, String)? previousIntent;
  String requestKey = '';
  void changePage(int value) => setState(() {
        page = value;
        selected = null;
        message = '';
      });
  Future<void> submit() async {
    if (busy || selected == null) return;
    setState(() {
      busy = true;
      message = '';
    });
    try {
      final intent = (ref.read(sessionProvider).asData?.value?['id'], selected!['id'], phone.text.trim());
      if (previousIntent != intent) {
        previousIntent = intent;
        requestKey = newRequestKey();
      }
      final a = await ref.read(apiProvider).post('appointments/', {
        'slot': selected!['id'],
        'phone': phone.text.trim(),
        'request_key': requestKey,
      });
      if (!mounted) return;
      ref.invalidate(publicData(slotPath));
      await showDialog<void>(
        context: context,
        barrierDismissible: false,
        builder: (ctx) => AlertDialog(
          title: const Text('Appointment requested'),
          content: SelectableText(
            'Reference: ${a['reference']}\nStatus: ${a['status']}',
          ),
          actions: [
            FilledButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('Open dashboard'),
            ),
          ],
        ),
      );
      if (mounted) context.go('/dashboard');
    } catch (e) {
      if (mounted) {
        ref.invalidate(publicData(slotPath));
        setState(() {
          message = e is ApiError && e.status == null
              ? 'The hospital could not confirm this request. Check your dashboard for a booking reference before booking again.'
              : e.toString();
          selected = null;
          review = false;
        });
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final me = ref.watch(sessionProvider);
    return PageBody(
      max: 840,
      child: DataView(
        'doctors/${widget.id}/',
        (d) => Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SectionTitle(
              'Request an appointment',
              subtitle: '${d['name']} · ${d['department_name']}',
            ),
            const SizedBox(height: 18),
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Location',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                  Text('${d['location_name']}'),
                  const SizedBox(height: 14),
                  if (!review) ...[
                    Wrap(
                      spacing: 10,
                      children: [
                        OutlinedButton.icon(
                          icon: const Icon(Icons.date_range),
                          label: Text(
                            day == null ? 'Choose a date' : dateText(day!),
                          ),
                          onPressed: () async {
                            final now = DateTime.now();
                            final d = await showDatePicker(
                              context: context,
                              initialDate: day ?? now,
                              firstDate: DateTime(now.year, now.month, now.day),
                              lastDate: DateTime(now.year + 2),
                            );
                            if (d != null && mounted)
                              setState(() {
                                day = d;
                                selected = null;
                                page = 1;
                              });
                          },
                        ),
                        if (day != null)
                          TextButton(
                            onPressed: () => setState(() {
                              day = null;
                              selected = null;
                              page = 1;
                            }),
                            child: const Text('Show all dates'),
                          ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    const Text(
                      'Available slots · times shown in your local time zone',
                    ),
                    const SizedBox(height: 8),
                    DataView(slotPath, (v) {
                      final slots = rows(v);
                      return Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (slots.isEmpty)
                            const EmptyView(
                                'No open slots for this selection. Choose another day or physician.'),
                          Wrap(
                            spacing: 8,
                            runSpacing: 6,
                            children: [
                              for (final s in slots)
                                ChoiceChip(
                                  label: Text(localTime(s['start'])),
                                  selected: selected?['id'] == s['id'],
                                  onSelected: (_) =>
                                      setState(() => selected = s),
                                ),
                            ],
                          ),
                          if (page > 1 || v['next'] != null)
                            Wrap(
                              children: [
                                TextButton(
                                  onPressed: page <= 1
                                      ? null
                                      : () => changePage(page - 1),
                                  child: const Text('Earlier slots'),
                                ),
                                TextButton(
                                  onPressed: v['next'] == null
                                      ? null
                                      : () => changePage(page + 1),
                                  child: const Text('Later slots'),
                                ),
                              ],
                            ),
                        ],
                      );
                    }),
                    const SizedBox(height: 16),
                    TextField(
                      controller: phone,
                      keyboardType: TextInputType.phone,
                      maxLength: 32,
                      decoration: const InputDecoration(
                        labelText: 'Contact number (fictional)',
                      ),
                    ),
                    me.when(
                      loading: () => const LinearProgressIndicator(),
                      error: (e, _) => Text(e.toString()),
                      data: (u) => u == null
                          ? FilledButton(
                              onPressed: () => context.go(
                                '/login?next=${Uri.encodeComponent('/book/${widget.id}')}',
                              ),
                              child: const Text('Sign in to request'),
                            )
                          : u['role'] != 'patient'
                              ? const Text(
                                  'Appointments can be requested from a patient account.',
                                )
                              : FilledButton(
                                  onPressed: selected == null
                                      ? null
                                      : () {
                                          if (phone.text.trim().length < 5) {
                                            setState(
                                              () => message =
                                                  'Enter a contact number.',
                                            );
                                            return;
                                          }
                                          setState(() {
                                            review = true;
                                            message = '';
                                          });
                                        },
                                  child: const Text('Review request'),
                                ),
                    ),
                  ],
                  if (review) ...[
                    Text(
                      'Review your visit',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    Text(localTime(selected?['start'])),
                    Text('Contact: ${phone.text.trim()}'),
                    const SizedBox(height: 12),
                    Wrap(
                      spacing: 10,
                      children: [
                        OutlinedButton(
                          onPressed: busy
                              ? null
                              : () => setState(() => review = false),
                          child: const Text('Edit details'),
                        ),
                        FilledButton(
                          onPressed: busy ? null : submit,
                          child: Text(busy ? 'Submitting…' : 'Submit request'),
                        ),
                      ],
                    ),
                  ],
                  if (message.isNotEmpty)
                    Semantics(
                      liveRegion: true,
                      child: Padding(
                        padding: const EdgeInsets.only(top: 12),
                        child: Text(message),
                      ),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

part of '../account.dart';

class _WorkflowPanel extends ConsumerWidget {
  final String url;
  final Json visit;
  final bool patient;
  final String? snapshot;
  const _WorkflowPanel(
      {required this.url,
      required this.visit,
      required this.patient,
      required this.snapshot});

  Future<void> edit(BuildContext context, WidgetRef ref, String title,
      String path, List<_Field> fields,
      {Json extra = const {}, String? description}) async {
    final saved = await _edit(context, ref, title, '$url$path/', fields,
        description: description,
        extra: {'revision': visit['revision'], ...extra});
    if (saved && context.mounted) ref.invalidate(_resource(url));
  }

  Future<void> openDocument(
      BuildContext context, WidgetRef ref, Json doc) async {
    try {
      final text = await ref
          .read(apiProvider)
          .get('${url}documents/${doc['id']}/download/');
      if (!context.mounted) return;
      await showDialog<void>(
          context: context,
          builder: (ctx) => AlertDialog(
                  title: Text(doc['title'].toString()),
                  scrollable: true,
                  content: SelectableText(text.toString()),
                  actions: [
                    TextButton(
                        onPressed: () => Navigator.pop(ctx),
                        child: const Text('Close'))
                  ]));
    } catch (e) {
      if (context.mounted)
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(_error(e))));
    }
  }

  Future<void> addDocument(BuildContext context, WidgetRef ref,
          [Json? previous]) =>
      edit(
          context,
          ref,
          previous == null ? 'Create document' : 'Revise document',
          'documents',
          [
            const _Field('title', 'Document title'),
            const _Field('body', 'Document text', multiline: true),
            _Field('visibility', 'Release setting',
                choices: _options(['clinician', 'release with signed visit'])),
            if (previous != null) const _Field('reason', 'Reason for revision')
          ],
          extra: {if (previous != null) 'previous': previous['id']},
          description:
              'Each saved version retains its text and release setting.');

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final draft = visit['signed'] == null;
    final orders = (visit['orders'] as List? ?? []).cast<Json>();
    final reviews = (visit['reviews'] as List? ?? []).cast<Json>();
    final docs = (visit['documents'] as List? ?? []).cast<Json>();
    final revised = docs.map((d) => d['previous_id']).whereType<int>().toSet();
    final assignments = (visit['assignments'] as List? ?? []).cast<Json>();
    return Column(children: [
      if (!patient && draft)
        _Panel(
            ExpansionTile(title: const Text('Nursing assignments'), children: [
          TextButton(
              onPressed: () => edit(context, ref, 'Assign nurse', 'nursing', [
                    _Field('nurse', 'Campus nurse',
                        lookup: _Lookup('${url}available-nurses/',
                            (row) => row['username'].toString())),
                    const _Field('hours', 'Assignment duration in hours',
                        numeric: true, min: 1, max: 24)
                  ]),
              child: const Text('Assign nurse')),
          for (final a in assignments)
            ListTile(
                title: Text(a['nurse__username'].toString()),
                subtitle: Text('Expires ${_when(a['expires'])}'),
                trailing: TextButton(
                    onPressed: () => edit(context, ref, 'Revoke assignment',
                        "nursing/${a['id']}/revoke", const []),
                    child: const Text('Revoke')))
        ])),
      _Panel(ExpansionTile(
          title: const Text('Clinical orders'),
          subtitle: Text('${orders.length} local requests'),
          children: [
            if (!patient && draft)
              TextButton.icon(
                  icon: const Icon(Icons.add),
                  label: const Text('Create order'),
                  onPressed: () => edit(
                      context,
                      ref,
                      'Create order',
                      'orders',
                      [
                        _Field('kind', 'Request type',
                            choices: _options([
                              'laboratory',
                              'imaging',
                              'procedure',
                              'referral'
                            ])),
                        const _Field(
                            'destination', 'Requested service or department'),
                        _Field('priority', 'Priority',
                            choices: _options(['routine', 'urgent'])),
                        const _Field('request', 'Clinical request',
                            multiline: true)
                      ],
                      extra: {'request_key': newRequestKey()},
                      description:
                          'Requests stay in this workspace until a receiving service is integrated.')),
            for (final order in orders)
              ListTile(
                  title: Text(order['request'].toString()),
                  subtitle: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                            "${order['kind']} · ${order['destination']} · ${order['priority']} · ${order['status']}"),
                        if (order['kind'] == 'laboratory')
                          Text((order['reports'] as List? ?? []).isEmpty
                              ? 'Laboratory 1.1 connection pending'
                              : (order['reports'] as List)
                                  .map((r) =>
                                      'Report ${r['status']} · version ${r['version']}')
                                  .join(' · ')),
                        if (!patient &&
                            ['draft', 'requested'].contains(order['status']))
                          Wrap(children: [
                            for (final next in [
                              if (order['status'] == 'draft') 'requested',
                              'cancelled'
                            ])
                              TextButton(
                                  onPressed: () => edit(
                                          context,
                                          ref,
                                          'Change order status',
                                          "orders/${order['id']}/transition", [
                                        if (order['kind'] == 'referral' &&
                                            next == 'requested')
                                          _Field('recipient',
                                              'Receiving physician',
                                              lookup: _Lookup(
                                                  'ehr/referrals/recipients/',
                                                  (r) => r['name'].toString())),
                                        const _Field('reason', 'Reason')
                                      ], extra: {
                                        'status': next
                                      }),
                                  child: Text(next == 'requested'
                                      ? 'Mark requested'
                                      : 'Cancel order'))
                          ])
                      ]))
          ])),
      _Panel(ExpansionTile(
          title: const Text('Medication reconciliation'),
          subtitle: Text('${reviews.length} recorded reviews'),
          children: [
            if (!patient && draft)
              TextButton(
                  onPressed: () => edit(
                      context,
                      ref,
                      'Record medication review',
                      'medication-reviews',
                      [
                        _Field('outcome', 'Review outcome',
                            choices: _options([
                              'reviewed',
                              'discrepancy',
                              'unable to verify'
                            ])),
                        const _Field(
                            'explanation', 'Review findings and follow-up',
                            multiline: true)
                      ],
                      extra: {'snapshot': snapshot},
                      description:
                          'Review the prescription history and reported medicines before recording your findings.'),
                  child: const Text('Record medication review')),
            for (final review in reviews)
              ListTile(
                  title: Text(review['outcome'].toString()),
                  subtitle: Text(
                      "${review['explanation']}\n${_when(review['created'])}"))
          ])),
      _Panel(ExpansionTile(
          title: const Text('Clinical documents'),
          subtitle: Text('${docs.length} accessible versions'),
          children: [
            if (!patient && draft)
              TextButton(
                  onPressed: () => addDocument(context, ref),
                  child: const Text('Create document')),
            for (final doc in docs)
              ListTile(
                  title: Text(doc['title'].toString()),
                  subtitle: Text(
                      "Version #${doc['id']} · ${doc['patient_visible'] == true ? 'Patient release with signed visit' : 'Clinician only'}"),
                  onTap: () => openDocument(context, ref, doc),
                  trailing: !patient && !revised.contains(doc['id'])
                      ? IconButton(
                          icon: const Icon(Icons.edit_document),
                          tooltip: 'Revise document',
                          onPressed: () => addDocument(context, ref, doc))
                      : null)
          ]))
    ]);
  }
}

class _TimelineDialog extends ConsumerStatefulWidget {
  final String url;
  const _TimelineDialog(this.url);
  @override
  ConsumerState<_TimelineDialog> createState() => _TimelineDialogState();
}

class _TimelineDialogState extends ConsumerState<_TimelineDialog> {
  String kind = '', query = '';
  int page = 1;
  late Future<Json> results;
  Future<Json> load() async => Map<String, dynamic>.from(await ref
          .read(apiProvider)
          .post('${widget.url}timeline/?page=$page', {
        if (kind.isNotEmpty) 'kind': kind,
        if (query.isNotEmpty) 'q': query
      }));
  void refresh(int next) => setState(() {
        page = next;
        results = load();
      });
  @override
  void initState() {
    super.initState();
    results = load();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
          title: const Text('Clinical timeline'),
          scrollable: true,
          content: SizedBox(
              width: 560,
              child: Column(children: [
                DropdownButtonFormField<String>(
                    initialValue: kind,
                    decoration: const InputDecoration(labelText: 'Category'),
                    items: [
                      const DropdownMenuItem(
                          value: '', child: Text('All categories')),
                      for (final e in _entryLabels.entries)
                        DropdownMenuItem(value: e.key, child: Text(e.value))
                    ],
                    onChanged: (v) {
                      kind = v ?? '';
                      refresh(1);
                    }),
                TextField(
                    maxLength: 80,
                    decoration: const InputDecoration(
                        labelText: 'Search headings or findings'),
                    onSubmitted: (v) {
                      query = v.trim();
                      refresh(1);
                    }),
                FutureBuilder<Json>(
                    future: results,
                    builder: (ctx, s) {
                      if (s.connectionState != ConnectionState.done)
                        return const LinearProgressIndicator();
                      if (s.hasError)
                        return _Notice(_error(s.error!),
                            retry: () => refresh(page));
                      final data = s.data!;
                      return Column(children: [
                        for (final e in _rows(data))
                          ListTile(
                              title: Text(_entryLabels[e['kind']] ??
                                  e['kind'].toString()),
                              subtitle: Text([
                                _when(e['created']),
                                if (e['correction__id'] != null) 'Superseded',
                                if (e['withdrawal__reason'] != null)
                                  'Entered in error · ${e['withdrawal__reason']}',
                                for (final f in (e['fields'] as Map).entries)
                                  '${f.key}: ${f.value}'
                              ].join('\n'))),
                        _Pager(data, page, refresh)
                      ]);
                    })
              ])),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('Close'))
          ]);
}

class _NursingWorklist extends ConsumerWidget {
  const _NursingWorklist();
  @override
  Widget build(BuildContext context, WidgetRef ref) => _Data(
      'ehr/nursing/',
      (data) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            TextButton.icon(
                onPressed: () => ref.invalidate(_resource('ehr/nursing/')),
                icon: const Icon(Icons.refresh),
                label: const Text('Refresh assignments')),
            if (_rows(data).isEmpty)
              const Text('No active nursing assignments.'),
            for (final a in _rows(data))
              _Panel(Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text("${a['patient']} · ${a['patient_reference']}"),
                    for(final task in (a['inpatient_tasks'] as List? ?? const []))
                      ListTile(title:Text(task['fields']['goal'].toString()),subtitle:Text(
                        [task['fields']['action'],task['fields']['follow_up'],task['fields']['status']].whereType<String>().join(' · '))),
                    Text("Assignment expires ${_when(a['expires'])}"),
                    Wrap(children: [
                      for (final kind in ['nursing_note', 'vital'])
                        TextButton(
                            onPressed: () async {
                              final ok = await _edit(
                                  context,
                                  ref,
                                  kind == 'vital'
                                      ? 'Record vital sign'
                                      : 'Record nursing note',
                                  "ehr/nursing/${a['id']}/record/",
                                  _clinicalFields(kind),
                                  fieldsKey: 'fields',
                                  extra: {
                                    'kind': kind,
                                    'revision': a['revision']
                                  });
                              if (ok && context.mounted)
                                ref.invalidate(_resource('ehr/nursing/'));
                            },
                            child: Text(kind == 'vital'
                                ? 'Record vital sign'
                                : 'Record nursing note'))
                    ])
                  ]))
          ]));
}

class _Intake extends ConsumerStatefulWidget {
  final bool patient;
  const _Intake({required this.patient});
  @override
  ConsumerState<_Intake> createState() => _IntakeState();
}

class _IntakeState extends ConsumerState<_Intake> {
  int page = 1;
  @override
  Widget build(BuildContext context) {
    final url = 'ehr/intake/?page=$page';
    return _Data(
        url,
        (data) =>
            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              if (widget.patient)
                FilledButton(
                    onPressed: () async {
                      final ok = await _edit(
                          context,
                          ref,
                          'Request an unscheduled visit',
                          'ehr/intake/',
                          [
                            _Field('doctor', 'Physician',
                                lookup: _Lookup(
                                    'ehr/intake/doctors/',
                                    (d) =>
                                        "${d['name']} · ${d['location__name']}",
                                    searchable: true)),
                            const _Field('reason', 'Reason for visit')
                          ],
                          extra: {'request_key': newRequestKey()},
                          description:
                              'Your request goes to the selected physician. Use synthetic information.');
                      if (ok && context.mounted) {
                        setState(() => page = 1);
                        ref.invalidate(_resource);
                      }
                    },
                    child: const Text('Request a visit')),
              if (_rows(data).isEmpty)
                const Text('No unscheduled visit requests.'),
              for (final r in _rows(data))
                _Panel(Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text("${r['patient']} · ${r['patient_reference']}"),
                      Text("${r['doctor']} · ${r['status']}"),
                      Text(r['reason'].toString()),
                      if (r['encounter'] != null)
                        TextButton(
                            onPressed: () =>
                                context.go("/ehr/${r['encounter']}"),
                            child: const Text('Open encounter chart')),
                      if (r['status'] == 'pending')
                        Wrap(children: [
                          for (final choice in widget.patient
                              ? ['withdraw']
                              : ['accept', 'decline'])
                            TextButton(
                                onPressed: () async {
                                  final ok = await _edit(
                                      context,
                                      ref,
                                      'Confirm $choice',
                                      "ehr/intake/${r['id']}/decision/",
                                      const [],
                                      extra: {'decision': choice},
                                      description:
                                          "${r['patient']} · ${r['patient_reference']} · ${r['reason']}");
                                  if (ok && context.mounted)
                                    ref.invalidate(_resource(url));
                                },
                                child: Text(choice))
                        ])
                    ])),
              _Pager(data, page, (p) => setState(() => page = p))
            ]));
  }
}

class _ReferralInbox extends ConsumerWidget {
  final int page;
  final ValueChanged<int> next;
  const _ReferralInbox({required this.page, required this.next});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final url = 'ehr/referrals/?page=$page';
    return _Data(
        url,
        (data) =>
            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              if (_rows(data).isEmpty)
                const Text('No referrals addressed to you.'),
              for (final order in _rows(data))
                _Panel(Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                          "${order['patient']} · ${order['patient_reference']}"),
                      Text(order['request'].toString()),
                      Text("${order['priority']} · ${order['status']}"),
                      Wrap(children: [
                        for (final status in (order['status'] == 'requested'
                            ? ['accepted', 'declined']
                            : order['status'] == 'accepted'
                                ? ['completed']
                                : <String>[]))
                          TextButton(
                              onPressed: () async {
                                final ok = await _edit(
                                    context,
                                    ref,
                                    'Mark referral $status',
                                    "ehr/referrals/${order['id']}/respond/",
                                    const [
                                      _Field('reason', 'Handover comment')
                                    ],
                                    extra: {
                                      'status': status
                                    });
                                if (ok && context.mounted)
                                  ref.invalidate(_resource(url));
                              },
                              child: Text(status))
                      ])
                    ])),
              _Pager(data, page, next)
            ]));
  }
}

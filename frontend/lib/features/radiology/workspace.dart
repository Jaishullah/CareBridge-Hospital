part of '../account.dart';

class _Radiology extends ConsumerStatefulWidget {
  const _Radiology();
  @override
  ConsumerState<_Radiology> createState() => _RadiologyState();
}

class _RadiologyState extends ConsumerState<_Radiology> {
  String? section;
  int page = 1;
  String accessionFilter = "", modalityFilter = "";
  static const createActions = {
    'procedures': 'procedure',
    'policies': 'acknowledgement-policy',
    'appointments-staff': 'staff-appointment',
    'absences': 'staff-absence',
    'equipment': 'equipment',
    'staff': 'credential',
    'visits': 'request'
  };
  static const orderActions = {
    'requested': ['schedule', 'triage', 'cancel'],
    'clarification': ['respond'],
    'waitlisted': ['schedule', 'cancel'],
    'scheduled': ['schedule', 'arrive', 'no-show', 'cancel'],
    'arrived': [
      'screen',
      'screen-with-template',
      'authorize-screening',
      'start',
      'cancel'
    ],
    'in_progress': ['complete'],
    'completed': ['structured-draft'],
    'draft': ['structured-draft', 'finalize'],
    'final': ['release', 'amend', 'notify'],
    'released': ['amend', 'notify']
  };
  Future<void> command(
      String name, Map spec, Json contextFields, String summary) async {
    final fields = <_Field>[];
    for (final e in spec.entries) {
      if (contextFields.containsKey(e.key)) continue;
      final key = e.key as String;
      final value = e.value;
      final choices = value is List
          ? {for (final v in value) v.toString(): _ipdLabel(v.toString())}
          : value == 'bool'
              ? {'true': 'Yes', 'false': 'No'}
              : null;
      final lookups = <String, _Lookup>{
        'procedure': _Lookup(
            'radiology/procedures/', (r) => '${r["code"]} · ${r["name"]}'),
        'department': const _Lookup('radiology/departments/', _departmentLabel),
        'equipment': _Lookup(
            'radiology/equipment/', (r) => '${r["name"]} · ${r["room"]}'),
        for (final role in ['reader', 'technologist'])
          role: _Lookup('radiology/staff/', (r) => r['username'],
              query: {'role': role == 'reader' ? 'radiologist' : 'rad_tech'})
      };
      fields.add(_Field(key,
          _ipdLabel(key) + (value == 'time' ? ' (ISO time with offset)' : ''),
          lookup: lookups[key],
          numeric: value == 'id',
          min: value == 'id' ? 1 : null,
          choices: choices,
          multiline: value is int && value >= 300));
    }
    final ok = await _edit(
        context, ref, _ipdLabel(name), 'radiology/actions/$name/', fields,
        extra: {...contextFields, 'request_key': newRequestKey()},
        description: summary,
        confirm: _ipdLabel(name));
    if (ok && mounted) {
      ref.invalidate(_resource);
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Radiology record saved.')));
    }
  }

  @override
  Widget build(BuildContext context) => _Data('radiology/workspace/', (cap) {
        final available = List<String>.from(cap['resources']);
        final current = section ??
            (available.contains('orders') ? 'orders' : available.first);
        final actions = Map<String, dynamic>.from(cap['actions']);
        final create = createActions[current];
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Radiology',
                  style: Theme.of(context).textTheme.headlineMedium),
              Text(cap['pacs'] == 'configured'
                  ? 'Synthetic imaging workspace · Archive configured'
                  : 'Synthetic imaging workspace · PACS disconnected'),
              Wrap(spacing: 8, children: [
                for (final s in available)
                  ChoiceChip(
                      label: Text(_ipdLabel(s)),
                      selected: s == current,
                      onSelected: (_) => setState(() {
                            section = s;
                            page = 1;
                          }))
              ]),
              if (create != null &&
                  !['visits', 'staff'].contains(current) &&
                  actions.containsKey(create))
                OutlinedButton(
                    onPressed: () => command(create, actions[create], {},
                        'Create a campus resource.'),
                    child: Text(_ipdLabel(create))),
              if (current == 'orders')
                Row(children: [
                  Expanded(
                      child: TextField(
                          decoration: const InputDecoration(
                              labelText: 'Accession search'),
                          onSubmitted: (v) => setState(() {
                                accessionFilter = v.trim();
                                page = 1;
                              }))),
                  DropdownButton<String>(
                      value: modalityFilter,
                      items: [
                        for (final m in ['', 'DX', 'CT', 'MR', 'US'])
                          DropdownMenuItem(
                              value: m,
                              child: Text(m.isEmpty ? 'All modalities' : m))
                      ],
                      onChanged: (m) => setState(() {
                            modalityFilter = m ?? '';
                            page = 1;
                          }))
                ]),
              _Data(
                  _url('radiology/$current/', {
                    'page': page,
                    if (current == 'orders' && accessionFilter.isNotEmpty)
                      'accession': accessionFilter,
                    if (current == 'orders' && modalityFilter.isNotEmpty)
                      'modality': modalityFilter
                  }),
                  (data) => Column(children: [
                        if (_rows(data).isEmpty)
                          const _Notice(
                              'No radiology records in your current scope.'),
                        for (final row in _rows(data))
                          _Panel(ExpansionTile(
                              title: Text((row['accession'] ??
                                      row['name'] ??
                                      row['username'] ??
                                      row['procedure__modality'] ??
                                      row['id'])
                                  .toString()),
                              subtitle: Text([
                                row['state'],
                                row['procedure__name'],
                                row['starts'],
                                if (row['version'] != null)
                                  'Report v${row["version"]}'
                              ].whereType<Object>().join(' · ')),
                              children: [
                                for (final e in row.entries)
                                  if (e.value != null)
                                    Align(
                                        alignment: Alignment.centerLeft,
                                        child: SelectableText(
                                            '${_ipdLabel(e.key)}: ${e.value}')),
                                if (current == 'orders' &&
                                    row['study_uid'] != null &&
                                    cap['pacs'] == 'configured' &&
                                    (actions.containsKey('complete') ||
                                        actions.containsKey('draft')))
                                  TextButton(
                                      onPressed: () => showDialog(
                                          context: context,
                                          builder: (_) => _StudyPreview(
                                              row['id'], row['accession'])),
                                      child:
                                          const Text('View training images')),
                                if (current == 'orders')
                                  Wrap(children: [
                                    for (final op in [
                                      ...(orderActions[row['state']] ??
                                          <String>[]),
                                      if (!['requested', 'cancelled']
                                          .contains(row['state']))
                                        'quality-issue'
                                    ])
                                      if (actions.containsKey(op))
                                        TextButton(
                                            onPressed: () => command(
                                                op,
                                                actions[op],
                                                {
                                                  'order': row['id'],
                                                  'revision': row['revision']
                                                },
                                                'Accession ${row["accession"]} · ${row["procedure__name"]}'),
                                            child: Text(_ipdLabel(op)))
                                  ]),
                                if (current == 'reports' &&
                                    row['signed'] != null &&
                                    canDownloadReport)
                                  TextButton(
                                      onPressed: () =>
                                          downloadReport(row['id']),
                                      child: const Text('Download report PDF')),
                                if (current == 'communications' &&
                                    actions.containsKey('communication-step'))
                                  TextButton(
                                      onPressed: () => command(
                                          'communication-step',
                                          actions['communication-step'],
                                          {'communication': row['id']},
                                          'Record a communication step.'),
                                      child: const Text(
                                          'Record communication step')),
                                for (final option in {
                                  'procedures': [
                                    'procedure-details',
                                    'procedure'
                                  ],
                                  'equipment': ['maintenance', 'equipment'],
                                  'quality': ['issue-review', 'issue']
                                }.entries)
                                  if (current == option.key &&
                                      actions.containsKey(option.value.first))
                                    TextButton(
                                        onPressed: () => command(
                                            option.value.first,
                                            actions[option.value.first],
                                            {option.value.last: row['id']},
                                            'Selected record ${row["id"]}'),
                                        child: Text(
                                            _ipdLabel(option.value.first))),
                                if (current == 'procedures' &&
                                    actions.containsKey('screening-template'))
                                  TextButton(
                                      onPressed: () => command(
                                          'screening-template',
                                          actions['screening-template'],
                                          {'procedure': row['id']},
                                          'One prompt per line. Saving creates a new required version.'),
                                      child:
                                          const Text('New screening template')),
                                for (final mapping in {
                                  'visits': [
                                    'request-with-question',
                                    'encounter'
                                  ],
                                  'credentials': ['revoke', 'credential'],
                                  'equipment': ['availability', 'equipment'],
                                  'staff': ['credential', 'staff'],
                                  'communications': [
                                    'acknowledge',
                                    'communication'
                                  ]
                                }.entries)
                                  if (current == mapping.key &&
                                      actions
                                          .containsKey(mapping.value.first) &&
                                      !(current == 'communications' &&
                                          row['acknowledged'] != null))
                                    TextButton(
                                        onPressed: () => command(
                                            mapping.value.first,
                                            actions[mapping.value.first],
                                            {mapping.value.last: row['id']},
                                            'Selected record ${row["id"]}'),
                                        child: Text(
                                            _ipdLabel(mapping.value.first)))
                              ])),
                        _Pager(data, page, (v) => setState(() => page = v))
                      ]))
            ]);
      });
}

class _StudyPreview extends ConsumerStatefulWidget {
  final int order;
  final String accession;
  const _StudyPreview(this.order, this.accession);
  @override
  ConsumerState<_StudyPreview> createState() => _StudyPreviewState();
}

class _StudyPreviewState extends ConsumerState<_StudyPreview> {
  Future<List<int>>? pixels;
  @override
  Widget build(BuildContext context) {
    final path = 'radiology/orders/${widget.order}/images/';
    return AlertDialog(
        title: Text('Training images · ${widget.accession}'),
        content: SizedBox(
            width: 520,
            child: SingleChildScrollView(
                child: _Data(
                    path,
                    (data) => Column(children: [
                          const Text(
                              'Synthetic preview for integration testing'),
                          if ((data['instances'] as List).isEmpty)
                            const Text('No instances returned.'),
                          if (data['truncated'] == true)
                            const Text('Showing first 200 instances.'),
                          for (final instance in data['instances'])
                            TextButton(
                                onPressed: () => setState(() {
                                      pixels = ref.read(apiProvider).imageBytes(
                                          '${path}${instance["series"]}/${instance["instance"]}/');
                                    }),
                                child:
                                    Text('Instance ${instance["instance"]}')),
                          if (pixels != null)
                            FutureBuilder<List<int>>(
                                future: pixels,
                                builder: (_, snap) {
                                  if (snap.connectionState !=
                                      ConnectionState.done)
                                    return const LinearProgressIndicator();
                                  if (snap.hasError || !snap.hasData)
                                    return const Text(
                                        'Image unavailable. Reopen the study to refresh authorization.');
                                  return Image.memory(
                                      Uint8List.fromList(snap.data!),
                                      semanticLabel:
                                          'Synthetic archive preview');
                                })
                        ])))),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text('Close'))
        ]);
  }
}

part of '../account.dart';

const _ipdStaff = {'admissions', 'bed_manager', 'ward_manager', 'housekeeping'};
const _ipdActions = {
  'wards': ['create-ward', 'update-ward', 'set-location-status', 'ward-duty'],
  'rooms': [
    'create-room',
    'update-room',
    'room-maintenance',
    'set-location-status'
  ],
  'beds': ['create-bed', 'set-bed-status', 'reserve', 'admit'],
  'availability': ['reserve', 'admit'],
  'admission-requests': [
    'request-admission',
    'decide-request',
    'set-priority',
    'reserve',
    'admit'
  ],
  'reservations': ['reserve', 'cancel-reservation', 'expire-reservation'],
  'admissions': [
    'assign-nurse',
    'request-transfer',
    'plan-discharge',
    'authorize-discharge',
    'depart'
  ],
  'assignments': ['request-transfer'],
  'transfers': [
    'request-transfer',
    'accept-transfer',
    'complete-transfer',
    'cancel-transfer'
  ],
  'handovers': ['handover', 'acknowledge'],
  'discharges': ['plan-discharge', 'authorize-discharge', 'depart'],
  'turnover': ['turnover-step'],
  'ward-duties': ['ward-duty'],
};
String _ipdLabel(String key) {
  final s = key.replaceAll('__', ' ').replaceAll(RegExp('[_-]'), ' ');
  return s.isEmpty ? s : s[0].toUpperCase() + s.substring(1);
}

class _Inpatient extends ConsumerStatefulWidget {
  final String role;
  const _Inpatient(this.role);
  @override
  ConsumerState<_Inpatient> createState() => _InpatientState();
}

class _InpatientState extends ConsumerState<_Inpatient> {
  String? selected;
  String search = '', state = '', ordering = 'code';
  String reportCampus = '', reportWard = '';
  int page = 1;
  bool table = false;
  final term = TextEditingController();
  @override
  void dispose() {
    term.dispose();
    super.dispose();
  }

  void change(String next) => setState(() {
        selected = next;
        search = '';
        term.clear();
        state = '';
        page = 1;
      });
  Future<void> run(String name, Map specs, {Json original = const {}}) async {
    final fields = <_Field>[];
    for (final entry in specs.entries) {
      final key = entry.key.toString(), spec = entry.value;
      fields.add(_Field(
          key, _ipdLabel(key) + (spec == 'date' ? ' (YYYY-MM-DD)' : ''),
          numeric: spec == 'id' || spec == 'minutes',
          min: (spec == 'id' || spec == 'minutes') ? 1 : null,
          multiline: spec is int && spec >= 500,
          choices: spec is List
              ? {for (final s in spec) s.toString(): _ipdLabel(s.toString())}
              : spec == 'bool'
                  ? {'true': 'Yes', 'false': 'No'}
                  : null));
    }
    final changed = await _edit(
        context, ref, _ipdLabel(name), 'inpatient/actions/$name/', fields,
        original: original,
        extra: {'request_key': newRequestKey()},
        confirm: _ipdLabel(name));
    if (changed && mounted) {
      ref.invalidate(_resource);
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('${_ipdLabel(name)} recorded')));
    }
  }

  Widget rowActions(String section, Json row, Json actions) {
    final original = _rowInput(section, row);
    return Wrap(spacing: 6, children: [
      for (final name in _ipdActions[section] ?? const <String>[])
        if (actions.containsKey(name) &&
            original.keys.any((key) => (actions[name] as Map).containsKey(key)))
          TextButton(
              onPressed: () =>
                  run(name, actions[name] as Map, original: original),
              child: Text(_ipdLabel(name)))
    ]);
  }

  Widget details(Json row) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        for (final e in row.entries)
          if (e.value != null)
            if (e.value is List) ...[
              Text(_ipdLabel(e.key),
                  style: Theme.of(context).textTheme.titleSmall),
              for (final line in (e.value as List))
                if (line is Map)
                  Padding(
                      padding: const EdgeInsets.all(4),
                      child: Text(line.entries
                          .map((p) =>
                              '${_ipdLabel(p.key.toString())}: ${p.value}')
                          .join(' · ')))
            ] else
              SelectableText('${_ipdLabel(e.key)}: ${e.value}')
      ]);
  @override
  Widget build(BuildContext context) => _Data('inpatient/workspace/', (cap) {
        final resources = List<String>.from(cap['resources'] as List);
        if (resources.isEmpty)
          return const _Notice('No inpatient workspace assigned.');
        final preferred = {
          'admissions': 'admission-requests',
          'bed_manager': 'beds',
          'ward_manager': 'admissions',
          'doctor': 'admission-requests',
          'nurse': 'admissions',
          'housekeeping': 'turnover',
          'admin': 'reports',
          'system_admin': 'reports',
          'auditor': 'reports'
        }[widget.role];
        final section = selected ??
            (resources.contains(preferred) ? preferred! : resources.first);
        final actions = Json.from(cap['actions'] as Map);
        final bed = ['beds', 'availability'].contains(section);
        final url = _url('inpatient/$section/', {
          'page': page,
          'page_size': 12,
          if (section == 'reports') ...{
            'campus': reportCampus,
            'ward': reportWard
          },
          if (bed) ...{'search': search, 'ordering': ordering, 'state': state}
        });
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Wrap(spacing: 6, children: [
                for (final resource in resources)
                  ChoiceChip(
                      label: Text(resource == 'beds'
                          ? 'Bed board'
                          : _ipdLabel(resource)),
                      selected: resource == section,
                      onSelected: (_) => change(resource))
              ]),
              _Panel(Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(section == 'beds' ? 'Bed board' : _ipdLabel(section),
                        style: Theme.of(context).textTheme.titleLarge),
                    Wrap(spacing: 8, children: [
                      for (final a in _ipdActions[section] ?? const <String>[])
                        if (actions.containsKey(a))
                          OutlinedButton(
                              onPressed: () => run(a, actions[a] as Map),
                              child: Text(_ipdLabel(a)))
                    ]),
                    if (section == 'reports')
                      Wrap(spacing: 12, children: [
                        for (final label in ['Campus', 'Ward'])
                          SizedBox(
                              width: 160,
                              child: TextFormField(
                                  key: ValueKey('report-$label'),
                                  initialValue: label == 'Campus'
                                      ? reportCampus
                                      : reportWard,
                                  keyboardType: TextInputType.number,
                                  decoration: InputDecoration(
                                      labelText: '$label ID',
                                      hintText: 'All permitted'),
                                  onFieldSubmitted: (value) => setState(() {
                                        if (label == 'Campus') {
                                          reportCampus = value.trim();
                                        } else {
                                          reportWard = value.trim();
                                        }
                                      })))
                      ]),
                    if (bed) ...[
                      TextField(
                          controller: term,
                          decoration: const InputDecoration(
                              labelText: 'Find bed, ward or room',
                              prefixIcon: Icon(Icons.search)),
                          onSubmitted: (v) => setState(() {
                                search = v.trim();
                                page = 1;
                              })),
                      if (section == 'beds')
                        DropdownButtonFormField<String>(
                            initialValue: state,
                            isExpanded: true,
                            decoration:
                                const InputDecoration(labelText: 'Bed state'),
                            items: [
                              for (final k in [
                                '',
                                'available',
                                'reserved',
                                'occupied',
                                'awaiting_cleaning',
                                'cleaning',
                                'awaiting_inspection',
                                'blocked',
                                'out_of_service',
                                'maintenance'
                              ])
                                DropdownMenuItem(
                                    value: k,
                                    child: Text(k.isEmpty
                                        ? 'All states'
                                        : _ipdLabel(k)))
                            ],
                            onChanged: (v) => setState(() {
                                  state = v ?? '';
                                  page = 1;
                                })),
                      Wrap(children: [
                        TextButton.icon(
                            onPressed: () => setState(() => table = !table),
                            icon: Icon(
                                table ? Icons.grid_view : Icons.table_rows),
                            label: Text(table ? 'Card view' : 'Table view')),
                        TextButton(
                            onPressed: () => setState(() {
                                  ordering =
                                      ordering == 'code' ? '-code' : 'code';
                                  page = 1;
                                }),
                            child: Text(ordering == 'code'
                                ? 'Bed code A–Z'
                                : 'Bed code Z–A'))
                      ])
                    ]
                  ])),
              _Data(url, (data) {
                if (section == 'reports') return _Panel(details(data));
                final rows = _rows(data);
                return Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (rows.isEmpty)
                        const _Notice('No matching inpatient records.'),
                      if (bed && table)
                        SingleChildScrollView(
                            scrollDirection: Axis.horizontal,
                            child: DataTable(columns: [
                              for (final label in const [
                                'Bed',
                                'Campus',
                                'Ward',
                                'Room',
                                'State',
                                'Occupancy',
                                'Reservation',
                                'Cleaning',
                                'Operation',
                                'Actions'
                              ])
                                DataColumn(label: Text(label))
                            ], rows: [
                              for (final r in rows)
                                DataRow(cells: [
                                  for (final key in const [
                                    'code',
                                    'campus',
                                    'ward',
                                    'room_number',
                                    'state'
                                  ])
                                    DataCell(Text(key == 'state'
                                        ? _ipdLabel((r[key] ?? '').toString())
                                        : (r[key] ?? '').toString())),
                                  DataCell(Text(r['occupied'] == true
                                      ? 'Occupied'
                                      : 'Unoccupied')),
                                  DataCell(Text(r['reserved'] == true
                                      ? 'Reserved'
                                      : 'Unreserved')),
                                  for (final key in const [
                                    'hygiene',
                                    'operational'
                                  ])
                                    DataCell(Text(
                                        _ipdLabel((r[key] ?? '').toString()))),
                                  DataCell(rowActions(section, r, actions))
                                ])
                            ]))
                      else
                        for (final r in rows)
                          _Panel(ExpansionTile(
                              leading: Icon(bed
                                  ? ((r['state'] == 'available')
                                      ? Icons.check_circle_outline
                                      : Icons.bed_outlined)
                                  : Icons.assignment_outlined),
                              title: Text((r['code'] ??
                                      r['name'] ??
                                      r['bed'] ??
                                      '${_ipdLabel(section)} #${r["id"]}')
                                  .toString()),
                              subtitle: Text([
                                r['ward'],
                                r['state'] ?? r['status'],
                                r['priority']
                              ]
                                  .whereType<Object>()
                                  .map((s) => _ipdLabel(s.toString()))
                                  .join(' · ')),
                              children: [
                                details(r),
                                rowActions(section, r, actions),
                                if (r['stay__request__encounter_id'] != null &&
                                    widget.role == 'doctor')
                                  TextButton(
                                      onPressed: () => context.go(
                                          '/ehr/${r["stay__request__encounter__appointment_id"] ?? r["stay__request__encounter_id"]}'),
                                      child: const Text('Open clinical chart'))
                              ])),
                      _Pager(data, page, (v) => setState(() => page = v))
                    ]);
              })
            ]);
      });
}

Json _rowInput(String section, Json r) {
  const key = {
    'wards': 'ward',
    'rooms': 'room',
    'beds': 'bed',
    'availability': 'bed',
    'admission-requests': 'request',
    'reservations': 'reservation',
    'transfers': 'transfer',
    'handovers': 'transfer',
    'turnover': 'turnover'
  };
  return {
    if (key.containsKey(section)) key[section]!: r['id'],
    if (r['stay_id'] != null) 'stay': r['stay_id']
  };
}

part of '../account.dart';

const _labSections = {
  'Orders': 'orders',
  'Worklist': 'worklist',
  'Test catalog': 'tests',
  'Panels': 'panels',
  'Quality incidents': 'quality-incidents',
  'Quality control': 'quality-control',
  'Equipment': 'equipment',
  'Analytics': 'analytics',
  'Operational reports': 'operational-reports',
};
String _labTitle(Object? value) {
  final s = (value ?? '').toString().replaceAll('_', ' ').replaceAll('-', ' ');
  return s.isEmpty ? '' : s[0].toUpperCase() + s.substring(1);
}

class _Laboratory extends ConsumerStatefulWidget {
  final Json user;
  const _Laboratory({required this.user});
  @override
  ConsumerState<_Laboratory> createState() => _LaboratoryState();
}

class _LaboratoryState extends ConsumerState<_Laboratory> {
  final search = TextEditingController(), accession = TextEditingController();
  late String section;
  String queue = '',
      term = '',
      tube = '',
      status = '',
      sort = '-id',
      report = 'daily-orders';
  DateTime? day;
  Json? campus, test, category;
  int page = 1;
  String get role => widget.user['role'].toString();
  bool get manager =>
      ['lab_supervisor', 'admin', 'system_admin'].contains(role);
  @override
  void initState() {
    super.initState();
    section = _labRoles.contains(role)
        ? 'Worklist'
        : manager
            ? 'Analytics'
            : 'Orders';
  }

  @override
  void dispose() {
    search.dispose();
    accession.dispose();
    super.dispose();
  }

  void select(String tab) => setState(() {
        section = tab;
        queue = '';
        page = 1;
        term = '';
        tube = '';
        status = '';
        campus = null;
        test = null;
        category = null;
        day = null;
        search.clear();
        accession.clear();
      });
  void apply() => setState(() {
        term = search.text.trim();
        tube = accession.text.trim();
        page = 1;
      });
  Future<void> pick(bool isTest) async {
    final row = await showDialog<Json>(
        context: context,
        builder: (_) => _LookupDialog(
            isTest ? 'test' : 'campus',
            isTest
                ? const _Lookup('laboratory/tests/', _labTestLabel,
                    searchable: true)
                : const _Lookup('locations/', _labCampusLabel,
                    searchable: true)));
    if (mounted && row != null)
      setState(() {
        if (isTest) {
          test = row;
        } else {
          campus = row;
        }
        page = 1;
      });
  }

  @override
  Widget build(BuildContext context) {
    final work = section == 'Worklist',
        ops = section == 'Operational reports',
        analytics = section == 'Analytics';
    final params = {
      'page': page,
      'page_size': 12,
      'search': term,
      'campus': campus?['id'],
      if (section == 'Test catalog') 'category': category?['id'],
      if (work) ...{
        'queue': queue,
        'accession': tube,
        'status': status,
        'test': test?['id'],
        'ordering': sort,
        'date': day == null ? null : _date(day!)
      },
      if (ops) 'kind': report
    };
    final url = _url('laboratory/${_labSections[section]}/', params);
    final tabs = [
      if (_labRoles.contains(role) || role == 'doctor') 'Worklist',
      if (role == 'patient' || role == 'doctor' || _labRoles.contains(role))
        'Orders',
      if (role != 'patient') ...['Test catalog', 'Panels'],
      if (['lab_tech', 'lab_reviewer', 'lab_supervisor'].contains(role)) ...[
        'Quality control',
        'Quality incidents'
      ],
      if (manager || ['lab_tech', 'lab_reviewer'].contains(role)) 'Equipment',
      if (manager) ...['Analytics', 'Operational reports'],
    ];
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Wrap(spacing: 8, runSpacing: 6, children: [
        for (final t in tabs)
          ChoiceChip(
              label: Text(t),
              selected: t == section,
              onSelected: (_) => select(t))
      ]),
      const SizedBox(height: 12),
      _Panel(Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Text(section, style: Theme.of(context).textTheme.titleLarge),
        if (role == 'doctor' && section == 'Orders')
          Align(
              alignment: Alignment.centerLeft,
              child: FilledButton.icon(
                  onPressed: () => _newLabOrder(context, ref),
                  icon: const Icon(Icons.add),
                  label: const Text('Order laboratory tests'))),
        if (!analytics &&
            !ops &&
            !['Quality control', 'Quality incidents'].contains(section))
          TextField(
              controller: search,
              textInputAction: TextInputAction.search,
              onSubmitted: (_) => apply(),
              decoration: InputDecoration(
                  labelText: 'Search laboratory records',
                  suffixIcon: IconButton(
                      tooltip: 'Search records',
                      onPressed: apply,
                      icon: const Icon(Icons.search)))),
        if (role == 'patient')
          const Text(
              'Your care team can explain your released results and what they mean for your care.'),
        if (section == 'Quality incidents')
          TextButton(
              onPressed: () => _qualityAction(context, ref),
              child: const Text('Record quality incident')),
        if (work) ...[
          DropdownButtonFormField<String>(
              isExpanded: true,
              initialValue: queue,
              decoration: const InputDecoration(labelText: 'Work queue'),
              items: [
                for (final entry in {
                  '': 'All work',
                  'pending': 'Pending processing',
                  'overdue': 'Overdue',
                  if (role == 'lab_tech') 'assigned': 'Assigned to me',
                  'rejected': 'Rejected specimen history',
                  if (['doctor', 'lab_reviewer', 'lab_supervisor']
                      .contains(role))
                    'critical': 'Unacknowledged critical results',
                  if (['doctor', 'lab_reviewer', 'lab_supervisor']
                      .contains(role))
                    'late-critical': 'Overdue acknowledgement',
                  if (['lab_reviewer', 'lab_supervisor'].contains(role))
                    'flagged': 'Flagged results'
                }.entries)
                  DropdownMenuItem(value: entry.key, child: Text(entry.value))
              ],
              onChanged: (v) => setState(() {
                    queue = v ?? '';
                    page = 1;
                  })),
          TextField(
              controller: accession,
              textInputAction: TextInputAction.search,
              onSubmitted: (_) => apply(),
              decoration: InputDecoration(
                  labelText: 'Specimen accession',
                  helperText:
                      'Enter or scan the accession printed on the label.',
                  suffixIcon: IconButton(
                      tooltip: 'Find specimen',
                      onPressed: apply,
                      icon: const Icon(Icons.search)))),
          DropdownButtonFormField<String>(
              isExpanded: true,
              initialValue: status,
              decoration: const InputDecoration(labelText: 'Status'),
              items: [
                for (final s in [
                  '',
                  'ordered',
                  'collected',
                  'in_transit',
                  'received',
                  'draft',
                  'submitted',
                  'correction',
                  'approved',
                  'released',
                  'cancelled'
                ])
                  DropdownMenuItem(
                      value: s,
                      child: Text(s.isEmpty ? 'All statuses' : _labTitle(s)))
              ],
              onChanged: (v) => setState(() {
                    status = v ?? '';
                    page = 1;
                  })),
          DropdownButtonFormField<String>(
              isExpanded: true,
              initialValue: sort,
              decoration: const InputDecoration(labelText: 'Sort worklist'),
              items: const [
                DropdownMenuItem(value: '-id', child: Text('Newest first')),
                DropdownMenuItem(value: 'id', child: Text('Oldest first')),
                DropdownMenuItem(value: 'name', child: Text('Test name')),
                DropdownMenuItem(
                    value: '-updated', child: Text('Recently updated'))
              ],
              onChanged: (v) => setState(() {
                    sort = v ?? '-id';
                    page = 1;
                  })),
        ],
        if (section == 'Test catalog' ||
            section == 'Panels' ||
            work ||
            analytics ||
            ops)
          Wrap(spacing: 8, children: [
            if (section == 'Test catalog')
              TextButton(
                  onPressed: () async {
                    final row = await showDialog<Json>(
                        context: context,
                        builder: (_) => const _LookupDialog(
                            'Category',
                            _Lookup('laboratory/categories/', _departmentLabel,
                                searchable: true)));
                    if (mounted && row != null)
                      setState(() {
                        category = row;
                        page = 1;
                      });
                  },
                  child: Text(
                      category?['name']?.toString() ?? 'Filter by category')),
            TextButton(
                onPressed: () => pick(false),
                child: Text(campus?['name']?.toString() ?? 'Filter by campus')),
            if (work)
              TextButton(
                  onPressed: () => pick(true),
                  child: Text(test?['name']?.toString() ?? 'Filter by test')),
            if (work)
              TextButton(
                  onPressed: () async {
                    final v = await showDatePicker(
                        context: context,
                        initialDate: day ?? DateTime.now(),
                        firstDate: DateTime(2000),
                        lastDate: DateTime(2100));
                    if (mounted && v != null)
                      setState(() {
                        day = v;
                        page = 1;
                      });
                  },
                  child: Text(day == null ? 'Filter by date' : _date(day!))),
            if (campus != null ||
                test != null ||
                day != null ||
                status.isNotEmpty ||
                category != null ||
                queue.isNotEmpty ||
                tube.isNotEmpty ||
                term.isNotEmpty)
              TextButton(
                  onPressed: () => select(section),
                  child: const Text('Clear filters')),
          ]),
        if (ops)
          DropdownButtonFormField<String>(
              isExpanded: true,
              initialValue: report,
              decoration: const InputDecoration(labelText: 'Report type'),
              items: [
                for (final k in [
                  'daily-orders',
                  'test-volumes',
                  'department-workload',
                  'rejections',
                  'pending',
                  'turnaround',
                  'quality',
                  'critical',
                  'campus-performance',
                  'audit'
                ])
                  DropdownMenuItem(value: k, child: Text(_labTitle(k)))
              ],
              onChanged: (v) => setState(() {
                    report = v!;
                    page = 1;
                  })),
        if (ops)
          _LabDownload(
              _url('laboratory/operational-reports/',
                  {...params, 'export': 'csv'}),
              'laboratory-$report.csv',
              'Export CSV',
              mime: 'text/csv'),
        if (manager && ['Test catalog', 'Equipment'].contains(section) ||
            role == 'lab_supervisor' && section == 'Quality control')
          Align(
              alignment: Alignment.centerLeft,
              child: TextButton.icon(
                  icon: const Icon(Icons.add),
                  onPressed: () =>
                      _labConfigure(context, ref, section, widget.user),
                  label: Text(section == 'Test catalog'
                      ? 'Add test'
                      : section == 'Equipment'
                          ? 'Add equipment'
                          : 'Record quality control'))),
      ])),
      _Data(url, (data) {
        if (analytics) return _Panel(_LabDetails(data));
        final rows = _rows(data);
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (rows.isEmpty)
                const _Notice('No matching laboratory records.'),
              for (final row in rows)
                if (work)
                  _Panel(_LabItem(row, role))
                else if (section == 'Orders')
                  _Panel(ExpansionTile(
                      title: Text('Order ${row['reference']}'),
                      subtitle: Text(
                          "${row['patient_name']} · ${_labTitle(row['status'])}"),
                      children: [
                        for (final item in _labList(row['items']))
                          _LabItem(item, role),
                        if (row['can_cancel'] == true)
                          TextButton(
                              onPressed: () => _labChange(
                                  context,
                                  ref,
                                  'Cancel order',
                                  "orders/${row['id']}/cancel", const []),
                              child: const Text('Cancel order')),
                      ]))
                else
                  _Panel(ExpansionTile(
                      title: Text((row['description'] ??
                              row['name'] ??
                              row['test_name'] ??
                              row['label'] ??
                              row['action'] ??
                              row.values.firstOrNull ??
                              section)
                          .toString()),
                      subtitle: Text([
                        row['code'],
                        row['campus_name'],
                        row['status']
                      ].whereType<Object>().join(' · ')),
                      children: [
                        _LabDetails(row),
                        if (section == 'Quality incidents' &&
                            role == 'lab_supervisor' &&
                            row['status'] == 'open')
                          TextButton(
                              onPressed: () => _qualityAction(
                                  context, ref, row['id'] as int),
                              child: const Text('Review incident')),
                        if (section == 'Equipment')
                          TextButton(
                              onPressed: () => _showLabHistory(
                                  context,
                                  'Equipment history',
                                  'laboratory/equipment/${row["id"]}/history/'),
                              child: const Text(
                                  'Maintenance and calibration history')),
                        if (manager &&
                            ['Test catalog', 'Equipment'].contains(section))
                          TextButton(
                              onPressed: () => _labConfigure(
                                  context, ref, section, widget.user, row),
                              child: const Text('Edit configuration')),
                      ])),
              if (data.containsKey('count'))
                _Pager(data, page, (v) => setState(() => page = v)),
            ]);
      }),
    ]);
  }
}

class _LabDetails extends StatelessWidget {
  final Json data;
  const _LabDetails(this.data);
  @override
  Widget build(BuildContext context) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        for (final e in data.entries
            .where((e) => e.value != null && e.value.toString().isNotEmpty))
          if (e.value is List &&
              (e.value as List).isNotEmpty &&
              (e.value as List).first is Map) ...[
            Text(_labTitle(e.key),
                style: Theme.of(context).textTheme.titleSmall),
            for (final row in _labList(e.value))
              Text(
                  "${row['name'] ?? row['label'] ?? ''} · ${row['count'] ?? ''}")
          ] else if (e.value is! List || (e.value as List).isNotEmpty)
            SelectionArea(
                child: Text(
                    "${_labTitle(e.key)}: ${e.value is List ? (e.value as List).join(', ') : e.value}")),
      ]);
}

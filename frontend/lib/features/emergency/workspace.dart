part of '../account.dart';

class _Emergency extends ConsumerStatefulWidget {
  const _Emergency();
  @override
  ConsumerState<_Emergency> createState() => _EmergencyState();
}

class _EmergencyState extends ConsumerState<_Emergency> {
  int? selectedUnit;
  DateTimeRange? window;
  int page = 1;
  String section = 'board';
  final historyPages = <String, int>{};
  bool overdueOnly = false;
  Json? clinicianFilter, spaceFilter;
  static const detail = _Field('detail', 'Documentation', multiline: true);
  static const patient =
      _Field('patient', 'Verified patient identifier', numeric: true, min: 1);

  Future<void> submit(int unit, String action, List<_Field> fields,
      {Json extra = const {}}) async {
    final ok = await _edit(
        context, ref, _ipdLabel(action), 'emergency/actions/$action/', fields,
        extra: {'request_key': newRequestKey(), 'unit': unit, ...extra});
    if (ok && mounted) {
      ref.invalidate(_resource);
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Emergency record saved.')));
    }
  }

  Widget boardRow(Json row, Json grant, String role, int actor) {
    final unit = grant['id'] as int;
    final visitId = row['id'].toString();
    final verified = row['verified_link'] == true;
    final due = DateTime.tryParse(row['reassess_at']?.toString() ?? '');
    final contextData = {'visit': row['id'], 'revision': row['revision']};
    final mine =
        row['nurse_id'] == actor || row['encounter__doctor__user_id'] == actor;
    final directory = 'emergency/units/$unit/';
    _Field staff(String key, String label, {String? role}) => _Field(key, label,
        lookup: _Lookup(
            '${directory}staff/', (r) => '${r["username"]} · ${r["role"]}',
            query: {if (role != null) 'role': role}));
    Widget action(String key, List<_Field> fields) => OutlinedButton(
        onPressed: () => submit(unit, key, fields, extra: contextData),
        child: Text(_ipdLabel(key)));
    return ExpansionTile(
        title: Text(
            'Patient ${row["patient_id"]}${verified ? " · Identity verified (linked)" : row["temporary"] == true ? " · Temporary identity" : ""}'),
        subtitle: Text(
            '${row["rank"] == null ? "Awaiting triage" : "Documented priority ${row["rank"]}"} · ${row["space"] ?? "Awaiting space"}\n${_when(row["arrived"])} · ${row["source"]}${due == null ? "" : " · Reassessment ${due.isBefore(DateTime.now()) ? "overdue" : "due"} ${_when(row["reassess_at"])}"}'),
        children: [
          Wrap(spacing: 8, children: [
            if (grant['triage'] == true && ['doctor', 'nurse'].contains(role))
              action('triage', [
                const _Field('rank', 'Training priority',
                    numeric: true,
                    choices: {
                      '1': 'Priority 1',
                      '2': 'Priority 2',
                      '3': 'Priority 3'
                    }),
                const _Field('reason', 'Assessment or reassessment reason'),
                const _Field(
                    'reassess_at', 'Next reassessment (ISO time with offset)',
                    optional: true)
              ]),
            if (role == 'admissions' && verified)
              action('review-link', [detail]),
            if (role == 'ward_manager' &&
                verified &&
                row['identity_review'] != null)
              TextButton(
                  onPressed: () => submit(unit, 'reverse-link', [],
                      extra: {...contextData, 'event': row['identity_review']}),
                  child: const Text('Approve identity link reversal')),
            if (role == 'admissions' && row['temporary'] == true && !verified)
              action('link-identity', [patient, detail]),
            if (role == 'ward_manager' &&
                row['encounter__doctor__user_id'] == null)
              action('assign-team',
                  [staff('doctor', 'Treating physician', role: 'doctor')]),
            if (role == 'ward_manager')
              action('assign-team',
                  [staff('nurse', 'Assigned nurse', role: 'nurse')]),
            if (mine) ...[
              if (role == 'doctor')
                action('offer-coverage', [
                  staff('recipient', 'Incoming physician', role: 'doctor'),
                  detail
                ]),
              action('move', [
                _Field('space', 'Treatment space',
                    lookup: _Lookup('${directory}spaces/',
                        (r) => '${r["label"]} · ${r["status"]}'))
              ]),
              if (['ambulance', 'transfer', 'referral'].contains(row['source']))
                action('prehospital', [
                  const _Field(
                      'source_reference', 'Ambulance or referring record'),
                  const _Field('reported_by', 'Reporting clinician or crew'),
                  const _Field('observed_at', 'Reported time with UTC offset'),
                  detail
                ]),
              for (final key in ['observation-start', 'observation-end'])
                action(key, [detail]),
              for (final key in ['handover', 'escalate', 'observation-task'])
                action(
                    key, [staff('recipient', 'Receiving clinician'), detail]),
              if (role == 'doctor')
                action('laboratory-order', [
                  const _Field('test', 'Laboratory test',
                      lookup: _Lookup('laboratory/tests/', _labTestLabel,
                          searchable: true, query: {'active': 'true'})),
                  const _Field('notes', 'Order notes', optional: true)
                ]),
              if (role == 'doctor') action('procedure', [detail]),
              if (role == 'doctor')
                action('discharge-summary', [
                  const _Field('instructions', 'Clinician instructions',
                      multiline: true),
                  const _Field('follow_up', 'Follow-up arrangements'),
                  const _Field('outstanding', 'Outstanding items')
                ]),
              if (role == 'doctor' && row['disposition'] == 'discharge')
                action('review-discharge', [
                  staff('recipient', 'Follow-up physician', role: 'doctor'),
                  const _Field('detail',
                      'Outstanding results and follow-up instructions',
                      multiline: true)
                ]),
              if (role == 'doctor' && row['disposition'] == '')
                action('decide', [
                  const _Field('outcome', 'Disposition', choices: {
                    'discharge': 'Discharge',
                    'admission': 'Inpatient admission',
                    'external-transfer': 'External transfer'
                  }),
                  detail
                ]),
              if (role == 'doctor' && row['disposition'] == 'external-transfer')
                action('accept-transfer', [
                  const _Field('facility', 'Receiving facility'),
                  const _Field('accepting_contact', 'Accepting contact'),
                  const _Field('transport_reference', 'Transport reference'),
                  detail
                ]),
              if (row['disposition'] == 'admission')
                action('ward-handover', [
                  const _Field(
                      'admission_request', 'Approved inpatient request',
                      numeric: true, min: 1),
                  detail
                ]),
              if (['discharge', 'external-transfer']
                  .contains(row['disposition']))
                action('depart', [detail]),
            ],
          ]),
          if (mine)
            _Data(
                '${directory}visits/${row["id"]}/?history_page=${historyPages[visitId] ?? 1}',
                (v) => Column(children: [
                      Text(v['complaint'] ?? ''),
                      if (role == 'doctor' && v['encounter'] != null)
                        TextButton(
                            onPressed: () =>
                                context.push('/ehr/${v["encounter"]}'),
                            child: const Text('Open EHR chart')),
                      if (role == 'nurse' && v['nursing_assignment'] != null)
                        for (final kind in ['nursing_note', 'vital'])
                          OutlinedButton(
                              onPressed: () async {
                                final saved = await _edit(
                                    context,
                                    ref,
                                    kind == 'vital'
                                        ? 'Record vital sign'
                                        : 'Record nursing note',
                                    "ehr/nursing/${v['nursing_assignment']}/record/",
                                    _clinicalFields(kind),
                                    fieldsKey: 'fields',
                                    extra: {
                                      'kind': kind,
                                      'revision': v['ehr_revision']
                                    });
                                if (saved && mounted) ref.invalidate(_resource);
                              },
                              child: Text(kind == 'vital'
                                  ? 'Record vital sign'
                                  : 'Record nursing note')),
                      for (final e
                          in (v['clinical_entries'] as List? ?? const []))
                        ListTile(
                            title: Text(_ipdLabel(e['kind'])),
                            subtitle: Text([
                              for (final f in (e['fields'] as Map).entries)
                                '${_ipdLabel(f.key)} · ${f.value}',
                              _when(e['created'])
                            ].join(' / '))),
                      if ((v['history_pages'] ?? 1) > 1)
                        _Pager({
                          'count': v['history_count'],
                          'next': v['history_page'] < v['history_pages']
                              ? true
                              : null
                        }, v['history_page'],
                            (p) => setState(() => historyPages[visitId] = p)),
                      for (final lab in (v['laboratory'] as List? ?? const []))
                        ListTile(
                            title: Text(lab['test']),
                            subtitle: Text(
                                '${lab["status"]} · ${lab["released_value"] ?? "Awaiting released result"} ${lab["unit"] ?? ""}${lab["critical_pending"] == true ? " · Acknowledgement pending" : ""}')),
                      if (role == 'doctor' &&
                          _rows(v).any((e) => ['decide', 'correct-decision']
                              .contains(e['action'])))
                        TextButton(
                            onPressed: () => submit(unit, 'correct-decision', [
                                  const _Field(
                                      'outcome', 'Corrected disposition',
                                      choices: {
                                        'discharge': 'Discharge',
                                        'admission': 'Inpatient admission',
                                        'external-transfer': 'External transfer'
                                      }),
                                  detail
                                ], extra: {
                                  ...contextData,
                                  'original_event': _rows(v).firstWhere((e) => [
                                        'decide',
                                        'correct-decision'
                                      ].contains(e['action']))['id']
                                }),
                            child: const Text('Correct disposition')),
                      if (role == 'doctor' && v['encounter'] != null)
                        OutlinedButton(
                            onPressed: () async {
                              final saved = await _edit(
                                  context,
                                  ref,
                                  'Request imaging',
                                  'radiology/actions/request-with-question/', [
                                _Field('procedure', 'Imaging procedure',
                                    lookup: _Lookup('radiology/procedures/',
                                        (r) => '${r["code"]} · ${r["name"]}')),
                                const _Field('indication', 'Indication'),
                                const _Field(
                                    'clinical_question', 'Clinical question'),
                                const _Field('priority', 'Priority', choices: {
                                  'routine': 'Routine',
                                  'urgent': 'Urgent'
                                })
                              ],
                                  extra: {
                                    'encounter': v['encounter'],
                                    'request_key': newRequestKey()
                                  });
                              if (saved && mounted) ref.invalidate(_resource);
                            },
                            child: const Text('Request imaging')),
                      for (final e in _rows(v))
                        ListTile(
                            title: Text(_ipdLabel(e['action'])),
                            subtitle: Text(
                                '${_when(e["recorded"])} · ${e["fields"]["detail"] ?? e["fields"]["reason"] ?? ""}')),
                    ]))
        ]);
  }

  @override
  Widget build(BuildContext context) => _Data('emergency/workspace/', (w) {
        final units = List<Json>.from(w['units']);
        if (units.isEmpty)
          return const Text('No active emergency department assignment.');
        final grant = units.firstWhere((g) => g['id'] == selectedUnit,
            orElse: () => units.first);
        final unit = grant['id'] as int;
        final role = w['role'] as String;
        final receivingOnly = grant['receiving_only'] == true;
        final current = receivingOnly
            ? 'inbox'
            : role == 'housekeeping'
                ? 'spaces'
                : section;
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Emergency department',
                  style: Theme.of(context).textTheme.headlineMedium),
              const Text('CareBridge Hospital 1.6 · Synthetic training'),
              DropdownButton<int>(
                  value: unit,
                  items: [
                    for (final g in units)
                      DropdownMenuItem(
                          value: g['id'] as int, child: Text(g['name']))
                  ],
                  onChanged: (v) => setState(() {
                        selectedUnit = v;
                        clinicianFilter = null;
                        spaceFilter = null;
                        overdueOnly = false;
                        page = 1;
                      })),
              Wrap(spacing: 8, children: [
                for (final s in [
                  if (!receivingOnly && role != 'housekeeping') 'board',
                  if (!receivingOnly) 'spaces',
                  if (role == 'doctor') 'followups',
                  if (['doctor', 'nurse', 'ward_manager'].contains(role))
                    'inbox',
                  if (!receivingOnly && role == 'ward_manager') 'report'
                ])
                  ChoiceChip(
                      label: Text(_ipdLabel(s)),
                      selected: current == s,
                      onSelected: (_) => setState(() {
                            section = s;
                            page = 1;
                          })),
                if (['doctor', 'nurse', 'receptionist'].contains(role))
                  for (final temp in [false, true])
                    OutlinedButton(
                        onPressed: () => submit(unit, 'arrive', [
                              if (!temp) patient,
                              const _Field('source', 'Arrival source',
                                  choices: {
                                    'walk-in': 'Walk-in',
                                    'ambulance': 'Ambulance',
                                    'referral': 'Referral',
                                    'transfer': 'Transfer',
                                    'other': 'Other'
                                  }),
                              const _Field('complaint', 'Presenting complaint',
                                  optional: true),
                            ], extra: {
                              'mode': temp ? 'temporary' : 'identified',
                              if (role == 'doctor') 'doctor': w['actor'],
                              if (role == 'nurse') 'nurse': w['actor']
                            }),
                        child: Text(temp
                            ? 'Unidentified arrival'
                            : 'Register arrival')),
              ]),
              if (current == 'board')
                Wrap(spacing: 8, children: [
                  FilterChip(
                      label: const Text('Overdue reassessment'),
                      selected: overdueOnly,
                      onSelected: (v) => setState(() {
                            overdueOnly = v;
                            page = 1;
                          })),
                  for (final isSpace in [false, true])
                    TextButton(
                        onPressed: () async {
                          final item = await showDialog<Json>(
                              context: context,
                              builder: (_) => _LookupDialog(
                                  isSpace ? 'space' : 'physician',
                                  _Lookup(
                                      'emergency/units/$unit/${isSpace ? "spaces" : "staff"}/',
                                      (r) => r[isSpace ? 'label' : 'username'].toString(),
                                      query: {
                                        if (!isSpace) 'role': 'doctor'
                                      })));
                          if (item != null && mounted)
                            setState(() {
                              if (isSpace) {
                                spaceFilter = item;
                              } else {
                                clinicianFilter = item;
                              }
                              page = 1;
                            });
                        },
                        child: Text(isSpace
                            ? (spaceFilter?['label'] ?? 'Filter space')
                            : (clinicianFilter?['username'] ??
                                'Filter physician'))),
                  if (spaceFilter != null ||
                      clinicianFilter != null ||
                      overdueOnly)
                    TextButton(
                        onPressed: () => setState(() {
                              spaceFilter = null;
                              clinicianFilter = null;
                              overdueOnly = false;
                              page = 1;
                            }),
                        child: const Text('Clear filters'))
                ]),
              _Data(
                  _url('emergency/units/$unit/$current/', {
                    'page': page,
                    if (current == 'board' && overdueOnly) 'overdue': '1',
                    if (current == 'board' && clinicianFilter != null)
                      'clinician': clinicianFilter!['id'],
                    if (current == 'board' && spaceFilter != null)
                      'space': spaceFilter!['id'],
                    if (current == 'report' && window != null)
                      'start': _date(window!.start),
                    if (current == 'report' && window != null)
                      'end': _date(window!.end)
                  }), (data) {
                if (current == 'report')
                  return Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                            'Present ${data["present"]} · Awaiting triage ${data["awaiting_triage"]} · Boarding ${data["boarding"]}'),
                        TextButton(
                            onPressed: () async {
                              final selected = await showDateRangePicker(
                                  context: context,
                                  firstDate: DateTime(2000),
                                  lastDate: DateTime.now(),
                                  initialDateRange: window);
                              if (selected != null && mounted)
                                setState(() => window = selected);
                            },
                            child: const Text('Select arrival date range')),
                        Text(
                            'Arrivals ${data["activity"]["start"]} to ${data["activity"]["end"]} · ${data["activity"]["visits"]} visits'),
                        for (final m
                            in (data['activity']['mean_minutes'] as Map)
                                .entries)
                          Text(
                              '${_ipdLabel(m.key)} · ${m.value == null ? "No eligible records" : "${m.value} min (mean)"}'),
                      ]);
                return Column(children: [
                  if (_rows(data).isEmpty)
                    const ListTile(title: Text('No records for this unit.')),
                  for (final row in _rows(data))
                    if (current == 'board')
                      boardRow(row, grant, role, w['actor'])
                    else if (current == 'followups')
                      ListTile(
                          title: Text(
                              'Patient ${row['visit__patient_id']} · Discharge follow-up'),
                          subtitle: Text(row['outstanding']),
                          trailing: TextButton(
                              onPressed: () => submit(
                                  unit, 'close-followup', [detail],
                                  extra: {'review': row['id']}),
                              child: const Text('Record follow-up')))
                    else if (current == 'spaces')
                      ListTile(
                          title: Text(row['label']),
                          subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(_ipdLabel(row['status'])),
                                Wrap(children: [
                                  if (role == 'housekeeping' &&
                                      row['status'] == 'turnover')
                                    TextButton(
                                        onPressed: () => submit(
                                            unit, 'clean', [],
                                            extra: {'space': row['id']}),
                                        child: const Text('Confirm cleaned')),
                                  for (final step in [
                                    if (role == 'ward_manager' &&
                                        row['status'] == 'turnover')
                                      'assign-cleaning',
                                    if (role == 'housekeeping' &&
                                        row['cleaner_id'] == w['actor'] &&
                                        row['status'] == 'assigned')
                                      'start-cleaning',
                                    if (role == 'housekeeping' &&
                                        row['cleaner_id'] == w['actor'] &&
                                        row['status'] == 'cleaning')
                                      'finish-cleaning',
                                    if (role == 'ward_manager' &&
                                        row['status'] == 'inspection')
                                      'inspect',
                                    if (role == 'ward_manager' &&
                                        ['available', 'turnover', 'inspection']
                                            .contains(row['status']))
                                      'maintenance',
                                    if (role == 'ward_manager' &&
                                        row['status'] == 'maintenance')
                                      'restore'
                                  ])
                                    TextButton(
                                        onPressed: () =>
                                            submit(unit, 'space-workflow', [
                                              if (step == 'assign-cleaning')
                                                _Field('cleaner',
                                                    'Assigned cleaner',
                                                    lookup: _Lookup(
                                                        'emergency/units/$unit/staff/',
                                                        (r) => r['username'],
                                                        query: {
                                                          'role': 'housekeeping'
                                                        })),
                                              const _Field('reason', 'Reason')
                                            ], extra: {
                                              'space': row['id'],
                                              'step': step
                                            }),
                                        child: Text(_ipdLabel(step)))
                                ])
                              ]))
                    else
                      ListTile(
                          title: Text(_ipdLabel(row['action'])),
                          subtitle: Text(row['fields']['detail']),
                          trailing: TextButton(
                              onPressed: () => submit(
                                      unit,
                                      row['action'] == 'observation-task'
                                          ? 'complete-task'
                                          : row['action'] == 'offer-coverage'
                                              ? 'accept-coverage'
                                              : 'acknowledge',
                                      [],
                                      extra: {
                                        'visit': row['visit_id'],
                                        'revision': row['visit__revision'],
                                        'event': row['id']
                                      }),
                              child: Text(row['action'] == 'observation-task'
                                  ? 'Complete task'
                                  : row['action'] == 'offer-coverage'
                                      ? 'Accept physician responsibility'
                                      : 'Acknowledge'))),
                  _Pager(data, page, (v) => setState(() => page = v))
                ]);
              })
            ]);
      });
}

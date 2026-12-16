part of '../account.dart';

class _Emergency extends ConsumerStatefulWidget {
  const _Emergency({required this.accountName});
  final String accountName;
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
  final boardFilters = <String, Json>{};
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

  Widget campusTransferRow(int unit, Json row) {
    final incoming = row['incoming'] == true;
    final offered = row['state'] == 'offered';
    final extra = {'transfer': row['id']};
    Widget command(String action, String label, List<_Field> fields) =>
        TextButton(
          onPressed: () => submit(unit, action, fields, extra: extra),
          child: Text(label),
        );
    const reason = _Field('reason', 'Reason', multiline: true);
    return Card(child: Padding(
      padding: const EdgeInsets.all(12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text("${row['source']} to ${row['destination']} · ${_ipdLabel(row['state'] as String)}"),
        Text("${row['patient_name']} · ${row['patient_reference']}"),
        Text(row['summary'] as String),
        Wrap(spacing: 8, children: [
          if (!incoming)
            command('withdraw-campus-transfer', 'Withdraw handover', [reason])
          else if (offered) ...[
            command('accept-campus-transfer', 'Accept handover', []),
            command('decline-campus-transfer', 'Decline handover', [reason]),
          ] else
            command('receive-campus-transfer', 'Confirm physical receipt', const [
              _Field('patient_reference', 'Confirmed patient reference'),
              _Field('patient_name', 'Confirmed patient name'),
              _Field('source_departed_at', 'Documented source departure (ISO with offset)'),
            ]),
        ]),
      ]),
    ));
  }

  Widget resuscitationTimeline(int unit, String visit, String path) {
    final page = historyPages[path] ?? 1;
    return ExpansionTile(
      title: const Text('Resuscitation timeline'),
      children: [
        _Data(_url(path, {'page': page}), (data) {
          final contextData = {'visit': visit, 'revision': data['revision']};
          const time = _Field('observed_at', 'Occurrence time (ISO with offset)');
          final open = data['open'] == true;
          final rows = _rows(data);
          Widget command(String action, String label, List<_Field> fields,
                  {Json extra = const {}}) =>
              TextButton(
                  onPressed: () => submit(unit, action, fields,
                      extra: {...contextData, ...extra}),
                  child: Text(label));
          return Column(children: [
            if (data['active_visit'] == true)
              Wrap(spacing: 8, children: [
                if (open) ...[
                  command('resuscitation-event', 'Record resuscitation event', [
                    const _Field('kind', 'Event type', choices: {
                      'observation': 'Observation',
                      'intervention': 'Intervention',
                      'team-update': 'Team update',
                    }),
                    time,
                    detail,
                  ]),
                  command('resuscitation-end', 'Document episode end', [time, detail]),
                ] else
                  command('resuscitation-start', 'Document episode start', [time, detail]),
              ]),
            if (rows.isEmpty)
              const ListTile(title: Text('No resuscitation events recorded.')),
            for (final event in rows)
              ListTile(
                title: Text(_ipdLabel((event['fields'] as Map)['kind'] as String? ??
                    event['action'] as String)),
                subtitle: Text([
                  (event['fields'] as Map)['detail'],
                  'Occurred ${_when(event['effective_at'])}',
                  'Recorded ${_when(event['recorded'])} by ${event['actor_role']} #${event['actor_id']}',
                  if ((event['fields'] as Map)['original_event'] != null)
                    "Addendum for event #${(event['fields'] as Map)['original_event']}",
                ].join('\n')),
                trailing: event['action'] == 'resuscitation-addendum'
                    ? null
                    : command('resuscitation-addendum', 'Addendum', [detail],
                        extra: {'original_event': event['id']}),
              ),
            _Pager(data, page, (p) => setState(() => historyPages[path] = p)),
          ]);
        }),
      ],
    );
  }

  Widget safeguardingDocumentation(int unit, String path, Json contextData) {
    final page = historyPages[path] ?? 1;
    return ExpansionTile(
      title: const Text('Restricted safeguarding documentation'),
      children: [
        _Data(_url(path, {'page': page}), (data) {
          return Column(children: [
            TextButton(
              onPressed: () => submit(unit, 'record-safeguarding', [
                const _Field('category', 'Record category', choices: {
                  'safeguarding': 'Safeguarding',
                  'special-population': 'Special-population support',
                }),
                detail,
              ], extra: contextData),
              child: const Text('Add restricted record'),
            ),
            for (final note in _rows(data))
              ListTile(
                title: Text(_ipdLabel(note['category'] as String)),
                subtitle: Text([
                  note['detail'],
                  '${_when(note['recorded'])} · ${note['author_role']} #${note['author_id']}',
                  if (note['amends_id'] != null) "Addendum for record #${note['amends_id']}",
                ].join('\n')),
                trailing: TextButton(
                  onPressed: () => submit(unit, 'record-safeguarding', [detail],
                      extra: {...contextData, 'original_record': note['id'],
                        'category': note['category']}),
                  child: const Text('Addendum'),
                ),
              ),
            _Pager(data, page, (p) => setState(() => historyPages[path] = p)),
          ]);
        }),
      ],
    );
  }

  Widget campusComparison(int unit) => ExpansionTile(
        title: const Text('Authorized campus comparison'),
        children: [
          _Data('emergency/units/$unit/campus-comparison/', (data) {
            final minimum = data['minimum_count'];
            String display(Json row, String field) =>
                row[field]?.toString() ?? 'Fewer than $minimum';
            return Column(children: [
              ListTile(title: Text("${data['start']} to ${data['end']}")),
              for (final row in _rows(data))
                ListTile(
                  title: Text(row['campus'] as String),
                  subtitle: Text([
                    'Arrivals ${display(row, 'arrivals')}',
                    'Departures ${display(row, 'departures')}',
                    'Triaged arrivals ${display(row, 'triaged_arrivals')}',
                  ].join(' · ')),
                ),
            ]);
          }),
        ],
      );

  Future<void> edMedicationCommand(
      String action, String title, List<_Field> fields, Json extra) async {
    final saved = await _edit(
        context, ref, title, 'nursing/actions/$action/', fields,
        extra: {...extra, 'request_key': newRequestKey()}, confirm: title);
    if (saved && mounted) ref.invalidate(_resource);
  }

  Widget edMedicationWork(Json work, String visitId) {
    final doses = (work['due_doses'] as List).cast<Json>();
    final history = (work['medication_history'] as List).cast<Json>();
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text('${work["patient"]} · ${work["patient_reference"]}',
          style: Theme.of(context).textTheme.titleMedium),
      Text('Allergy status: ${work["allergy_status"]}'),
      if (doses.isEmpty) const Text('No open training medication doses.'),
      for (final dose in doses)
        _bedsideDose(context, ref, work, dose, true, edVisit: visitId),
      for (final record in history)
        ListTile(
          title: Text(record['medicine'].toString()),
          subtitle: Text(
              '${_ipdLabel(record['effective_status'])} · ${_when(record['occurred'])}'),
          trailing: TextButton(
              onPressed: () => edMedicationCommand('request-correction',
                      'Request medication correction', const [
                    _Field('kind', 'Correction type', choices: {
                      'addendum': 'Addendum',
                      'entered_in_error': 'Entered in error',
                    }),
                    _Field('reason', 'Reason', multiline: true),
                  ], {
                    'administration': record['id']
                  }),
              child: const Text('Request correction')),
        ),
    ]);
  }

  Widget observationTrends(Json visit) {
    final series =
        (visit['observation_trends'] as List? ?? const []).cast<Json>();
    return ExpansionTile(
      title: const Text('Observation trends'),
      children: [
        if (series.isEmpty)
          const ListTile(title: Text('No structured observations.')),
        for (final observation in series)
          ExpansionTile(
            title: Text(
                '${_ipdLabel(observation['measurement'])} (${observation['unit']})'),
            subtitle:
                Text('${(observation['points'] as List).length} readings'),
            children: [
              for (final point in (observation['points'] as List).cast<Json>())
                ListTile(
                  title: Text(
                      '${point['value'] ?? "${point['systolic']}/${point['diastolic']}"} ${observation['unit']}'),
                  subtitle: Text(_when(point['observed_at'])),
                ),
            ],
          ),
      ],
    );
  }

  Widget operationsRow(int unit, String section, Json row) {
    final capacity = section == 'capacity';
    final state = row['active'] == true
        ? 'Active until ${_when(row['expires'])}'
        : row['finished'] == null
            ? 'Expired ${_when(row['expires'])}'
            : 'Ended ${_when(row['finished'])}';
    return ListTile(
      title: Text(capacity
          ? '${row['staffed_bays']} staffed bays · ${row['temporary_bays']} temporary bays'
          : row['appointment__user__username'].toString()),
      subtitle: Text(
          '$state\n${row['reason']}${row['finish_reason'] == '' ? '' : "\n${row['finish_reason']}"}'),
      trailing: row['active'] == true
          ? TextButton(
              onPressed: () => submit(
                      unit,
                      capacity ? 'finish-capacity' : 'finish-surge-duty',
                      const [
                        _Field('reason', 'Closure reason', multiline: true),
                      ],
                      extra: {
                        (capacity ? 'declaration' : 'duty'): row['id']
                      }),
              child: Text(capacity ? 'End declaration' : 'End surge duty'))
          : null,
    );
  }

  Widget resultFollowUpRow(int unit, String section, Json row) {
    final visit = {'visit': row['id'], 'revision': row['revision']};
    final patientLabel = 'Patient ${row['patient_id']}';
    final departure = 'Departed ${_when(row['departed'])}';
    if (section == 'result-followup-offers') {
      final heading = Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(patientLabel, style: Theme.of(context).textTheme.titleLarge),
          const SizedBox(height: 4),
          Text(departure, style: Theme.of(context).textTheme.bodyMedium),
        ],
      );
      final accept = FilledButton.icon(
        onPressed: () => submit(unit, 'accept-result-follow-up', const [],
            extra: {...visit, 'event': row['offer']}),
        icon: const Icon(Icons.assignment_turned_in_outlined),
        label: const Text('Accept diagnostic follow-up'),
      );
      return _Panel(
        LayoutBuilder(
          builder: (context, constraints) => constraints.maxWidth >= 500
              ? Row(children: [Expanded(child: heading), accept])
              : Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [heading, const SizedBox(height: 12), accept],
                ),
        ),
      );
    }
    final titleStyle = Theme.of(context).textTheme.titleMedium;
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      clipBehavior: Clip.antiAlias,
      child: ExpansionTile(
        key: ValueKey(row['id']),
        leading: const CircleAvatar(
          backgroundColor: AppColors.pale,
          foregroundColor: AppColors.teal,
          child: Icon(Icons.assignment_ind_outlined),
        ),
        title: Text(patientLabel, style: titleStyle),
        subtitle: Text('Assigned to you · $departure'),
        shape: const Border(),
        collapsedShape: const Border(),
        childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
        children: [
          const Divider(),
          Align(
            alignment: Alignment.centerLeft,
            child: Text('Responsible clinician · ${widget.accountName}', style: titleStyle),
          ),
          const SizedBox(height: 12),
          _Data('emergency/units/$unit/result-followups/${row['id']}/',
              (results) {
            final laboratory = (results['laboratory'] as List).cast<Json>();
            final imaging = (results['radiology'] as List).cast<Json>();
            final text = Theme.of(context).textTheme;
            return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Semantics(header: true, child: Text('Released results', style: titleStyle)),
              const SizedBox(height: 8),
              if (laboratory.isEmpty && imaging.isEmpty)
                const EmptyView('No current released results.'),
              if (laboratory.isNotEmpty)
                Text('Laboratory', style: text.labelLarge?.copyWith(color: AppColors.teal)),
              for (final result in laboratory)
                Panel(
                  color: AppColors.fog,
                  padding: 14,
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(result['item__name'].toString()),
                    subtitle: Text(
                      '${result['snapshot__value']} ${result['snapshot__unit'] ?? ''} · version ${result['version']}\n'
                      'Released ${_when(result['released_at'])}',
                    ),
                  ),
                ),
              if (imaging.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text('Imaging', style: text.labelLarge?.copyWith(color: AppColors.teal)),
              ],
              for (final result in imaging)
                Panel(
                  color: AppColors.fog,
                  padding: 14,
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(result['order__procedure__name'].toString()),
                    subtitle: Text('${result['impression']}\nReleased ${_when(result['released'])}'),
                  ),
                ),
            ]);
          }),
          const SizedBox(height: 12),
          Align(alignment: Alignment.centerLeft, child: Wrap(spacing: 8, runSpacing: 4, children: [
            OutlinedButton(
                onPressed: () => submit(
                    unit,
                    'offer-result-follow-up',
                    [
                      _Field('recipient', 'Receiving physician',
                          lookup: _Lookup('emergency/units/$unit/staff/',
                              (staff) => staff['username'].toString(),
                              query: const {'role': 'doctor'})),
                      detail,
                    ],
                    extra: visit),
                child: const Text('Offer diagnostic follow-up')),
            TextButton(
                onPressed: () => submit(
                    unit, 'close-result-follow-up', const [detail],
                    extra: visit),
                child: const Text('Close diagnostic follow-up')),
          ])),
        ],
      ),
    );
  }

  Widget boardFilterButton(int unit, String key, String label,
      {String resource = 'staff', String? staffRole}) {
    final displayKey = resource == 'staff' ? 'username' : 'label';
    return TextButton(
        onPressed: () async {
          final item = await showDialog<Json>(
              context: context,
              builder: (_) => _LookupDialog(
                  label,
                  _Lookup('emergency/units/$unit/$resource/',
                      (row) => row[displayKey].toString(),
                      query: {if (staffRole != null) 'role': staffRole})));
          if (item == null || !mounted) return;
          setState(() {
            boardFilters[key] = item;
            page = 1;
          });
        },
        child: Text(boardFilters[key]?[displayKey] ?? 'Filter $label'));
  }

  Widget boardRow(
      Json row, Json grant, String role, int actor, DateTime snapshotAt) {
    final unit = grant['id'] as int;
    final visitId = row['id'].toString();
    final verified = row['verified_link'] == true;
    final due = DateTime.tryParse(row['reassess_at']?.toString() ?? '');
    final arrived = DateTime.tryParse(row['arrived']?.toString() ?? '');
    final elapsed = arrived == null ? null : snapshotAt.difference(arrived);
    final status = [
      _when(row['arrived']),
      row['source'],
      if (elapsed != null && !elapsed.isNegative)
        'In ED ${elapsed.inHours > 0 ? "${elapsed.inHours}h " : ""}${elapsed.inMinutes.remainder(60)}m',
      if (due != null)
        'Reassessment ${due.isAfter(snapshotAt) ? "due" : "overdue"} ${_when(row['reassess_at'])}',
      if (row['assigned_observation_task'] == true) 'Observation task assigned',
      if (row['pending_laboratory'] == true) 'Laboratory pending',
      if (row['pending_radiology'] == true) 'Radiology pending',
      if (row['pending_consultation'] == true) 'Consultation pending',
    ].join(' · ');
    final area = row['area']?.toString() ?? '';
    final location = [
      if (area.isNotEmpty) area,
      row['space'] ?? 'Awaiting space',
    ].join(' · ');
    final contextData = {'visit': row['id'], 'revision': row['revision']};
    final mine =
        row['nurse_id'] == actor || row['encounter__doctor__user_id'] == actor;
    final unassigned =
        row['nurse_id'] == null && row['encounter__doctor__user_id'] == null;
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
            '${row["rank"] == null ? "Awaiting triage" : "Documented priority ${row["rank"]}"} · $location\n$status'),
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
            if ((mine || unassigned) && ['doctor', 'nurse'].contains(role))
              action('record-exceptional-departure', [
                const _Field('kind', 'Departure type', choices: {
                  'before-evaluation': 'Left before evaluation',
                  'patient-directed': 'Patient-directed departure',
                }),
                const _Field(
                    'departed_at', 'Actual departure time (ISO with offset)'),
                detail,
              ]),
            if (mine) ...[
              if (role == 'doctor')
                action('offer-coverage', [
                  staff('recipient', 'Incoming physician', role: 'doctor'),
                  detail
                ]),
              action('move', [
                _Field('space', 'Treatment space',
                    lookup: _Lookup('${directory}spaces/',
                        (r) => '${r["label"]} · ${r["status"]}',
                        query: const {'assignable': '1'}))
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
              if (role == 'doctor' && row['disposition'] == 'external-transfer' &&
                  grant['campus_transfers'] == true)
                action('offer-campus-transfer', [
                  _Field('receiving_duty', 'Receiving clinician', lookup: _Lookup(
                      '${directory}campus-transfer-options/', (r) =>
                          "${r['unit__department__location__name']} · ${r['unit__name']} · ${r['user__username']}")),
                  const _Field('detail', 'Handover and outstanding work', multiline: true),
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
                      if (v['received_campus_handover'] != null)
                        ListTile(title: const Text('Received campus handover'),
                            subtitle: Text(v['received_campus_handover'] as String)),
                      if (role == 'doctor' && v['active_campus_transfer'] == true)
                        const ListTile(title: Text('Campus handover awaiting receiving-campus receipt')),
                      resuscitationTimeline(unit, visitId, '${directory}visits/$visitId/resuscitation/'),
                      if (v['safeguarding_available'] == true)
                        safeguardingDocumentation(unit, '${directory}visits/$visitId/safeguarding/', contextData),
                      if (role == 'doctor' && v['encounter'] != null)
                        TextButton(
                            onPressed: () =>
                                context.push('/ehr/${v["encounter"]}'),
                            child: const Text('Open EHR chart')),
                      if (role == 'doctor' && v['ed_emar_demo'] == true)
                        OutlinedButton(
                            onPressed: () async {
                              final saved = await _edit(
                                  context,
                                  ref,
                                  'Create ED training prescription',
                                  'pharmacy/orders/', const [
                                _Field('code', 'Training medicine',
                                    lookup: _formulary),
                                _Field('quantity', 'Quantity',
                                    numeric: true, min: 1),
                                _Field('directions', 'Documented directions',
                                    multiline: true),
                              ],
                                  extra: {
                                    'request_key': newRequestKey(),
                                    'ed_visit': row['id'],
                                  });
                              if (saved && mounted) ref.invalidate(_resource);
                            },
                            child:
                                const Text('Create ED training prescription')),
                      for (final rx
                          in (v['ed_prescriptions'] as List? ?? const []))
                        ListTile(
                          title: Text(rx['medicine__name'].toString()),
                          subtitle: Text(
                              '${rx['status']} · dispensed ${rx['dispensed_quantity']} of ${rx['quantity']}'),
                          trailing: rx['order__id'] != null
                              ? const Text('Entered in eMAR')
                              : rx['status'] == 'Declined'
                                  ? null
                                  : TextButton(
                                      onPressed: () => edMedicationCommand(
                                              'clarify-ed-order',
                                              'Document training medication order',
                                              const [
                                                _Field('amount',
                                                    'Documented amount'),
                                                _Field('unit', 'Unit'),
                                                _Field('route',
                                                    'Documented route'),
                                                _Field('scheduled',
                                                    'Scheduled time (ISO with offset)'),
                                              ],
                                              {
                                                'ed_visit': visitId,
                                                'prescription': rx['id']
                                              }),
                                      child: const Text('Document eMAR order')),
                        ),
                      if (v['ed_medications'] is Map)
                        edMedicationWork(
                            Json.from(v['ed_medications']), visitId),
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
                      if (v['observation_period_open'] == true) ...[
                        if (v['observation_plan'] is Map)
                          ListTile(
                            title: Text(
                                'Observation review ${_when(v['observation_plan']['review_at'])}'),
                            subtitle: Text(
                                v['observation_plan']['detail'].toString()),
                          ),
                        action('observation-plan', [
                          staff('recipient', 'Reviewing care-team member'),
                          const _Field('review_at', 'Review time with offset'),
                          const _Field('detail', 'Observation plan',
                              multiline: true),
                        ]),
                      ],
                      if (v['encounter'] != null) observationTrends(v),
                      for (final consultation
                          in (v['consultations'] as List? ?? const []))
                        ListTile(
                          title: Text(consultation['destination'].toString()),
                          subtitle: Text(consultation['response_due_at'] == null
                              ? 'No response deadline'
                              : '${consultation['overdue'] == true ? "Overdue" : "Response due"} · ${_when(consultation['response_due_at'])}'),
                          trailing: PopupMenuButton<String>(
                            tooltip: 'Consultation actions',
                            onSelected: (action) => submit(unit, action, [
                              if (action == 'consultation-deadline')
                                const _Field('response_due_at',
                                    'Response deadline with offset'),
                              if (action == 'escalate-consultation')
                                staff('recipient', 'Escalation physician',
                                    role: 'doctor'),
                              const _Field('detail', 'Reason', multiline: true),
                            ], extra: {
                              ...contextData,
                              'consultation': consultation['id']
                            }),
                            itemBuilder: (_) => [
                              const PopupMenuItem(
                                  value: 'consultation-deadline',
                                  child: Text('Record response deadline')),
                              if (consultation['overdue'] == true &&
                                  consultation['escalated'] != true)
                                const PopupMenuItem(
                                    value: 'escalate-consultation',
                                    child:
                                        Text('Escalate overdue consultation')),
                            ],
                          ),
                        ),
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
        final resourceUrl = _url('emergency/units/$unit/$current/', {
          'page': page,
          if (current == 'board' && overdueOnly) 'overdue': '1',
          if (current == 'board')
            for (final filter in boardFilters.entries)
              filter.key: filter.value['id'],
          if (current == 'report' && window != null)
            'start': _date(window!.start),
          if (current == 'report' && window != null) 'end': _date(window!.end),
        });
        final followUpTitle = switch (current) {
          'result-followups' => 'Assigned follow-ups',
          'result-followup-offers' => 'Handover offers',
          _ => null,
        };
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Panel(
                color: AppColors.navy,
                child: Wrap(
                  alignment: WrapAlignment.spaceBetween,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  spacing: 24,
                  runSpacing: 12,
                  children: [
                    Semantics(
                      header: true,
                      child: Text('Emergency department',
                          style: Theme.of(context).textTheme.headlineSmall?.copyWith(color: Colors.white)),
                    ),
                    ConstrainedBox(
                      constraints: const BoxConstraints(maxWidth: 280),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          const ExcludeSemantics(
                            child: Text('Emergency unit', style: TextStyle(color: Colors.white70)),
                          ),
                          const SizedBox(height: 4),
                          Semantics(
                            label: 'Emergency unit',
                            child: DropdownButtonFormField<int>(
                              key: ValueKey(unit),
                              initialValue: unit,
                              isExpanded: true,
                              decoration: const InputDecoration(isDense: true),
                              items: [
                                for (final g in units)
                                  DropdownMenuItem(value: g['id'] as int, child: Text(g['name'])),
                              ],
                              onChanged: (v) => setState(() {
                                selectedUnit = v;
                                boardFilters.clear();
                                overdueOnly = false;
                                page = 1;
                              }),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              Wrap(spacing: 8, runSpacing: 4, children: [
                for (final s in [
                  if (!receivingOnly && role != 'housekeeping') 'board',
                  if (!receivingOnly) 'spaces',
                  if (role == 'doctor' && grant['campus_transfers'] == true) 'campus-transfers',
                  if (role == 'doctor') 'followups',
                  if (role == 'doctor') 'exceptional-departures',
                  if (!receivingOnly &&
                      ['doctor', 'ward_manager'].contains(role))
                    'departures',
                  if (role == 'doctor') 'result-followups',
                  if (role == 'doctor') 'result-followup-offers',
                  if (['doctor', 'nurse', 'ward_manager'].contains(role))
                    'inbox',
                  if (!receivingOnly && role == 'ward_manager') ...[
                    'capacity',
                    'surge-staffing',
                    'report'
                  ]
                ])
                  ChoiceChip(
                      label: Text(switch (s) {
                        'result-followups' => 'Assigned follow-ups',
                        'result-followup-offers' => 'Handover offers',
                        _ => _ipdLabel(s),
                      }),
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
              if (followUpTitle != null) ...[
                const SizedBox(height: 18),
                Semantics(
                  header: true,
                  child: Text(followUpTitle, style: Theme.of(context).textTheme.headlineSmall),
                ),
                const SizedBox(height: 10),
              ],
              if (current == 'board')
                Wrap(spacing: 8, children: [
                  FilterChip(
                      label: const Text('Overdue reassessment'),
                      selected: overdueOnly,
                      onSelected: (v) => setState(() {
                            overdueOnly = v;
                            page = 1;
                          })),
                  boardFilterButton(unit, 'clinician', 'physician',
                      staffRole: 'doctor'),
                  boardFilterButton(unit, 'nurse', 'assigned nurse',
                      staffRole: 'nurse'),
                  boardFilterButton(unit, 'area', 'treatment area',
                      resource: 'areas'),
                  boardFilterButton(unit, 'space', 'space', resource: 'spaces'),
                  TextButton.icon(
                      onPressed: () => ref.invalidate(_resource(resourceUrl)),
                      icon: const Icon(Icons.refresh),
                      label: const Text('Refresh board')),
                  if (boardFilters.isNotEmpty || overdueOnly)
                    TextButton(
                        onPressed: () => setState(() {
                              boardFilters.clear();
                              overdueOnly = false;
                              page = 1;
                            }),
                        child: const Text('Clear filters'))
                ]),
              if (current == 'capacity')
                OutlinedButton(
                  onPressed: () => submit(unit, 'declare-capacity', const [
                    _Field('staffed_bays', 'Staffed bays',
                        numeric: true, min: 0),
                    _Field('area', 'Treatment area for temporary bays',
                        optional: true),
                    _Field(
                        'temporary_bays', 'Temporary bay labels, one per line',
                        optional: true, multiline: true),
                    _Field('expires', 'Expiry time with offset'),
                    _Field('reason', 'Reason', multiline: true),
                  ]),
                  child: const Text('Declare capacity'),
                ),
              if (current == 'surge-staffing')
                OutlinedButton(
                  onPressed: () => submit(unit, 'grant-surge-duty', [
                    _Field('staff', 'Surge clinician',
                        lookup: _Lookup(
                          'emergency/units/$unit/surge-candidates/',
                          (r) => '${r['username']} · ${r['role']}',
                        )),
                    const _Field('expires', 'Duty expiry time with offset'),
                    const _Field('reason', 'Reason', multiline: true),
                  ]),
                  child: const Text('Grant surge duty'),
                ),
              _Data(resourceUrl, (data) {
                if (current == 'campus-transfers') {
                  return Column(children: [
                    if (_rows(data).isEmpty)
                      const ListTile(title: Text('No active campus handovers.')),
                    for (final row in _rows(data)) campusTransferRow(unit, row),
                    _Pager(data, page, (p) => setState(() => page = p)),
                  ]);
                }
                if (current == 'report') {
                  final consultations =
                      data['activity']['consultations'] as Map?;
                  final workload = data['workload'] as Map?;
                  final occupancy =
                      (data['activity']['occupancy_by_day'] as List? ??
                              const [])
                          .cast<Json>();
                  return Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                            'Present ${data["present"]} · Awaiting triage ${data["awaiting_triage"]} · Boarding ${data["boarding"]}'),
                        if (data['usable_bays'] != null)
                          Text(
                              'Usable bays ${data["usable_bays"]}${data["declared_staffed_bays"] == null ? "" : " · Declared staffed ${data["declared_staffed_bays"]}"}'),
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
                        if (workload != null) ...[
                          Text(
                              'Current assignments · ${workload['physicians']} physicians · ${workload['nurses']} nurses'),
                          Text(
                              'Unassigned visits · ${workload['unassigned_physician']} without a physician · ${workload['unassigned_nurse']} without a nurse'),
                          Text(
                              'Pending diagnostics · ${workload['pending_laboratory_items']} Laboratory items · ${workload['pending_radiology_orders']} radiology orders'),
                        ],
                        if (occupancy.isNotEmpty)
                          ExpansionTile(
                            title: const Text('Day-end occupancy'),
                            children: [
                              for (final day in occupancy)
                                ListTile(
                                  title: Text(day['day'].toString()),
                                  trailing: Text(
                                      '${day['present_at_day_end']} present'),
                                ),
                            ],
                          ),
                        for (final departure in (data['activity']
                                ['exceptional_departures'] as List? ??
                            const []))
                          Text(
                              '${_ipdLabel(departure['fields__kind'])} departures · ${departure['count']}'),
                        if (data['comparison_available'] == true)
                          campusComparison(unit),
                        if (consultations != null &&
                            consultations['requests'] > 0)
                          Text(
                              '${consultations['responses']} of ${consultations['requests']} consultation requests answered'),
                        if (consultations?['mean_first_response_minutes'] !=
                            null)
                          Text(
                              'Mean first consultation response · ${consultations!['mean_first_response_minutes']} min'),
                        for (final m
                            in (data['activity']['mean_minutes'] as Map)
                                .entries)
                          Text(
                              '${_ipdLabel(m.key)} · ${m.value == null ? "No eligible records" : "${m.value} min (mean)"}'),
                      ]);
                }
                final snapshotAt =
                    DateTime.tryParse(data['as_of']?.toString() ?? '') ??
                        DateTime.now();
                return Column(crossAxisAlignment: followUpTitle == null
                    ? CrossAxisAlignment.center : CrossAxisAlignment.stretch, children: [
                  if (_rows(data).isEmpty)
                    if (followUpTitle != null)
                      EmptyView(current == 'result-followup-offers'
                          ? 'No handovers awaiting your acceptance.'
                          : 'No diagnostic follow-ups assigned to you.')
                    else
                      const ListTile(title: Text('No records for this unit.')),
                  for (final row in _rows(data))
                    if (current == 'result-followups' ||
                        current == 'result-followup-offers')
                      resultFollowUpRow(unit, current, row)
                    else if (current == 'capacity' ||
                        current == 'surge-staffing')
                      operationsRow(unit, current, row)
                    else if (current == 'departures')
                      ListTile(
                        title: Text('Patient ${row['visit__patient_id']}'),
                        subtitle: Text(
                            '${_ipdLabel(row['departure_kind'] ?? 'Routine departure')} · ${_when(row['visit__departed'])}'),
                        trailing: TextButton(
                          onPressed: () => submit(unit, 'correct-departure', [
                            const _Field('departed_at',
                                'Actual departure time with offset'),
                            if (row['action'] == 'record-exceptional-departure')
                              const _Field('kind', 'Corrected departure type',
                                  optional: true,
                                  choices: {
                                    'before-evaluation': 'Before evaluation',
                                    'patient-directed': 'Patient-directed',
                                  }),
                            const _Field('detail', 'Correction reason',
                                multiline: true),
                          ], extra: {
                            'visit': row['visit_id'],
                            'revision': row['visit__revision'],
                            'original_event': row['id'],
                            if (row['correction_event'] != null)
                              'previous_event': row['correction_event'],
                          }),
                          child: const Text('Correct departure'),
                        ),
                      )
                    else if (current == 'exceptional-departures')
                      ExpansionTile(
                          title: Text('Patient ${row['visit__patient_id']}'),
                          subtitle: Text(
                              '${_ipdLabel(row['departure_kind'] ?? row['fields__kind'])} · ${_when(row['visit__departed'])}'),
                          children: [
                            _Data(
                                'emergency/units/$unit/visits/${row['visit_id']}/',
                                (record) => Column(children: [
                                      for (final item
                                          in (record['laboratory'] as List? ??
                                              const []))
                                        ListTile(
                                            title: Text(item['test']),
                                            subtitle: Text(
                                                '${_ipdLabel(item['status'])}'
                                                '${item['released_value'] == null ? '' : ' · ${item['released_value']} ${item['unit'] ?? ''}'}')),
                                    ])),
                          ])
                    else if (current == 'board')
                      boardRow(row, grant, role, w['actor'], snapshotAt)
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
                                if (row['temporary_capacity_id'] != null)
                                  Text(row['usable'] == true
                                      ? 'Temporary bay'
                                      : 'Temporary capacity ended'),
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

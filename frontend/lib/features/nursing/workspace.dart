part of '../account.dart';

class _NursingManagement extends ConsumerStatefulWidget {
  const _NursingManagement();
  @override
  ConsumerState<_NursingManagement> createState() => _NursingManagementState();
}

class _NursingManagementState extends ConsumerState<_NursingManagement> {
  String? selection;
  int page = 1;
  int? chart;
  DateTimeRange? period;
  Future<void> choosePeriod() async {
    final now = DateTime.now();
    final picked = await showDateRangePicker(
        context: context,
        firstDate: DateTime(2000),
        lastDate: DateTime(now.year + 1),
        initialDateRange: period);
    if (picked != null && mounted)
      setState(() {
        period = picked;
        page = 1;
      });
  }

  static const groups = {
    'staff': ['profile', 'credential'],
    'credentials': ['credential', 'revoke-credential'],
    'policies': ['staffing-policy', 'demo-alert-rule'],
    'assessment-templates': ['assessment-template', 'assess'],
    'shift-templates': ['shift-template', 'schedule-template'],
    'incidents': ['review-incident'],
    'alerts': ['alert-step'],
    'shifts': [
      'change-shift',
      'schedule',
      'approve-leave',
      'shift-state',
      'attendance'
    ],
    'assignments': [
      'assign-patient',
      'end-duty',
      'observation',
      'start-activity',
      'present-handover'
    ],
    'placements': ['assign-patient', 'clarify-order'],
    'activities': [
      'plan-task',
      'correct-assessment',
      'update-activity',
      'correct-note',
      'start-activity'
    ],
    'observations': ['observation'],
    'handovers': ['present-handover', 'acknowledge-handover'],
    'orders': [
      'set-course',
      'clarify-order',
      'review-order',
      'change-order',
      'stop-order'
    ],
    'medication-schedules': [
      'verify-dose',
      'second-check',
      'record-administration',
      'record-not-given'
    ],
    'administrations': ['request-correction'],
    'corrections': ['approve-correction'],
  };

  Future<void> write(String name, Map schema, Json original) async {
    final fields = <_Field>[];
    for (final e in schema.entries) {
      final label = _ipdLabel(e.key);
      fields.add(_Field(
          e.key, e.value == 'time' ? '$label (ISO date and UTC offset)' : label,
          numeric: e.value == 'id',
          min: e.value == 'id' ? 1 : null,
          multiline: e.value is int && e.value >= 500,
          choices: e.value is List
              ? {for (final v in e.value) v.toString(): _ipdLabel(v.toString())}
              : e.value == 'bool'
                  ? {'true': 'Yes', 'false': 'No'}
                  : null));
    }
    final saved = await _edit(
        context, ref, _ipdLabel(name), 'nursing/actions/$name/', fields,
        original: original,
        extra: {'request_key': newRequestKey()},
        description: name == 'record-administration'
            ? 'Confirm a fictional administration only after reviewing the patient, order, supply and verification.'
            : null,
        confirm: _ipdLabel(name));
    if (saved && mounted) {
      ref.invalidate(_resource);
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          content: Text(name == 'verify-dose'
              ? 'Verification attempt recorded. Review its ID and match status in Verifications.'
              : '${_ipdLabel(name)} recorded.')));
    }
  }

  Widget fields(Json row) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        for (final e in row.entries) ...[
          if (e.value is List && (e.value as List).isNotEmpty)
            Text(_ipdLabel(e.key)),
          if (e.value is List)
            for (final item in e.value)
              if (item is Map) fields(Json.from(item)),
          if (e.value is Map) ...[
            Text(_ipdLabel(e.key)),
            fields(Json.from(e.value))
          ],
          if (e.value != null && e.value is! List && e.value is! Map)
            SelectableText('${_ipdLabel(e.key)}: ${e.value}')
        ]
      ]);
  @override
  Widget build(BuildContext context) => _Data('nursing/workspace/', (cap) {
        final sections = List<String>.from(cap['resources']);
        if (sections.isEmpty)
          return const _Notice('No nursing workspace assigned.');
        final section = selection ??
            (sections.contains('assignments') ? 'assignments' : sections.first);
        final actions = Map<String, dynamic>.from(cap['actions']);
        return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Nursing management',
                  style: Theme.of(context).textTheme.headlineSmall),
              Text(cap['demo_emar'] == true
                  ? 'Synthetic medication recording enabled'
                  : 'Medication recording disabled'),
              Wrap(spacing: 6, children: [
                for (final s in sections)
                  ChoiceChip(
                      label: Text(_ipdLabel(s)),
                      selected: s == section,
                      onSelected: (_) => setState(() {
                            selection = s;
                            page = 1;
                            chart = null;
                          }))
              ]),
              if (section == 'reports')
                TextButton(
                    onPressed: choosePeriod,
                    child: Text(period == null
                        ? 'Choose reporting dates'
                        : 'Change reporting dates')),
              if (chart != null)
                _Data(
                    'nursing/chart/$chart/',
                    (data) => _Panel(Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                  '${data["patient"]} · ${data["patient_reference"]}',
                                  style:
                                      Theme.of(context).textTheme.titleLarge),
                              Text('Allergy status: ${data["allergy_status"]}'),
                              for (final substance
                                  in data['active_allergies'] ?? [])
                                Text('Documented allergy: $substance'),
                              Text('${data["ward"]} · Bed ${data["bed"]}'),
                              if (data['placement'] is int)
                                _ObservationTrends(data['placement'],
                                    key: ValueKey(data['placement'])),
                              for (final dose in data['due_doses'] ?? [])
                                _bedsideDose(context, ref, Json.from(data),
                                    Json.from(dose), cap['demo_emar'] == true),
                              for (final key in [
                                'pending_activities',
                                'incoming_handovers',
                                'open_alerts',
                                'discharge_work',
                                'pending_transfers',
                                'medication_history'
                              ])
                                if ((data[key] as List?)?.isNotEmpty ==
                                    true) ...[
                                  Text(_ipdLabel(key)),
                                  for (final item in data[key])
                                    fields(Json.from(item))
                                ],
                              for (final entry in data['recent_entries'] ?? [])
                                fields(Json.from(entry)),
                              TextButton(
                                  onPressed: () => setState(() => chart = null),
                                  child: const Text('Close chart'))
                            ]))),
              Wrap(spacing: 6, children: [
                for (final a in groups[section] ?? const <String>[])
                  if (actions.containsKey(a))
                    OutlinedButton(
                        onPressed: () => write(a, actions[a], {}),
                        child: Text(_ipdLabel(a)))
              ]),
              _Data(
                  _url('nursing/$section/', {
                    'page': page,
                    if (section == 'reports' && period != null) ...{
                      'start': period!.start.toUtc().toIso8601String(),
                      'end': DateTime(period!.end.year, period!.end.month,
                              period!.end.day + 1)
                          .toUtc()
                          .toIso8601String()
                    }
                  }),
                  (data) => Column(children: [
                        if (_rows(data).isEmpty)
                          const _Notice(
                              'No nursing records in your current scope.'),
                        for (final row in _rows(data))
                          _Panel(ExpansionTile(
                              title: Text((row['patient'] ??
                                      row['staff_code'] ??
                                      row['order__prescription__medicine__name'] ??
                                      row['kind'] ??
                                      _ipdLabel(section))
                                  .toString()),
                              subtitle: Text([
                                if (row['id'] != null) '#${row["id"]}',
                                row['state'] ?? row['status'],
                                row['due'] ?? row['starts']
                              ].whereType<Object>().join(' · ')),
                              children: [
                                fields(row),
                                if (section == 'ed-dose-checks' &&
                                    actions.containsKey('assign-ed-dose-checker'))
                                  TextButton(
                                      onPressed: () =>
                                          write('assign-ed-dose-checker',
                                              actions['assign-ed-dose-checker'],
                                              {'verification': row['id']}),
                                      child: const Text('Assign independent checker')),
                                if (section == 'ed-dose-checks' &&
                                    actions.containsKey('second-check-ed-dose'))
                                  TextButton(
                                      onPressed: () => write(
                                          'second-check-ed-dose',
                                          actions['second-check-ed-dose'], {
                                        'ed_visit': row['ed_visit'],
                                        'verification': row['id'],
                                        'occurrence': row['occurrence_id'],
                                        'scheduled_time': row['due'],
                                      }),
                                      child: const Text('Record independent check')),
                                if (section == 'orders' &&
                                    row['state'] == 'clarified' &&
                                    actions.containsKey('review-order'))
                                  TextButton(
                                      onPressed: () => write(
                                          'review-order', actions['review-order'], {
                                        'order': row['id'],
                                        'revision': row['revision']
                                      }),
                                      child: const Text('Review training order')),
                                if (section == 'corrections' &&
                                    row['reviewed'] == null &&
                                    actions.containsKey('approve-correction'))
                                  TextButton(
                                      onPressed: () => write(
                                          'approve-correction',
                                          actions['approve-correction'],
                                          {'correction': row['id']}),
                                      child: const Text('Review correction')),
                                if (section == 'assignments' &&
                                    row['placement'] != null &&
                                    sections.contains('observations'))
                                  TextButton(
                                      onPressed: () => setState(
                                          () => chart = row['placement']),
                                      child: const Text('Open nursing chart'))
                              ])),
                        _Pager(data, page, (v) => setState(() => page = v))
                      ]))
            ]);
      });
}

class _ObservationTrends extends StatefulWidget {
  final int placement;
  const _ObservationTrends(this.placement, {super.key});
  @override
  State<_ObservationTrends> createState() => _ObservationTrendsState();
}

class _ObservationTrendsState extends State<_ObservationTrends> {
  String measurement = 'temperature';
  DateTimeRange? range;
  Future<void> pick() async {
    final now = DateTime.now();
    final value = await showDateRangePicker(
        context: context,
        firstDate: DateTime(2000),
        lastDate: now,
        initialDateRange: range);
    if (mounted && value != null) setState(() => range = value);
  }

  @override
  Widget build(BuildContext context) {
    final dates = range;
    return ExpansionTile(title: const Text('Observation trends'), children: [
      DropdownButton<String>(
          value: measurement,
          items: [
            for (final m in [
              'temperature',
              'heart_rate',
              'respiratory_rate',
              'oxygen_saturation',
              'height',
              'weight'
            ])
              DropdownMenuItem(value: m, child: Text(_ipdLabel(m)))
          ],
          onChanged: (v) {
            if (v != null) setState(() => measurement = v);
          }),
      TextButton(
          onPressed: pick,
          child: Text(dates == null
              ? 'Choose measurement dates'
              : 'Change measurement dates')),
      if (dates != null)
        _Data(
            _url('nursing/chart/${widget.placement}/trend/', {
              'measurement': measurement,
              'start': dates.start.toUtc().toIso8601String(),
              'end':
                  DateTime(dates.end.year, dates.end.month, dates.end.day + 1)
                      .toUtc()
                      .toIso8601String()
            }), (data) {
          final rows = _rows(data);
          if (rows.isEmpty)
            return const Text('No measurements in this interval.');
          final points = [
            for (final row in rows)
              Offset(
                  DateTime.parse(row['measured'])
                      .millisecondsSinceEpoch
                      .toDouble(),
                  double.parse(row['fields']['value'].toString()))
          ];
          return Column(children: [
            Text(
                '${_ipdLabel(measurement)} (${data["unit"]}) · earliest to latest'),
            SizedBox(
                height: 100,
                width: double.infinity,
                child: CustomPaint(
                    painter: _ObservationPlot(
                        points, Theme.of(context).colorScheme.primary))),
            if (data['truncated'] == true)
              const Text(
                  'Showing the latest 200 measurements. Choose a shorter interval for more detail.'),
            for (final row in rows)
              Text(
                  '${row["measured"]} · ${row["fields"]["value"]} ${data["unit"]} · ${row["fields"]["source"] ?? "Source unspecified"}')
          ]);
        })
    ]);
  }
}

class _ObservationPlot extends CustomPainter {
  final List<Offset> points;
  final Color color;
  _ObservationPlot(this.points, this.color);
  @override
  void paint(Canvas canvas, Size size) {
    if (points.isEmpty) return;
    var low = points.first.dy, high = low;
    for (final p in points) {
      if (p.dy < low) low = p.dy;
      if (p.dy > high) high = p.dy;
    }
    final first = points.first.dx,
        last = points.last.dx,
        paint = Paint()..color = color;
    for (final p in points) {
      final x = last == first ? 0.5 : (p.dx - first) / (last - first);
      final y = high == low ? 0.5 : (p.dy - low) / (high - low);
      canvas.drawCircle(
          Offset(5 + x * (size.width - 10),
              size.height - 5 - y * (size.height - 10)),
          3,
          paint);
    }
  }

  @override
  bool shouldRepaint(_ObservationPlot old) =>
      old.points != points || old.color != color;
}

Widget _bedsideDose(BuildContext context, WidgetRef ref, Json data, Json dose,
    bool enabled, {String? edVisit}) {
  Future<void> bedsideCommand(String action, String title, Json chartData,
      Json dose, List<_Field> fields, Json extra,
      {Json initial = const {}}) async {
    final details =
        '${chartData["patient"]} · ${chartData["patient_reference"]}\n'
        '${dose["medicine"]} · ${dose["amount"]} ${dose["unit"]} · ${dose["route"]}\n'
        'Scheduled ${dose["due"]}\nAllergy status: ${chartData["allergy_status"]}';
    final endpoint = edVisit == null
        ? action
        : ({
            'verify-dose': 'verify-ed-dose',
            'record-administration': 'record-ed-administration',
            'record-not-given': 'record-ed-not-given',
          }[action]!);
    final saved =
        await _edit(context, ref, title, 'nursing/actions/$endpoint/', fields,
            description: details,
            original: initial,
            extra: {
              if (edVisit == null) 'placement': chartData['placement'],
              if (edVisit != null) 'ed_visit': edVisit,
              'occurrence': dose['id'],
              'request_key': newRequestKey(),
              ...extra
            },
            confirm: title);
    if (saved && context.mounted) ref.invalidate(_resource);
  }

  final supplies = <String, String>{
    for (final stock in dose['supplies'])
      stock['id'].toString(): 'Lot ${stock["lot"]} · issue ${stock["id"]}'
  };
  return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
    Text(
        '${dose["medicine"]} · ${dose["amount"]} ${dose["unit"]} · ${dose["route"]}'),
    Text('Scheduled ${dose["due"]}'),
    if (dose['verification'] != null)
      Text(dose['matched'] == true
          ? 'Identifiers matched'
          : 'Identifier mismatch'),
    if (enabled)
      Wrap(spacing: 8, children: [
        OutlinedButton(
            onPressed: () => bedsideCommand(
                    'verify-dose', 'Verify identifiers', data, dose, const [
                  _Field('patient_identifier', 'Wristband identifier'),
                  _Field('package_identifier', 'Package identifier')
                ], {
                  'method': 'manual'
                }),
            child: const Text('Verify identifiers')),
        if (dose['matched'] == true && supplies.isNotEmpty)
          OutlinedButton(
              onPressed: () => bedsideCommand('record-administration',
                      'Confirm administration', data, dose, [
                    _Field('supply', 'Dispensed lot',
                        choices: supplies, numeric: true),
                    const _Field(
                        'occurred', 'Actual occurrence time with offset')
                  ], {
                    'verification': dose['verification'],
                    'scheduled_time': dose['due'],
                    'amount': dose['amount'],
                    'unit': dose['unit'],
                    'route': dose['route'],
                    'confirm': true,
                    'allergy_reviewed': true
                  },
                      initial: {
                        if (supplies.length == 1)
                          'supply': supplies.keys.single,
                        'occurred': DateTime.now().toUtc().toIso8601String()
                      }),
              child: const Text('Review dose and allergies')),
        TextButton(
            onPressed: () => bedsideCommand('record-not-given',
                    'Record nonadministration', data, dose, const [
                  _Field('status', 'Outcome', choices: {
                    'refused': 'Refused',
                    'held': 'Held',
                    'omitted': 'Omitted',
                    'delayed': 'Delayed',
                    'unavailable': 'Unavailable'
                  }),
                  _Field('reason', 'Reason'),
                  _Field('occurred', 'Actual occurrence time with offset')
                ], {},
                    initial: {
                      'occurred': DateTime.now().toUtc().toIso8601String()
                    }),
            child: const Text('Record nonadministration'))
      ])
  ]);
}

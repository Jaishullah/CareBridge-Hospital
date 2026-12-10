part of '../account.dart';

const _entryLabels = {
  'note': 'Clinical note',
  'history': 'Medical history',
  'allergy': 'Allergy',
  'diagnosis': 'Diagnosis',
  'problem': 'Longitudinal problem',
  'allergy_review': 'Allergy review',
  'vital': 'Vital sign',
  'blood_pressure': 'Blood pressure',
  'plan': 'Care plan',
  'medication_history': 'Reported medication',
  'addendum': 'Signed note addendum',
};
const _measurements = {
  'respiratory_rate': 'Respiratory rate (breaths/min)',
  'heart_rate': 'Heart rate (beats/min)',
  'temperature': 'Temperature (°C)',
  'weight': 'Weight (kg)',
  'height': 'Height (cm)',
  'oxygen_saturation': 'Oxygen saturation (%)'
};
Map<String, String> _options(List<String> items) =>
    {for (final item in items) item: item};
List<_Field> _clinicalFields(String kind) {
  switch (kind) {
    case 'problem':
      return [
        const _Field('condition', 'Problem'),
        _Field('status', 'Problem status',
            choices: _options(
                ['active', 'resolved', 'historical', 'entered in error'])),
        const _Field('onset', 'Reported onset', optional: true)
      ];
    case 'allergy_review':
      return [
        _Field('assessment', 'Assessment',
            choices: _options([
              'allergies reported',
              'none reported during review',
              'unknown',
              'incomplete'
            ])),
        _Field('source', 'Information source',
            choices: _options(['patient', 'caregiver', 'clinical record'])),
        const _Field('comment', 'Review comment')
      ];
    case 'note':
      return [
        _Field('note_type', 'Note type',
            optional: true,
            choices: _options([
              'consultation',
              'progress',
              'follow-up',
              'procedure',
              'discharge'
            ])),
        const _Field('subject', 'Subject'),
        const _Field('detail', 'Documentation', multiline: true)
      ];
    case 'history':
      return [
        _Field('category', 'History type',
            choices: _options([
              'medical',
              'surgical',
              'family',
              'social',
              'hospitalization',
              'immunization',
              'risk factor'
            ])),
        const _Field('subject', 'Subject'),
        const _Field('detail', 'History', multiline: true),
        _Field('source', 'Information source',
            optional: true,
            choices: _options(['patient', 'caregiver', 'clinical record'])),
        _Field('verification', 'Verification',
            optional: true,
            choices: _options(['reported', 'verified', 'entered in error']))
      ];
    case 'allergy':
      return [
        const _Field('substance', 'Substance'),
        const _Field('reaction', 'Reaction'),
        _Field('severity', 'Reported severity',
            optional: true,
            choices: _options(['mild', 'moderate', 'severe', 'unknown'])),
        _Field('verification', 'Verification',
            optional: true, choices: _options(['reported', 'confirmed'])),
        _Field('status', 'Allergy status',
            choices: _options(['active', 'inactive', 'refuted']))
      ];
    case 'diagnosis':
      return [
        const _Field('condition', 'Condition'),
        _Field('status', 'Diagnostic status',
            choices: _options(['provisional', 'confirmed', 'resolved']))
      ];
    case 'plan':
      return [
        _Field('status', 'Plan status',
            optional: true,
            choices: _options(['planned', 'active', 'completed', 'cancelled'])),
        _Field('goal', 'Goal'),
        _Field('action', 'Planned action', multiline: true),
        _Field('follow_up', 'Follow-up')
      ];
    case 'medication_history':
      return [
        const _Field('medicine', 'Medication'),
        _Field('source', 'Reported by',
            choices: _options(['patient', 'caregiver', 'external record'])),
        _Field('status', 'Medication status',
            choices: _options(['taking', 'stopped', 'unknown']))
      ];
    case 'blood_pressure':
      return const [
        _Field('systolic', 'Systolic (mmHg)'),
        _Field('diastolic', 'Diastolic (mmHg)'),
        _Field('observed_at', 'Observation time (ISO 8601 with offset)',
            optional: true)
      ];
    case 'vital':
      return const [
        _Field('measurement', 'Measurement and unit', choices: _measurements),
        _Field('value', 'Measured value'),
        _Field('observed_at', 'Observation time (ISO 8601 with offset)',
            optional: true)
      ];
    default:
      return const [
        _Field('subject', 'Subject'),
        _Field('detail', 'Documentation', multiline: true)
      ];
  }
}

class EhrChart extends ConsumerWidget {
  final String appointment;
  const EhrChart({super.key, required this.appointment});
  String get url => int.tryParse(appointment) != null
      ? 'ehr/appointments/$appointment/'
      : 'ehr/encounters/$appointment/';
  Future<void> record(
      BuildContext context, WidgetRef ref, Json visit, String kind,
      [Json? prior]) async {
    String? reason;
    if (prior != null) {
      var text = '';
      reason = await showDialog<String>(
          context: context,
          builder: (ctx) => AlertDialog(
                  title: const Text('Reason for correction'),
                  content:
                      TextField(onChanged: (s) => text = s, maxLength: 300),
                  actions: [
                    TextButton(
                        onPressed: () => Navigator.pop(ctx),
                        child: const Text('Cancel')),
                    FilledButton(
                        onPressed: () {
                          if (text.trim().isNotEmpty)
                            Navigator.pop(ctx, text.trim());
                        },
                        child: const Text('Continue'))
                  ]));
      if (reason == null || !context.mounted) return;
    }
    final saved = await _edit(context, ref, _entryLabels[kind]!,
        '${url}entries/', _clinicalFields(kind),
        original: prior == null
            ? {}
            : Map<String, dynamic>.from(prior['fields'] as Map),
        fieldsKey: 'fields',
        extra: {
          'revision': visit['revision'],
          'kind': kind,
          if (prior != null) 'corrects': prior['id'],
          if (reason != null) 'reason': reason
        });
    if (saved && context.mounted) ref.invalidate(_resource(url));
  }

  Future<void> action(BuildContext context, WidgetRef ref, String path,
      String title, String message,
      [Json data = const {}]) async {
    final saved = await _edit(context, ref, title, '$url$path/', const [],
        extra: data, description: message, confirm: title);
    if (saved && context.mounted) ref.invalidate(_resource(url));
  }

  Future<void> export(BuildContext context, WidgetRef ref) async {
    try {
      final bundle = await ref.read(apiProvider).post('${url}export/');
      if (!context.mounted) return;
      await showDialog<void>(
          context: context,
          builder: (ctx) => AlertDialog(
                  scrollable: true,
                  title: const Text('FHIR R4 collection'),
                  content: SelectableText(
                      const JsonEncoder.withIndent('  ').convert(bundle)),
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

  @override
  Widget build(BuildContext context, WidgetRef ref) =>
      ref.watch(sessionProvider).when(
          loading: () => const LinearProgressIndicator(),
          error: (e, _) => _Notice(_error(e)),
          data: (user) => user == null
              ? AuthScreen(next: '/ehr/$appointment')
              : _Data(url, (chart) {
                  final visit = chart['visit'] as Json?;
                  final patient = user['role'] == 'patient';
                  final signed = visit?['signed'] != null;
                  final entries =
                      (visit?['entries'] as List? ?? []).cast<Json>();
                  final superseded = entries
                      .map((e) => e['corrects_id'])
                      .whereType<int>()
                      .toSet();
                  final findings = (chart['findings'] as List).cast<Json>();
                  final activeAllergies = findings
                      .where((f) =>
                          f['kind'] == 'allergy' &&
                          f['fields']['status'] == 'active')
                      .toList();
                  final review = chart['allergy_review'] as Json?;
                  final prescriptions =
                      (chart['prescriptions'] as List).cast<Json>();
                  final previous = (chart['previous'] as List).cast<Json>();
                  return _PageFrame(
                      chart['patient'].toString(),
                      'Patient chart · ${chart['campus']} · ${chart['doctor']}',
                      Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Wrap(spacing: 8, children: [
                              TextButton.icon(
                                  onPressed: () => showDialog<void>(
                                      context: context,
                                      builder: (_) => _TimelineDialog(url)),
                                  icon: const Icon(Icons.history),
                                  label: const Text('Clinical timeline')),
                              TextButton.icon(
                                  onPressed: () => context.go('/dashboard'),
                                  icon: const Icon(Icons.arrow_back),
                                  label: const Text('Appointments')),
                              TextButton.icon(
                                  onPressed: () =>
                                      ref.invalidate(_resource(url)),
                                  icon: const Icon(Icons.refresh),
                                  label: const Text('Refresh chart'))
                            ]),
                            _Panel(Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('Allergies',
                                      style: Theme.of(context)
                                          .textTheme
                                          .titleMedium),
                                  if (activeAllergies.isEmpty && review == null)
                                    const Text(
                                        'Allergy review status unknown.'),
                                  for (final a in activeAllergies)
                                    Text(
                                        "${a['fields']['substance']} · ${a['fields']['reaction']}"),
                                  if (review != null)
                                    Text(
                                        "Last review: ${review['fields']['assessment']} · ${_when(review['created'])}")
                                ])),
                            _Panel(Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('Encounter',
                                      style: Theme.of(context)
                                          .textTheme
                                          .titleLarge),
                                  if(!patient && visit!=null && visit['signed']==null && chart['inpatient']==null)
                                    TextButton.icon(icon:const Icon(Icons.bed), label:const Text('Request inpatient admission'),
                                      onPressed:()async{
                                        final saved=await _edit(context,ref,'Request inpatient admission','inpatient/actions/request-admission/',const [
                                          _Field('ward','Requested ward',lookup:_Lookup('inpatient/wards/',_departmentLabel,searchable:true)),
                                          _Field('reason','Admission reason',multiline:true),_Field('kind','Admission type'),
                                          _Field('requested_date','Requested date (YYYY-MM-DD)'),
                                          _Field('priority','Priority',choices:{'routine':'Routine','urgent':'Urgent','immediate':'Immediate'}),
                                          _Field('accessible','Accessible room required',choices:{'true':'Yes','false':'No'})
                                        ],extra:{'encounter':visit['id'],'request_key':newRequestKey()});
                                        if(saved && context.mounted){ref.invalidate(_resource);ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Admission requested')));}
                                      }),
                                  if(chart['inpatient'] is Map)...[
                                    Text('Active admission #${chart["inpatient"]["stay"]} · ${chart["inpatient"]["ward"]} · Bed ${chart["inpatient"]["bed"]}'),
                                    Text('Assigned nurses: ${(chart["inpatient"]["nurses"] as List).join(", ")}'),
                                    Text('Completed moves: ${(chart["inpatient"]["transfers"] as List).join(", ")}'),
                                  ],
                                  if (chart['patient_reference'] != null)
                                    Text(
                                        'Patient ID ${chart['patient_reference']}'),
                                  SelectableText(chart['appointment'] == null
                                      ? 'Unscheduled outpatient visit'
                                      : 'Booking ${chart['appointment']}'),
                                  if (visit == null)
                                    Text(patient
                                        ? 'No signed record is available for this visit.'
                                        : 'No encounter documentation yet.'),
                                  if (chart['can_open'] == true)
                                    FilledButton(
                                        onPressed: () => action(
                                            context,
                                            ref,
                                            'start',
                                            'Open encounter',
                                            'Begin documentation for this appointment?'),
                                        child: const Text('Open encounter')),
                                  if (visit != null) ...[
                                    Text(signed
                                        ? 'Signed ${_when(visit['signed'])}'
                                        : 'Draft · opened ${_when(visit['started'])}'),
                                    if (!patient)
                                      Wrap(
                                          spacing: 6,
                                          runSpacing: 4,
                                          children: [
                                            for (final kind in signed
                                                ? ['addendum']
                                                : _entryLabels.keys.where(
                                                    (k) => k != 'addendum'))
                                              OutlinedButton(
                                                  child:
                                                      Text(_entryLabels[kind]!),
                                                  onPressed: () => record(
                                                      context,
                                                      ref,
                                                      visit,
                                                      kind)),
                                            if (!signed &&
                                                entries.any((e) =>
                                                    e['kind'] == 'note' &&
                                                    e['withdrawal__reason'] ==
                                                        null &&
                                                    !superseded
                                                        .contains(e['id'])))
                                              FilledButton(
                                                  onPressed: () => action(
                                                          context,
                                                          ref,
                                                          'sign',
                                                          'Sign encounter',
                                                          'Release this visit to the patient. Later changes retain the original documentation.',
                                                          {
                                                            'revision': visit[
                                                                'revision']
                                                          }),
                                                  child: const Text(
                                                      'Sign encounter'))
                                          ]),
                                    if (signed)
                                      Wrap(spacing: 8, children: [
                                        if (patient)
                                          OutlinedButton(
                                              onPressed: () => action(
                                                      context,
                                                      ref,
                                                      'consent',
                                                      visit['export_allowed'] ==
                                                              true
                                                          ? 'Revoke export'
                                                          : 'Authorize export',
                                                      'This controls future FHIR exports of this encounter for you and your documenting doctor.',
                                                      {
                                                        'revision':
                                                            visit['revision'],
                                                        'granted': visit[
                                                                'export_allowed'] !=
                                                            true
                                                      }),
                                              child: Text(
                                                  visit['export_allowed'] ==
                                                          true
                                                      ? 'Revoke export'
                                                      : 'Authorize export')),
                                        if (visit['export_allowed'] == true)
                                          TextButton(
                                              onPressed: () =>
                                                  export(context, ref),
                                              child: const Text(
                                                  'View FHIR export'))
                                      ]),
                                  ]
                                ])),
                            if ((chart['radiology_reports'] as List?)?.isNotEmpty==true)
                              _Panel(ExpansionTile(title:const Text('Radiology reports'),children:[
                                for(final report in chart['radiology_reports']) ListTile(
                                  title:Text('${report["procedure"]} · version ${report["version"]}'),
                                  subtitle:Text('${report["accession"]}\nFindings: ${report["findings"]}\nImpression: ${report["impression"]}'))
                              ])),
                            if (visit != null)
                              _WorkflowPanel(
                                  url: url,
                                  visit: visit,
                                  patient: patient,
                                  snapshot:
                                      chart["medication_snapshot"] as String?),
                            _Panel(ExpansionTile(
                                tilePadding: EdgeInsets.zero,
                                initiallyExpanded: true,
                                title: const Text('Chart findings'),
                                subtitle: const Text(
                                    'Recorded allergies, diagnoses and reported medications across accessible visits'),
                                children: [
                                  if (findings.isEmpty)
                                    const ListTile(
                                        title: Text(
                                            'No findings documented in this scope.')),
                                  for (final f in findings)
                                    ListTile(
                                        contentPadding: EdgeInsets.zero,
                                        title: Text((f['fields']['substance'] ??
                                                f['fields']['condition'] ??
                                                f['fields']['medicine'])
                                            .toString()),
                                        subtitle: Text([
                                          _entryLabels[f['kind']],
                                          f['fields']['status'],
                                          f['fields']['reaction'],
                                          _when(f['created'])
                                        ].whereType<String>().join(' · ')),
                                        onTap: () => context.go(
                                            "/ehr/${f['encounter__appointment_id'] ?? f['encounter_id']}"))
                                ])),
                            if (entries.isNotEmpty)
                              _Panel(Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text('Visit documentation',
                                        style: Theme.of(context)
                                            .textTheme
                                            .titleLarge),
                                    for (final e in entries.reversed)
                                      ListTile(
                                          contentPadding: EdgeInsets.zero,
                                          title: Text(
                                              '${(e['kind'] == 'nursing_note' ? 'Nursing note' : _entryLabels[e['kind']])}${superseded.contains(e['id']) ? ' · superseded' : ''}'),
                                          subtitle: Column(
                                              crossAxisAlignment:
                                                  CrossAxisAlignment.start,
                                              children: [
                                                Text([
                                                  _when(e['created']),
                                                  if (e['withdrawal__reason'] !=
                                                      null)
                                                    'Entered in error · ${e['withdrawal__reason']}',
                                                  for (final field
                                                      in (e['fields'] as Map)
                                                          .entries)
                                                    "${field.key}: ${field.key == 'measurement' ? _measurements[field.value] : field.value}",
                                                  if (e['corrects_id'] != null)
                                                    'Correction to #${e['corrects_id']}: ${e['reason']}',
                                                  'Entry #${e['id']}'
                                                ].join('\n')),
                                                if (!patient &&
                                                    e['withdrawal__reason'] ==
                                                        null &&
                                                    !superseded
                                                        .contains(e['id']))
                                                  TextButton(
                                                      onPressed: () async {
                                                        final ok = await _edit(
                                                            context,
                                                            ref,
                                                            'Mark entry in error',
                                                            "${url}entries/${e['id']}/withdraw/",
                                                            const [
                                                              _Field('reason',
                                                                  'Reason')
                                                            ],
                                                            extra: {
                                                              'revision': visit![
                                                                  'revision']
                                                            });
                                                        if (ok &&
                                                            context.mounted)
                                                          ref.invalidate(
                                                              _resource(url));
                                                      },
                                                      child: const Text(
                                                          'Mark entered in error'))
                                              ]),
                                          trailing: !patient &&
                                                  e['withdrawal__reason'] ==
                                                      null &&
                                                  e['kind'] != 'nursing_note' &&
                                                  !superseded.contains(e['id'])
                                              ? IconButton(
                                                  tooltip: 'Correct entry',
                                                  icon: const Icon(
                                                      Icons.edit_outlined),
                                                  onPressed: () => record(
                                                      context,
                                                      ref,
                                                      visit!,
                                                      e['kind'] as String,
                                                      e))
                                              : null)
                                  ])),
                            _Panel(Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('Prescription history',
                                      style: Theme.of(context)
                                          .textTheme
                                          .titleLarge),
                                  if (prescriptions.isEmpty)
                                    const Text(
                                        'No prescriptions in your access scope.'),
                                  for (final rx in prescriptions)
                                    ListTile(
                                        contentPadding: EdgeInsets.zero,
                                        title: Text(
                                            rx['medicine__name'].toString()),
                                        subtitle: Text(
                                            "${rx['directions']}\n${rx['status']} · dispensed ${rx['dispensed_quantity']} of ${rx['quantity']}"))
                                ])),
                            _Panel(Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('Previous signed visits',
                                      style: Theme.of(context)
                                          .textTheme
                                          .titleLarge),
                                  if (previous.isEmpty)
                                    const Text(
                                        'No other signed visits in your access scope.'),
                                  for (final v in previous)
                                    ListTile(
                                        contentPadding: EdgeInsets.zero,
                                        title: Text(_when(v['started'])),
                                        subtitle: Text(
                                            "${v['doctor']} · ${v['campus']}"),
                                        trailing:
                                            const Icon(Icons.chevron_right),
                                        onTap: () => context.go(
                                            "/ehr/${v['appointment_id'] ?? v['id']}"))
                                ])),
                          ]));
                }));
}

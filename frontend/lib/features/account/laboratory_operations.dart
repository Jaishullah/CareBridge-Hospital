part of '../account.dart';

Future<void> _labChange(BuildContext context, WidgetRef ref, String title,
    String route, List<_Field> fields,
    {Json original = const {}}) async {
  final changed = await _edit(context, ref, title, 'laboratory/$route/', fields,
      original: original,
      extra: {'request_key': newRequestKey()},
      confirm: title);
  if (changed) ref.invalidate(_resource);
}

class _LabDownload extends ConsumerStatefulWidget {
  final String path, filename, label, mime;
  const _LabDownload(this.path, this.filename, this.label,
      {this.mime = 'application/pdf'});
  @override
  ConsumerState<_LabDownload> createState() => _LabDownloadState();
}

class _LabDownloadState extends ConsumerState<_LabDownload> {
  bool busy = false;
  Future<void> download() async {
    setState(() => busy = true);
    try {
      final bytes =
          await ref.read(apiProvider).download(widget.path, widget.mime);
      await saveLabFile(bytes, widget.filename, widget.mime);
    } catch (error) {
      if (mounted)
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(_error(error))));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => TextButton.icon(
      onPressed: busy ? null : download,
      icon: const Icon(Icons.download),
      label: Text(busy ? 'Preparing file…' : widget.label));
}

List<_Field> _labActionFields(String action, Json item) {
  const accession = _Field('accession', 'Scan or enter specimen accession');
  switch (action) {
    case 'collect':
      return const [
        _Field('patient', 'Verify patient ID', numeric: true, min: 1),
        _Field('notes', 'Collection notes', optional: true)
      ];
    case 'receive':
      return [accession];
    case 'transfer':
      return [
        accession,
        const _Field('destination', 'Destination campus ID',
            numeric: true, min: 1)
      ];
    case 'reject':
      return [
        accession,
        const _Field('reason', 'Rejection reason', choices: {
          'identification': 'Identification',
          'damaged': 'Damaged',
          'volume': 'Volume',
          'container': 'Container',
          'requirements': 'Requirements',
          'other': 'Other'
        }),
        const _Field('notes', 'Additional detail', optional: true)
      ];
    case 'assign':
      return const [
        _Field('staff', 'Technician user ID', numeric: true, min: 1)
      ];
    case 'correction':
    case 'amend':
      return const [_Field('reason', 'Reason', multiline: true)];
    case 'enter':
      return [
        _Field('value', 'Result',
            choices: item['result_type'] == 'categorical'
                ? {for (final x in item['choices']) x.toString(): x.toString()}
                : null),
        const _Field('flag', 'Manual flag', optional: true, choices: {
          'unflagged': 'Unflagged',
          'normal': 'Normal',
          'outside': 'Outside documented interval',
          'critical': 'Critical',
          'indeterminate': 'Indeterminate'
        }),
        const _Field('basis', 'Basis for flag', optional: true),
        const _Field('comment', 'Comment', optional: true, multiline: true)
      ];
    default:
      return const [];
  }
}

class _LabItem extends ConsumerWidget {
  final Json item;
  final String role;
  const _LabItem(this.item, this.role);
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final draft = item['result'];
    return ExpansionTile(
        title: Text('${item["code"]} · ${item["name"]}'),
        subtitle:
            Text('${item["patient_name"]} · ${_labTitle(item["status"])}'),
        children: [
          if (draft is Map) _LabDetails(Json.from(draft)),
          if (item['method'] != '' || item['reference_interval'] != '')
            _LabDetails({
              for (final key in ['method', 'reference_interval', 'unit'])
                if (item[key]?.toString().isNotEmpty == true) key: item[key]
            }),
          for (final tube in _labList(item['specimens']))
            ListTile(
                title: SelectableText(tube['accession'].toString()),
                subtitle: Text(_labTitle(tube['status'])),
                trailing: ['lab_collector', 'lab_tech', 'lab_supervisor']
                        .contains(role)
                    ? _LabDownload(
                        'laboratory/specimens/${tube["accession"]}/label/',
                        'specimen-${tube["accession"]}.pdf',
                        'Label')
                    : null),
          for (final report in _labList(item['reports']))
            _LabDownload(
                'laboratory/reports/${report["reference"]}/download/',
                'report-${report["reference"]}.pdf',
                'Download report v${report["version"]}'),
          for (final event in _labList(item['critical_events']))
            TextButton(
                onPressed: () => showDialog<void>(
                    context: context,
                    builder: (dialogContext) => AlertDialog(
                            title: const Text('Critical communication history'),
                            scrollable: true,
                            content: SizedBox(
                                width: 440,
                                child:
                                    _CommunicationHistory(event['id'] as int)),
                            actions: [
                              TextButton(
                                  onPressed: () => Navigator.pop(dialogContext),
                                  child: const Text('Close'))
                            ])),
                child: const Text('Communication history')),
          for (final event in _labList(item['critical_events']))
            ListTile(
                title: Text(event['acknowledged'] == true
                    ? 'Critical result acknowledged'
                    : 'Critical result awaiting acknowledgement'),
                subtitle: event['acknowledged'] == true
                    ? null
                    : Wrap(children: [
                        if (role == 'doctor')
                          TextButton(
                              onPressed: () => _labChange(
                                  context,
                                  ref,
                                  'Acknowledge',
                                  'critical-events/${event["id"]}/acknowledge',
                                  const []),
                              child: const Text('Acknowledge')),
                        if (role == 'lab_reviewer' || role == 'lab_supervisor')
                          for (final action in ['attempt', 'escalate'])
                            TextButton(
                                onPressed: () => _labChange(
                                        context,
                                        ref,
                                        _labTitle(action),
                                        'critical-events/${event["id"]}/$action',
                                        const [
                                          _Field(
                                              'note', 'Communication details',
                                              multiline: true)
                                        ]),
                                child: Text(action == 'attempt'
                                    ? 'Record attempt'
                                    : 'Escalate to supervisor')),
                      ])),
          Wrap(children: [
            for (final action
                in (item['actions'] as List? ?? []).cast<String>())
              TextButton(
                  onPressed: () => _labChange(
                      context,
                      ref,
                      _labTitle(action),
                      'items/${item["id"]}/$action',
                      _labActionFields(action, item),
                      original: action == 'enter' && draft is Map
                          ? Json.from(draft)
                          : const {}),
                  child: Text(_labTitle(action)))
          ]),
        ]);
  }
}

Future<void> _labConfigure(
    BuildContext context, WidgetRef ref, String section, Json user,
    [Json? row]) async {
  final qc = section == 'Quality control', test = section == 'Test catalog';
  final route = _labSections[section];
  final changed = await _edit(
      context,
      ref,
      section,
      'laboratory/$route/${row == null ? '' : '${row["id"]}/'}',
      [
        if (qc) ...[
          const _Field('test', 'Test',
              lookup: _Lookup('laboratory/tests/', _labTestLabel,
                  searchable: true)),
          const _Field('status', 'QC status',
              choices: {'hold': 'Hold', 'fail': 'Fail', 'pass': 'Pass'}),
          const _Field('note', 'Review note'),
          const _Field('corrective_action', 'Corrective action',
              optional: true),
          const _Field('equipment', 'Equipment',
              optional: true,
              lookup: _Lookup('laboratory/equipment/', _departmentLabel,
                  searchable: true))
        ] else ...[
          const _Field('code', 'Code'),
          const _Field('name', 'Name'),
          if (row == null)
            const _Field('campus', 'Campus',
                lookup:
                    _Lookup('locations/', _labCampusLabel, searchable: true)),
          if (test) ...[
            _Field('category', 'Category',
                optional: row != null,
                lookup: const _Lookup(
                    'laboratory/categories/', _departmentLabel,
                    searchable: true)),
            const _Field('specimen_type', 'Specimen type'),
            const _Field('collection_requirements', 'Collection requirements',
                optional: true),
            const _Field('method', 'Method', optional: true),
            const _Field('unit', 'Unit', optional: true)
          ] else ...[
            const _Field('maintenance_note', 'Maintenance note',
                optional: true),
            const _Field('calibration_status', 'Calibration status', choices: {
              'unknown': 'Unknown',
              'current': 'Current',
              'overdue': 'Overdue'
            })
          ]
        ]
      ],
      original: row ?? const {},
      patch: row != null);
  if (changed) ref.invalidate(_resource);
}

class _CommunicationHistory extends StatefulWidget {
  final int eventId;
  const _CommunicationHistory(this.eventId);
  @override
  State<_CommunicationHistory> createState() => _CommunicationHistoryState();
}

class _CommunicationHistoryState extends State<_CommunicationHistory> {
  int page = 1;
  @override
  Widget build(BuildContext context) => _Data(
      'laboratory/critical-events/${widget.eventId}/history/?page=$page',
      (data) => Column(mainAxisSize: MainAxisSize.min, children: [
            for (final row in _rows(data))
              ListTile(
                  title: Text(_labTitle(row['kind'])),
                  subtitle: Text([
                    row['created'],
                    'User ${row["actor_id"]}',
                    row['data']?['note']
                  ].whereType<Object>().join(' · '))),
            _Pager(data, page, (value) => setState(() => page = value))
          ]));
}

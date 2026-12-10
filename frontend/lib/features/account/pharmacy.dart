part of '../account.dart';

Future<void> _medicineForm(BuildContext context, WidgetRef ref,
    {int? appointment}) async {
  try {
    final receipt = appointment == null;
    final saved = await _edit(
        context,
        ref,
        receipt ? 'Receive stock' : 'Write prescription',
        receipt ? 'pharmacy/stock/receive/' : 'pharmacy/orders/', [
      const _Field('code', 'Formulary item', lookup: _formulary),
      const _Field('quantity', 'Quantity in formulary units', numeric: true, min: 1, max: 100000),
      if (receipt) ...[
        const _Field('store', 'Receiving store (defaults to central)',
            optional: true, lookup: _storesLookup),
        const _Field('lot', 'Batch number'),
        const _Field('expiry', 'Expiry date (YYYY-MM-DD)')
      ] else
        const _Field('directions', 'Prescriber directions', multiline: true),
    ],
        extra: {
          "request_key": newRequestKey(),
          if (!receipt) 'appointment': appointment
        });
    if (saved && context.mounted) {
      ref.invalidate(_resource);
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          content: Text(
              receipt ? 'Stock received' : 'Prescription sent to pharmacy')));
    }
  } catch (e) {
    if (context.mounted)
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(_error(e))));
  }
}

class _Pharmacy extends ConsumerStatefulWidget {
  final String role;
  final int? campus;
  const _Pharmacy({required this.role, this.campus});
  @override
  ConsumerState<_Pharmacy> createState() => _PharmacyState();
}

class _PharmacyState extends ConsumerState<_Pharmacy> {
  String view = 'orders', filter = '';
  int page = 1;
  bool get pharmacist => widget.role == 'pharmacist';
  bool get manager => widget.role == 'pharmacy_manager';
  bool get staff =>
      _pharmacyRoles.contains(widget.role) ||
      ['admin', 'system_admin'].contains(widget.role);
  @override
  void initState() {
    super.initState();
    if (staff) view = 'overview';
  }

  Future<void> action(Json row, String label) async {
    final id = row['id'];
    var path = 'orders/$id/process/';
    final fields = <_Field>[];
    final extra = <String, dynamic>{};
    final initial = <String, dynamic>{};
    var description = '';
    if (['Hold', 'Release'].contains(label)) {
      path = 'stock/$id/hold/';
      fields.add(_reason);
      extra['held'] = label == 'Hold';
    } else if (label == 'Recall') {
      path = 'stock/$id/recall/';
      fields.add(_reason);
      description =
          'Restrict this medicine batch across every store at the campus.';
    } else if (label == 'Reconcile') {
      path = 'stock/$id/reconcile/';
      fields.addAll([
        const _Field('counted', 'Physical count', numeric: true, min: 0),
        _reason
      ]);
      extra.addAll(
          {'expected_balance': row['balance'], 'request_key': newRequestKey()});
      description = "Recorded balance: ${row['balance']} units.";
    } else if (label == 'Reverse') {
      path = 'ledger/$id/reverse/';
      fields.add(_reason);
      extra['request_key'] = newRequestKey();
      description =
          'Restore the issued quantity, place the batch on hold and reopen the prescription balance.';
    } else {
      extra.addAll({'decision': label, 'request_key': newRequestKey()});
      description =
          "${row['medicine']} · Patient ${row['patient']} · ${row['directions']}";
      if (label == 'Decline') fields.add(_reason);
      if (label == 'Dispense') {
        fields.addAll([
          _Field('quantity', 'Quantity to dispense',
              numeric: true, min: 1, max: row['remaining_quantity'] as int?),
          const _Field('store', 'Dispensing store (defaults to central)',
              optional: true, lookup: _storesLookup),
          _Field('lot', 'Specific batch (optional)',
              optional: true,
              lookup: _Lookup('pharmacy/stock/', _batchLabel,
                  query: {'code': row['code'], 'filter': 'usable'}, searchable: true)),
          const _Field('barcode', 'Scan medicine barcode (optional)',
              optional: true)
        ]);
        initial['quantity'] = row['remaining_quantity'];
      }
    }
    if (await _edit(context, ref, '$label · #$id', 'pharmacy/$path', fields,
            extra: extra,
            original: initial,
            confirm: label,
            description: description) &&
        mounted) ref.invalidate(_resource);
  }

  Future<void> history(Json row) async {
    var historyPage = 1;
    await showDialog<void>(
        context: context,
        builder: (ctx) => StatefulBuilder(
            builder: (ctx, change) => AlertDialog(
                    scrollable: true,
                    title: Text("Prescription #${row['id']} history"),
                    content: SizedBox(
                        width: 420,
                        child: _Data(
                            _url("pharmacy/orders/${row['id']}/history/",
                                {'page': historyPage}),
                            (d) => Column(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      if (_rows(d).isEmpty)
                                        const Text('No history recorded.'),
                                      for (final r in _rows(d))
                                        ListTile(
                                            title: Text(r['kind']),
                                            subtitle: Text(
                                                "${_when(r['created'])} · ${r['staff']} · ${r['quantity']} units\n${r['note']}")),
                                      _Pager(d, historyPage,
                                          (p) => change(() => historyPage = p))
                                    ]))),
                    actions: [
                      TextButton(
                          onPressed: () => Navigator.pop(ctx),
                          child: const Text('Close'))
                    ])));
  }

  @override
  Widget build(BuildContext context) {
    final filters = view == 'orders'
        ? ['Pending', 'Verified', 'Partial', 'Dispensed', 'Declined']
        : view == 'stock'
            ? ['expiring', 'expired', 'held', 'recalled']
            : <String>[];
    final names = {
      if (staff) 'overview': 'Overview',
      if (widget.role != 'pharmacy_tech') 'orders': 'Prescriptions',
      if (staff) ...{
        'stock': 'Inventory',
        'ledger': 'Stock history',
        'operations': 'Pharmacy operations',
        'reports': 'Reports'
      }
    };
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Text(staff ? 'Hospital pharmacy' : 'My prescriptions',
          style: Theme.of(context).textTheme.headlineSmall),
      const SizedBox(height: 12),
      if (staff)
        Wrap(spacing: 8, runSpacing: 6, children: [
          for (final entry in names.entries)
            ChoiceChip(
                label: Text(entry.value),
                selected: view == entry.key,
                onSelected: (_) => setState(() {
                      view = entry.key;
                      filter = '';
                      page = 1;
                    })),
          if (_pharmacyRoles.contains(widget.role) && view == 'stock')
            FilledButton.icon(
                onPressed: () => _medicineForm(context, ref),
                icon: const Icon(Icons.add_box_outlined),
                label: const Text('Receive stock'))
        ]),
      if (filters.isNotEmpty)
        DropdownButton<String>(
            value: filter,
            isExpanded: true,
            items: [
              const DropdownMenuItem(value: '', child: Text('All statuses')),
              for (final f in filters)
                DropdownMenuItem(
                    value: f,
                    child: Text(f == 'expiring' ? 'Expires within 90 days' : f))
            ],
            onChanged: (v) => setState(() {
                  filter = v ?? '';
                  page = 1;
                })),
      if (view == 'overview' || view == 'reports')
        _PharmacyReporting(
            reports: view == 'reports', global: widget.role == 'system_admin')
      else if (view == 'operations')
        _PharmacyOperations(widget.role, widget.campus)
      else
        _Data(
            _url('pharmacy/$view/', {
              'page': page,
              if (filter.isNotEmpty)
                (view == 'orders' ? 'status' : 'filter'): filter
            }),
            (data) => Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (_rows(data).isEmpty)
                        _Panel(Text(
                            'No ${names[view]!.toLowerCase()} match this view.')),
                      for (final r in _rows(data))
                        _Panel(Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(r['medicine'].toString(),
                                  style:
                                      Theme.of(context).textTheme.titleMedium),
                              if (view == 'orders') ...[
                                Text(
                                    "#${r['id']} · ${r['status']} · ${r['campus']}"),
                                Text(
                                    "Patient: ${r['patient']} · Prescriber: ${r['clinician']}"),
                                Text(
                                    "Quantity: ${r['quantity']} · ${r['directions']}"),
                                if (r['review_note'] != '')
                                  Text("Review: ${r['review_note']}"),
                                Text(
                                    "Dispensed: ${r['dispensed_quantity']} · Remaining: ${r['remaining_quantity']}"),
                                TextButton(
                                    onPressed: () => history(r),
                                    child: const Text('Prescription history')),
                                if (pharmacist)
                                  Wrap(spacing: 8, children: [
                                    for (final label
                                        in (r['status'] == 'Pending'
                                            ? ['Verify', 'Decline']
                                            : ['Verified', 'Partial']
                                                    .contains(r['status'])
                                                ? ['Dispense']
                                                : <String>[]))
                                      OutlinedButton(
                                          onPressed: () => action(r, label),
                                          child: Text(label))
                                  ])
                              ] else if (view == 'stock') ...[
                                Text(
                                    "${r['campus']} · Batch ${r['lot']} · Expires ${r['expiry']}"),
                                Text(
                                    "${r['balance']} on hand${r['held'] == true ? ' · On hold' : ''}"),
                                Text(
                                    "${r['store_name']}${r['recalled'] == true ? ' · Recalled' : ''}"),
                                if (manager)
                                  Wrap(children: [
                                    for (final label in [
                                      if (r['recalled'] != true) 'Recall',
                                      'Reconcile'
                                    ])
                                      TextButton(
                                          onPressed: () => action(r, label),
                                          child: Text(label))
                                  ]),
                                if ((manager || pharmacist) &&
                                    r['recalled'] != true)
                                  TextButton(
                                      onPressed: () => action(
                                          r,
                                          r['held'] == true
                                              ? 'Release'
                                              : 'Hold'),
                                      child: Text(r['held'] == true
                                          ? 'Release batch'
                                          : 'Hold batch'))
                              ] else ...[
                                Text(
                                    "${r['kind']} · ${r['delta']} units · Batch ${r['batch']}"),
                                Text(
                                    "${r['campus']} · ${r['staff']} · ${_when(r['created'])}"),
                                if (r['prescription'] != null)
                                  Text("Prescription #${r['prescription']}"),
                                if (r['note'] != '') Text(r['note'].toString()),
                                if (manager &&
                                    r['kind'] == 'Dispensed' &&
                                    r['reversed'] != true)
                                  TextButton(
                                      onPressed: () => action(r, 'Reverse'),
                                      child: const Text('Reverse issue'))
                              ]
                            ])),
                      _Pager(data, page, (p) => setState(() => page = p))
                    ]))
    ]);
  }
}

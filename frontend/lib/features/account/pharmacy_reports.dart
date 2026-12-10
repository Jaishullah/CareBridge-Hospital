part of '../account.dart';

const _reportNames = {
  'inventory': 'Inventory balances',
  'low-stock': 'Low stock',
  'expiry': 'Expiry and restrictions',
  'movements': 'Stock movements',
  'dispensing': 'Dispensing',
  'procurement': 'Procurement',
  'activity': 'Daily activity'
};

class _PharmacyReporting extends StatefulWidget {
  final bool reports, global;
  const _PharmacyReporting({required this.reports, required this.global});
  @override
  State<_PharmacyReporting> createState() => _PharmacyReportingState();
}

class _PharmacyReportingState extends State<_PharmacyReporting> {
  String report = 'inventory';
  int page = 1;
  Json? campus;
  @override
  Widget build(BuildContext context) {
    final q = {'campus': campus?['id']};
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (widget.global)
        Wrap(children: [
          TextButton.icon(
              icon: const Icon(Icons.location_on_outlined),
              label: Text(campus?['name'] ?? 'All campuses'),
              onPressed: () async {
                final selected = await showDialog<Json>(
                    context: context,
                    builder: (_) => const _LookupDialog(
                        'Campus',
                        _Lookup('locations/', _departmentLabel,
                            searchable: true)));
                if (mounted && selected != null)
                  setState(() {
                    campus = selected;
                    page = 1;
                  });
              }),
          if (campus != null)
            TextButton(
                onPressed: () => setState(() {
                      campus = null;
                      page = 1;
                    }),
                child: const Text('Clear campus'))
        ]),
      if (widget.reports) ...[
        DropdownButtonFormField<String>(
            initialValue: report,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'Report'),
            items: [
              for (final e in _reportNames.entries)
                DropdownMenuItem(value: e.key, child: Text(e.value))
            ],
            onChanged: (v) => setState(() {
                  report = v!;
                  page = 1;
                })),
        _Data(
            _url('pharmacy/reports/$report/', {...q, 'page': page}),
            (data) => Column(children: [
                  if (_rows(data).isEmpty)
                    const _Panel(Text('No records in this report.')),
                  for (final r in _rows(data))
                    _Panel(ListTile(
                        title: Text(r['item'].toString()),
                        subtitle: Text(
                            "${r['campus']} · ${r['detail']}\n${r['status']} · ${r['quantity']} ${r['unit']}"))),
                  _Pager(data, page, (p) => setState(() => page = p))
                ]))
      ] else
        _Data(
            _url('pharmacy/dashboard/', q),
            (data) => Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text('Operations overview',
                          style: Theme.of(context).textTheme.titleLarge),
                      const SizedBox(height: 12),
                      LayoutBuilder(builder: (_, bounds) {
                        final columns = bounds.maxWidth >= 620
                            ? 3
                            : bounds.maxWidth >= 340
                                ? 2
                                : 1;
                        return Wrap(spacing: 8, children: [
                          for (final e in const {
                            'open_prescriptions': 'Open prescriptions',
                            'awaiting_verification': 'Awaiting verification',
                            'dispensing_queue': 'Ready to dispense',
                            'available_lines': 'Available stock lines',
                            'low_stock_lines': 'Low-stock lines',
                            'near_expiry_lots': 'Expiring in 90 days',
                            'expired_lots': 'Expired batches',
                            'held_lots': 'Held batches',
                            'recalled_lots': 'Recalled batches',
                            'pending_transfers': 'Pending transfers'
                          }.entries)
                            SizedBox(
                                width: (bounds.maxWidth - (columns - 1) * 8) /
                                    columns,
                                child: _Panel(Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(e.value),
                                      Text('${data[e.key] ?? "—"}',
                                          style: Theme.of(context)
                                              .textTheme
                                              .headlineSmall)
                                    ])))
                        ]);
                      }),
                      Text('Recent transactions',
                          style: Theme.of(context).textTheme.titleMedium),
                      if ((data['recent_movements'] as List? ?? []).isEmpty)
                        const Text('No stock activity yet.'),
                      for (final r in data['recent_movements'] as List? ?? [])
                        ListTile(
                            title: Text("${r['medicine']} · ${r['kind']}"),
                            subtitle: Text(
                                "${r['delta']} units · ${r['batch']} · ${r['campus']}"))
                    ]))
    ]);
  }
}

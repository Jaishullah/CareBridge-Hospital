part of '../account.dart';

const _pharmacyRoles = {'pharmacist', 'pharmacy_tech', 'pharmacy_manager'};
const _storesLookup =
    _Lookup('pharmacy/stores/', _storeLabel, searchable: true);
const _qty = _Field('quantity', 'Quantity in formulary units',
    numeric: true, min: 1, max: 100000);
const _batch = _Field('lot', 'Batch number');
const _expiry = _Field('expiry', 'Expiry date (YYYY-MM-DD)');
const _reason = _Field('note', 'Reason', multiline: true);
String _batchLabel(Json r) =>
    "${r['medicine']} · ${r['lot']} · ${r['store_name']} (${r['balance']} on hand)";

class _PharmacyOperations extends ConsumerStatefulWidget {
  final String role;
  final int? campus;
  const _PharmacyOperations(this.role, this.campus);
  @override
  ConsumerState<_PharmacyOperations> createState() =>
      _PharmacyOperationsState();
}

class _PharmacyOperationsState extends ConsumerState<_PharmacyOperations> {
  String kind = 'purchases', search = '';
  int page = 1;
  Json? supplier;
  bool get manager => widget.role == 'pharmacy_manager';
  bool get operational => _pharmacyRoles.contains(widget.role);
  Future<void> form(String title, String path, List<_Field> fields,
      {Json extra = const {}, String? description}) async {
    if (await _edit(context, ref, title, 'pharmacy/$path', fields,
            extra: extra, confirm: title, description: description) &&
        mounted) ref.invalidate(_resource);
  }

  @override
  Widget build(BuildContext context) {
    final id = ref.watch(sessionProvider).asData?.value?['id'];
    const titles = {
      'purchases': 'Purchases',
      'suppliers': 'Suppliers',
      'transfers': 'Transfers',
      'stores': 'Stores'
    };
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Wrap(spacing: 8, children: [
        for (final e in titles.entries)
          ChoiceChip(
              label: Text(e.value),
              selected: kind == e.key,
              onSelected: (_) => setState(() {
                    kind = e.key;
                    page = 1;
                    search = '';
                    supplier = null;
                  }))
      ]),
      TextField(
          key: ValueKey(kind),
          decoration: InputDecoration(
              labelText: 'Search ${titles[kind]!.toLowerCase()}',
              suffixIcon: const Icon(Icons.search)),
          textInputAction: TextInputAction.search,
          onSubmitted: (s) => setState(() {
                search = s.trim();
                page = 1;
              })),
      if (supplier != null)
        ActionChip(
            label: Text("Clear supplier: ${supplier!['name']}"),
            onPressed: () => setState(() {
                  supplier = null;
                  page = 1;
                })),
      Wrap(children: [
        if (kind == 'suppliers' && manager)
          TextButton(
              onPressed: () => form('Add supplier', 'suppliers/',
                  [const _Field('name', 'Supplier name')]),
              child: const Text('Add supplier')),
        if (kind == 'stores' && manager)
          TextButton(
              onPressed: () => form('Create store', 'stores/', [
                    const _Field('name', 'Store name'),
                    const _Field('kind', 'Store type', choices: {
                      'central': 'Central',
                      'outpatient': 'Outpatient',
                      'inpatient': 'Inpatient',
                      'department': 'Department'
                    }),
                    _Field('department', 'Department (department stores only)',
                        optional: true,
                        lookup: _Lookup('departments/', _departmentLabel,
                            searchable: true,
                            query: {'location': widget.campus}))
                  ]),
              child: const Text('Create store')),
        if (kind == 'purchases' && operational)
          TextButton(
              onPressed: () => form('Request purchase', 'purchases/', [
                    const _Field('supplier', 'Supplier',
                        lookup: _Lookup('pharmacy/suppliers/', _supplierLabel,
                            searchable: true)),
                    const _Field('code', 'Medicine', lookup: _formulary),
                    _qty
                  ], extra: {
                    'request_key': newRequestKey()
                  }),
              child: const Text('Request purchase')),
        if (kind == 'transfers' && manager)
          TextButton(
              onPressed: () => form('Request transfer', 'transfers/', [
                    const _Field('lot', 'Source batch',
                        lookup: _Lookup('pharmacy/stock/', _batchLabel,
                            query: {'filter': 'usable'}, searchable: true)),
                    const _Field('destination', 'Destination store',
                        lookup: _Lookup('pharmacy/stores/', _storeLabel,
                            query: {'destinations': 'true'}, searchable: true)),
                    _qty
                  ], extra: {
                    'request_key': newRequestKey()
                  }),
              child: const Text('Request transfer')),
      ]),
      _Data(
          _url('pharmacy/$kind/',
              {'page': page, 'search': search, 'supplier': supplier?['id']}),
          (d) => Column(children: [
                if (_rows(d).isEmpty)
                  const _Panel(Text('No matching records.')),
                for (final r in _rows(d))
                  _Panel(Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                            r['name']?.toString() ??
                                "#${r['id']} · ${r['medicine']}",
                            style: Theme.of(context).textTheme.titleMedium),
                        if (kind == 'purchases') ...[
                          Text(
                              "${r['supplier_name']} · ${r['quantity']} units · ${r['status']}"),
                          if (r['status'] == 'Requested' &&
                              manager &&
                              id != r['requester'])
                            TextButton(
                                onPressed: () => form('Approve purchase',
                                    'purchases/${r['id']}/approve/', [],
                                    description:
                                        'Approve the requested quantity for this supplier?'),
                                child: const Text('Approve purchase')),
                          if (r['status'] == 'Ordered' && operational)
                            TextButton(
                                onPressed: () => form(
                                    'Receive purchase',
                                    'purchases/${r['id']}/receive/',
                                    [_batch, _expiry],
                                    description:
                                        'Records the full order in central inventory.'),
                                child: const Text('Receive purchase'))
                        ] else if (kind == 'suppliers')
                          TextButton(
                              onPressed: () => setState(() {
                                    kind = 'purchases';
                                    supplier = r;
                                    page = 1;
                                    search = '';
                                  }),
                              child: const Text('Purchase history'))
                        else if (kind == 'stores')
                          Text("${r['kind']} · ${r['campus_name']}")
                        else ...[
                          Text(
                              "${r['quantity']} units · Batch ${r['batch']} → ${r['destination_name']} · ${r['status']}"),
                          if (manager && r['status'] == 'Pending')
                            Wrap(children: [
                              if (r['destination_campus'] == widget.campus)
                                TextButton(
                                    onPressed: () => form('Accept transfer',
                                        'transfers/${r['id']}/accept/', [],
                                        description:
                                            'Moves units from the source batch to this store.'),
                                    child: const Text('Accept transfer')),
                              if (r['source_campus'] == widget.campus)
                                TextButton(
                                    onPressed: () => form('Cancel transfer',
                                        'transfers/${r['id']}/cancel/', []),
                                    child: const Text('Cancel transfer'))
                            ])
                        ]
                      ])),
                _Pager(d, page, (p) => setState(() => page = p))
              ]))
    ]);
  }
}

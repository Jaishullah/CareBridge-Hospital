part of '../account.dart';

class _Stats extends StatelessWidget {
  const _Stats();
  @override
  Widget build(BuildContext context) => _Data(
    'admin/stats/',
    (data) => Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Operational overview',
          style: Theme.of(context).textTheme.titleLarge,
        ),
        const SizedBox(height: 12),
        LayoutBuilder(
          builder: (context, box) {
            final count = box.maxWidth >= 580 ? 3 : 2;
            final width = (box.maxWidth - 12 * (count - 1)) / count;
            return Wrap(
              spacing: 12,
              children: [
                for (final key in [
                  'doctors',
                  'departments',
                  'patients',
                  'appointments',
                  'requested',
                  'confirmed',
                ])
                  SizedBox(
                    width: width,
                    child: _Panel(
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(key[0].toUpperCase() + key.substring(1)),
                          Text(
                            '${data[key] ?? 0}',
                            style: Theme.of(context).textTheme.headlineMedium,
                          ),
                        ],
                      ),
                    ),
                  ),
              ],
            );
          },
        ),
      ],
    ),
  );
}

class _Audit extends StatefulWidget {
  const _Audit();
  @override
  State<_Audit> createState() => _AuditState();
}

class _AuditState extends State<_Audit> {
  int page = 1;
  @override
  Widget build(BuildContext context) => _Data(
    _url('admin/audit/', {'page': page}),
    (data) => Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (_rows(data).isEmpty)
          const _Panel(Text('No audit events in your scope.')),
        for (final item in _rows(data))
          _Panel(
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  item['action'].toString(),
                  style: Theme.of(context).textTheme.titleMedium,
                ),
                Text(
                  "${item['object_type']} #${item['object_id']} · ${_when(item['created'])}",
                ),
              ],
            ),
          ),
        _Pager(data, page, (p) => setState(() => page = p)),
      ],
    ),
  );
}

class _Management extends ConsumerStatefulWidget {
  final String role;
  const _Management({required this.role});
  @override
  ConsumerState<_Management> createState() => _ManagementState();
}

class _ManagementState extends ConsumerState<_Management> {
  String kind = 'departments', search = '';
  int page = 1;
  bool busy = false;
  String? error;
  final query = TextEditingController();
  final kinds = {
    'departments': 'Departments',
    'doctors': 'Physicians',
    'admin/users': 'User accounts',
    'locations': 'Campuses',
    'pages': 'Site pages',
    'articles': 'Articles',
    'settings': 'Configuration',
  };
  @override
  void dispose() {
    query.dispose();
    super.dispose();
  }

  Future<Map<String, String>> options(String path, String label) async {
    final result = <String, String>{};
    var page = 1;
    while (true) {
      final obj = Map<String, dynamic>.from(
        await ref.read(apiProvider).get(path, query: {'page': page}) as Map,
      );
      for (final row in _rows(obj)) {
        result[row['id'].toString()] = row[label].toString();
      }
      if (obj['next'] == null) break;
      page++;
    }
    return result;
  }

  Future<void> edit([Json? row]) async {
    if (busy) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      List<_Field> fields = [];
      if (kind == 'departments' || kind == 'doctors' || kind == 'admin/users') {
        final location = await options('locations/', 'name');
        if (!mounted) return;
        if (kind == 'departments') {
          fields = [
            const _Field('name', 'Department name'),
            const _Field('group', 'Service line'),
            _Field('location', 'Campus', choices: location, numeric: true),
            const _Field(
              'overview',
              'Overview',
              multiline: true,
              optional: true,
            ),
            const _Field(
              'services',
              'Services',
              multiline: true,
              optional: true,
            ),
          ];
        } else if (kind == 'doctors') {
          final deps = await options('departments/', 'name');
          if (!mounted) return;
          fields = [
            const _Field('name', 'Full name'),
            _Field('department', 'Department', choices: deps, numeric: true),
            _Field('location', 'Campus', choices: location, numeric: true),
            const _Field('language', 'Languages'),
            const _Field(
              'qualifications',
              'Synthetic qualifications',
              optional: true,
            ),
            const _Field(
              'biography',
              'Biography',
              optional: true,
              multiline: true,
            ),
          ];
        } else {
          fields = [
            const _Field(
              'role',
              'Role',
              choices: {
                'patient': 'Patient',
                'receptionist': 'Receptionist',
                'nurse':'Nurse', 'admissions':'Admissions officer','bed_manager':'Bed manager','ward_manager':'Ward manager','housekeeping':'Housekeeping',
                'pharmacist': 'Pharmacist',
                'pharmacy_tech': 'Pharmacy technician',
                'pharmacy_manager': 'Pharmacy manager',
                'doctor': 'Doctor',
                'auditor': 'Campus auditor',
                'admin': 'Hospital administrator',
              },
            ),
            _Field(
              'location',
              'Assigned campus',
              choices: location,
              numeric: true,
              optional: true,
            ),
          ];
        }
      } else if (kind == 'locations') {
        fields = [
          const _Field('name', 'Campus name'),
          const _Field('address', 'Address'),
          const _Field('hospital', 'Hospital ID', numeric: true),
        ];
      } else if (kind == 'settings') {
        fields = [
          const _Field('name', 'Hospital name'),
          const _Field('address', 'Address'),
          const _Field('email', 'Contact email'),
          const _Field('phone', 'Public phone', optional: true),
          const _Field('primary_color', 'Primary color (#RRGGBB)'),
          const _Field('secondary_color', 'Secondary color (#RRGGBB)'),
          const _Field('logo_url', 'Logo URL', optional: true),
          const _Field(
            'booking_cutoff_hours',
            'Patient change window in hours',
            numeric: true,
          ),
        ];
      } else {
        fields = [
          const _Field('slug', 'URL slug'),
          const _Field('title', 'Title'),
          const _Field('body', 'Page content', multiline: true),
        ];
      }
      final path = row == null || kind == 'settings'
          ? '$kind/'
          : '$kind/${row['id']}/';
      final saved = await _edit(
        context,
        ref,
        row == null ? 'Create record' : 'Edit record',
        path,
        fields,
        original: row ?? {},
        patch: row != null,
      );
      if (saved && mounted) ref.invalidate(_resource);
    } catch (e) {
      if (mounted) setState(() => error = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final system = widget.role == 'system_admin';
    final allowed = system
        ? kinds
        : kinds.entries
              .where(
                (e) =>
                    ['departments', 'doctors', 'admin/users'].contains(e.key),
              )
              .fold(<String, String>{}, (m, e) => m..[e.key] = e.value);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        DropdownButtonFormField<String>(
          initialValue: kind,
          decoration: const InputDecoration(labelText: 'Management area'),
          items: allowed.entries
              .map((e) => DropdownMenuItem(value: e.key, child: Text(e.value)))
              .toList(),
          onChanged: (v) => setState(() {
            kind = v!;
            page = 1;
            query.clear();
            search = '';
            error = null;
          }),
        ),
        const SizedBox(height: 12),
        if (kind != 'settings')
          Wrap(
            spacing: 10,
            runSpacing: 10,
            children: [
              SizedBox(
                width: 230,
                child: TextField(
                  controller: query,
                  decoration: InputDecoration(
                    labelText: 'Search records',
                    suffixIcon: IconButton(
                      icon: const Icon(Icons.search),
                      tooltip: 'Search',
                      onPressed: () => setState(() {
                        search = query.text.trim();
                        page = 1;
                      }),
                    ),
                  ),
                  onSubmitted: (v) => setState(() {
                    search = v.trim();
                    page = 1;
                  }),
                ),
              ),
              if (kind != 'admin/users')
                OutlinedButton.icon(
                  onPressed: busy ? null : () => edit(),
                  icon: const Icon(Icons.add),
                  label: const Text('Create record'),
                ),
            ],
          ),
        if (error != null) _Notice(error!),
        const SizedBox(height: 12),
        if (kind == 'settings')
          _Data(
            'settings/',
            (s) => _Panel(
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    s['name'].toString(),
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  Text(s['address'].toString()),
                  Text(s['email'].toString()),
                  TextButton(
                    onPressed: busy ? null : () => edit(s),
                    child: const Text('Edit configuration'),
                  ),
                ],
              ),
            ),
          )
        else
          _Data(
            _url('$kind/', {'search': search, 'page': page}),
            (data) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (_rows(data).isEmpty)
                  const _Panel(Text('No records match your search.')),
                for (final row in _rows(data))
                  _Panel(
                    Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                "${row['name'] ?? row['title'] ?? row['username']}",
                                style: Theme.of(context).textTheme.titleMedium,
                              ),
                              Text(
                                "${row['department_name'] ?? row['group'] ?? row['role'] ?? row['address'] ?? row['slug'] ?? ''}",
                              ),
                            ],
                          ),
                        ),
                        if (system || kind != 'admin/users')
                          TextButton(
                            onPressed: busy ? null : () => edit(row),
                            child: const Text('Edit'),
                          ),
                      ],
                    ),
                  ),
                _Pager(data, page, (p) => setState(() => page = p)),
              ],
            ),
          ),
      ],
    );
  }
}

class _Schedule extends ConsumerStatefulWidget {
  final Json user;
  const _Schedule({required this.user});
  @override
  ConsumerState<_Schedule> createState() => _ScheduleState();
}

class _ScheduleState extends ConsumerState<_Schedule> {
  DateTime day = DateTime.now();
  int? doctor, location;
  String name = '';
  int page = 1;
  bool busy = false;
  String? error;
  @override
  void initState() {
    super.initState();
    doctor = widget.user['doctor'] as int?;
    location = widget.user['location'] as int?;
  }

  Future<void> chooseDoctor() async {
    final selected = await showDialog<Json>(
      context: context,
      builder: (_) => _DoctorPicker(campus: widget.user['role'] == 'system_admin' ? null : widget.user['location'] as int?),
    );
    if (selected != null && mounted)
      setState(() {
        doctor = selected['id'] as int;
        location = selected['location'] as int;
        name = selected['name'];
        page = 1;
      });
  }

  Future<void> create() async {
    if (doctor == null) return;
    final start = await showTimePicker(
      context: context,
      initialTime: const TimeOfDay(hour: 9, minute: 0),
    );
    if (start == null || !mounted) return;
    final end = await showTimePicker(
      context: context,
      initialTime: TimeOfDay(
        hour: start.hour,
        minute: (start.minute + 15).clamp(0, 59),
      ),
    );
    if (end == null || !mounted) return;
    final a = DateTime(day.year, day.month, day.day, start.hour, start.minute);
    final b = DateTime(day.year, day.month, day.day, end.hour, end.minute);
    if (!b.isAfter(a) || !a.isAfter(DateTime.now())) {
      setState(() => error = 'Select a future start and a later end time.');
      return;
    }
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final detail = await ref.read(apiProvider).get('doctors/$doctor/');
      await ref.read(apiProvider).post('slots/', {
        'doctor': doctor,
        'location': detail['location'],
        'start': a.toUtc().toIso8601String(),
        'end': b.toUtc().toIso8601String(),
      });
      ref.invalidate(_resource);
    } catch (e) {
      if (mounted) setState(() => error = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text(
        'Appointment availability',
        style: Theme.of(context).textTheme.titleLarge,
      ),
      if (widget.user['role'] != 'doctor')
        Align(
          alignment: Alignment.centerLeft,
          child: TextButton(
            onPressed: chooseDoctor,
            child: Text(name.isEmpty ? 'Select physician' : name),
          ),
        ),
      Wrap(
        spacing: 8,
        children: [
          OutlinedButton(
            onPressed: () async {
              final d = await showDatePicker(
                context: context,
                initialDate: day,
                firstDate: DateTime.now().subtract(const Duration(days: 366)),
                lastDate: DateTime.now().add(const Duration(days: 720)),
              );
              if (d != null && mounted)
                setState(() {
                  day = d;
                  page = 1;
                });
            },
            child: Text(_date(day)),
          ),
          if (doctor != null)
            FilledButton.tonal(
              onPressed: busy ? null : create,
              child: const Text('Add available slot'),
            ),
        ],
      ),
      if (error != null) _Notice(error!),
      const SizedBox(height: 12),
      if (doctor != null)
        _Data(
          _url('slots/', {'doctor': doctor, ...localDayBounds(day), 'page': page}),
          (data) => Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_rows(data).isEmpty)
                const _Panel(Text('No open slots for this day.')),
              for (final row in _rows(data))
                _Panel(Text('${_when(row['start'])} – ${_when(row['end'])}')),
              _Pager(data, page, (p) => setState(() => page = p)),
            ],
          ),
        )
      else if (widget.user['role'] == 'doctor')
        const _Notice('A physician profile must be linked to this account.'),
    ],
  );
}

class _DoctorPicker extends ConsumerStatefulWidget {
  final int? campus;
  const _DoctorPicker({this.campus});
  @override
  ConsumerState<_DoctorPicker> createState() => _DoctorPickerState();
}

class _DoctorPickerState extends ConsumerState<_DoctorPicker> {
  String search = '';
  int page = 1;
  @override
  Widget build(BuildContext context) => AlertDialog(
    scrollable: true,
    title: const Text('Choose a physician'),
    content: SizedBox(
      width: 440,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          TextField(
            decoration: const InputDecoration(
              labelText: 'Search doctors and press Enter',
            ),
            onSubmitted: (v) => setState(() {
              search = v.trim();
              page = 1;
            }),
          ),
          _Data(
            _url('doctors/', {'page': page, 'search': search, 'location':widget.campus}),
            (response) => Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (_rows(response).isEmpty)
                  const Text('No matching physicians.'),
                for (final r in _rows(response))
                  ListTile(
                    title: Text(r['name']),
                    subtitle: Text(r['department_name']),
                    onTap: () => Navigator.pop(context, r),
                  ),
                _Pager(response, page, (p) => setState(() => page = p)),
              ],
            ),
          ),
        ],
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Close'),
      ),
    ],
  );
}

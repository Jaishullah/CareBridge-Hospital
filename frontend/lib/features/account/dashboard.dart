part of '../account.dart';

class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(sessionProvider)
      .when(
        loading: () => const LinearProgressIndicator(),
        error: (e, _) =>
            _Notice(_error(e), retry: () => ref.invalidate(sessionProvider)),
        data: (user) => user == null
            ? const AuthScreen(next: '/dashboard')
            : _Workspace(key: ValueKey(user['id']), user: user),
      );
}

class _Workspace extends ConsumerStatefulWidget {
  final Json user;
  const _Workspace({super.key, required this.user});
  @override
  ConsumerState<_Workspace> createState() => _WorkspaceState();
}

class _WorkspaceState extends ConsumerState<_Workspace> {
  static const sectionIcons = <String, IconData>{
    'Overview': Icons.dashboard_outlined,
    'Laboratory': Icons.science_outlined,
    'Laboratory results': Icons.science_outlined,
    'Radiology': Icons.broken_image_outlined,
    'Emergency department': Icons.emergency_outlined,
    'Inpatient': Icons.local_hospital_outlined,
    'Assigned patients': Icons.assignment_ind_outlined,
    'Nursing management': Icons.monitor_heart_outlined,
    'Unscheduled visits': Icons.person_add_alt_outlined,
    'Referral inbox': Icons.inbox_outlined,
    'Appointments': Icons.calendar_today_outlined,
    'Pharmacy': Icons.medication_outlined,
    'Audit events': Icons.history_outlined,
    'Notifications': Icons.notifications_outlined,
    'Directory management': Icons.groups_outlined,
    'Schedule': Icons.event_available_outlined,
  };

  String section = 'Appointments', status = '', appointmentSearch = '', period = '';
  int page = 1;
  String? error;
  bool busy = false;
  String get role => widget.user['role']?.toString() ?? 'patient';
  bool get admin => role == 'admin' || role == 'system_admin';
  bool get patient => role == 'patient';
  @override
  void initState() {
    super.initState();
    if (_labRoles.contains(role)) section='Laboratory';
    if (['rad_tech','rad_scheduler','radiologist'].contains(role)) section='Radiology';
    if (admin) section = 'Overview';
    if (_ipdStaff.contains(role)) section='Inpatient';
    if (role == 'nurse') section = 'Assigned patients';
    if (role == 'auditor') section = 'Audit events';
    if (_pharmacyRoles.contains(role)) section = 'Pharmacy';
  }

  void refresh() {
    ref.invalidate(_resource);
    ref.invalidate(_appointmentLookup);
  }

  Future<void> logout() async {
    setState(() {
      busy = true;
      error = null;
    });
    try {
      await ref.read(apiProvider).post('auth/logout/');
      ref.invalidate(sessionProvider);
      ref.invalidate(_resource);
      ref.invalidate(_appointmentLookup);
      if (mounted) context.go('/');
    } catch (e) {
      if (mounted) setState(() => error = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> change(Json appointment, String next) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Mark appointment ${next.toLowerCase()}?'),
        content: Text(
          '${appointment['doctor_name']} · ${_when(appointment['start'])}',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Go back'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Confirm'),
          ),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      await ref.read(apiProvider).post(
        'appointments/${appointment['id']}/change/',
        {'status': next},
      );
      refresh();
    } catch (e) {
      if (mounted) setState(() => error = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> reschedule(Json appointment) async {
    final now = DateTime.now();
    final date = await showDatePicker(
      context: context,
      initialDate: now,
      firstDate: DateTime(now.year, now.month, now.day),
      lastDate: now.add(const Duration(days: 365)),
    );
    if (date == null || !mounted) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final saved = await _edit(
        context, ref, 'Reschedule appointment',
        'appointments/${appointment['id']}/change/',
        [
          _Field('slot', 'New appointment time', lookup: _Lookup(
            'slots/', (slot) => _when(slot['start']),
            query: {'doctor': appointment['doctor'], ...localDayBounds(date)},
          )),
        ],
        description: "${appointment['doctor_name']} · ${_date(date)} (your local time)",
      );
      if (saved) refresh();
    } catch (e) {
      if (mounted) setState(() => error = _error(e));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Widget appointments() {
    final url = _url('appointments/', {'status': status, 'page': page, 'period':period});
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Text('Appointment times use your device time zone.',
              style: Theme.of(context).textTheme.bodySmall),
        ),
        DropdownButtonFormField<String>(
          initialValue: period,
          decoration: const InputDecoration(labelText:'Appointment period'),
          items: const [
            DropdownMenuItem(value:'', child:Text('All dates')),
            DropdownMenuItem(value:'upcoming', child:Text('Upcoming visits')),
            DropdownMenuItem(value:'past', child:Text('Past visits')),
          ],
          onChanged:(value)=>setState(() { period=value ?? ''; page=1; }),
        ),
        const SizedBox(height:12),
        if (admin || role == 'receptionist') ...[
          TextField(
            decoration: const InputDecoration(labelText: 'Find a patient or appointment', helperText: 'Search by name, phone or booking reference. Press Enter.'),
            textInputAction: TextInputAction.search,
            onSubmitted: (value) => setState(() { appointmentSearch = value.trim(); page = 1; }),
          ),
          const SizedBox(height: 14),
        ],
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final s in [
              '',
              'Requested',
              'Confirmed',
              'Completed',
              'Cancelled',
              'No-show',
            ])
              ChoiceChip(
                label: Text(s.isEmpty ? 'All' : s),
                selected: status == s,
                onSelected: (_) => setState(() {
                  status = s;
                  page = 1;
                }),
              ),
          ],
        ),
        const SizedBox(height: 14),
        if (appointmentSearch.isNotEmpty && appointmentSearch.length < 3)
          const _Notice('Enter at least three characters.')
        else
        _BookingList(
          url: url, term: appointmentSearch,
          builder: (response) => Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_rows(response).isEmpty)
                _Panel(
                  Text(
                    patient
                        ? 'No matching appointments. Browse the doctor directory to book a visit.'
                        : 'No matching appointments in your assigned scope.',
                  ),
                ),
              for (final a in _rows(response)) _appointment(a),
              _Pager(response, page, (p) => setState(() => page = p)),
            ],
          ),
        ),
      ],
    );
  }

  Widget _appointment(Json a) {
    final active = ['Requested', 'Confirmed'].contains(a['status']);
    return _Panel(
      Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 14,
            runSpacing: 4,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Text(
                _when(a['start']),
                style: Theme.of(context).textTheme.titleMedium,
              ),
              Chip(
                label: Text(a['status'].toString()),
                visualDensity: VisualDensity.compact,
              ),
            ],
          ),
          Text('${a['doctor_name']} · ${a['location_name']}'),
          if (!patient) Text('Patient: ${a['patient_name'] ?? ''}'),
          if (!patient &&
              role != 'doctor' &&
              (a['phone'] ?? '').toString().isNotEmpty)
            SelectableText('Contact: ${a['phone']}'),
          if (role == 'doctor' && ['Confirmed','Completed'].contains(a['status']))
            OutlinedButton.icon(icon: const Icon(Icons.medication_outlined),label:const Text('Write prescription'),
              onPressed: () => _medicineForm(context, ref, appointment: a['id'] as int)),
          if ((patient || role == 'doctor') && ['Confirmed','Completed'].contains(a['status']))
            OutlinedButton.icon(icon: const Icon(Icons.folder_shared_outlined),
              label: const Text('Open patient chart'), onPressed: () => context.go('/ehr/${a['id']}')),
          if(role=='doctor' && ['Confirmed','Completed'].contains(a['status'])) OutlinedButton.icon(icon:const Icon(Icons.science_outlined),label:const Text('Order laboratory tests'),onPressed:()=>_newLabOrder(context,ref,a)),
          if (patient) SelectableText('Reference: ${a['reference']}'),
          if (active)
            Wrap(
              spacing: 8,
              runSpacing: 4,
              children: [
                if (!patient && role != 'doctor' && a['status'] == 'Requested')
                  TextButton(
                    onPressed: busy ? null : () => change(a, 'Confirmed'),
                    child: const Text('Confirm visit'),
                  ),
                if (!patient &&
                    a['status'] == 'Confirmed' &&
                    (DateTime.tryParse(
                          a['start'].toString(),
                        )?.isBefore(DateTime.now()) ??
                        false)) ...[
                  TextButton(
                    onPressed: busy ? null : () => change(a, 'Completed'),
                    child: const Text('Complete'),
                  ),
                  TextButton(
                    onPressed: busy ? null : () => change(a, 'No-show'),
                    child: const Text('No-show'),
                  ),
                ],
                if (role != 'doctor')
                  TextButton(
                    onPressed: busy ? null : () => reschedule(a),
                    child: const Text('Reschedule'),
                  ),
                if (role != 'doctor')
                  TextButton(
                    onPressed: busy ? null : () => change(a, 'Cancelled'),
                    child: const Text('Cancel visit'),
                  ),
              ],
            ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final sections = [
      if(_labRoles.contains(role)||role=='doctor'||admin) 'Laboratory',
      if(patient) 'Laboratory results',
      if(['rad_tech','rad_scheduler','radiologist','doctor','patient','admin','auditor'].contains(role)) 'Radiology',
      if(['doctor','nurse','admissions','housekeeping','ward_manager','receptionist'].contains(role)) 'Emergency department',
      if (_ipdStaff.contains(role)||admin||['doctor','nurse','auditor'].contains(role)) 'Inpatient',
      if (role == 'nurse') 'Assigned patients',
      if (['nurse','ward_manager','admin','doctor','pharmacist','auditor'].contains(role)) 'Nursing management',
      if(patient || role=='doctor') 'Unscheduled visits',
      if(role=='doctor') 'Referral inbox',
      if (!_labRoles.contains(role) && !_ipdStaff.contains(role) && role != 'nurse' && role != 'auditor' && !_pharmacyRoles.contains(role)) 'Appointments',
      if (!_labRoles.contains(role) && !_ipdStaff.contains(role) && role != 'auditor' && role != 'receptionist' && role != 'nurse') 'Pharmacy',
      if (role == 'auditor') 'Audit events',
      'Notifications',
      if (admin) ...['Overview', 'Directory management', 'Audit events'],
      if (role == 'doctor' || role == 'receptionist' || admin) 'Schedule',
    ];
    final title =
        {
          'nurse':'Nursing workspace',
          'auditor': 'Campus audit workspace',
          'patient': 'Patient portal',
          'doctor': 'Physician workspace',
          'pharmacist': 'Pharmacy workspace',
          'pharmacy_tech': 'Pharmacy technician workspace',
          'pharmacy_manager': 'Pharmacy management',
          'receptionist': 'Reception desk',
          'admin': 'Hospital administration',
          'system_admin': 'System administration',
        }[role] ??
        'Hospital workspace';
    return _PageFrame(
      title,
      'Signed in as ${widget.user['username']}',
      Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 5,
            children: [
              if (patient)
                FilledButton.icon(
                  onPressed: () => context.go('/doctors'),
                  icon: const Icon(Icons.search),
                  label: const Text('Find a doctor'),
                ),
              TextButton(
                onPressed: () => context.go('/profile'),
                child: const Text('Account settings'),
              ),
              if (patient)
                TextButton(
                  onPressed: () => context.go('/contact'),
                  child: const Text('Contact support'),
                ),
              TextButton(
                onPressed: busy ? null : logout,
                child: const Text('Sign out'),
              ),
            ],
          ),
          const Divider(height: 28),
          if (error != null) _Notice(error!),
          LayoutBuilder(
            builder: (context, constraints) {
              final wide = constraints.maxWidth >= 860;
              final destinations = [
                for (final name in sections)
                  ChoiceChip(
                    label: wide
                        ? Row(children: [
                            Icon(sectionIcons[name], size: 18, color: AppColors.teal),
                            const SizedBox(width: 8),
                            Flexible(child: Text(name, overflow: TextOverflow.ellipsis)),
                          ])
                        : Text(name),
                    showCheckmark: !wide,
                    backgroundColor: Colors.white,
                    selectedColor: AppColors.pale,
                    side: BorderSide(color: section == name ? AppColors.teal : AppColors.line),
                    selected: section == name,
                    onSelected: (_) => setState(() {
                      section = name;
                      page = 1;
                      error = null;
                    }),
                  ),
              ];
              final nav = wide
                  ? Panel(
                      color: AppColors.fog,
                      padding: 12,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Padding(
                            padding: const EdgeInsets.fromLTRB(4, 2, 4, 8),
                            child: Text('Workspaces', style: Theme.of(context).textTheme.titleSmall),
                          ),
                          ...destinations,
                        ],
                      ),
                    )
                  : Wrap(spacing: 6, runSpacing: 3, children: destinations);
              final body = ['Laboratory','Laboratory results'].contains(section) ? _Laboratory(user:widget.user) : section == 'Emergency department' ? _Emergency(accountName: widget.user['username']?.toString() ?? '') : section == 'Radiology' ? const _Radiology() : section == 'Nursing management' ? const _NursingManagement() : section == 'Inpatient' ? _Inpatient(role) : section == 'Referral inbox' ? _ReferralInbox(page:page,next:(p)=>setState(()=>page=p)) : section == 'Unscheduled visits' ? _Intake(patient:patient) : section == 'Assigned patients' ? const _NursingWorklist() : section == 'Appointments'
                  ? appointments()
                  : section == 'Notifications'
                  ? _Data(
                      _url('notifications/', {'page': page}),
                      (data) => Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          if (_rows(data).isEmpty)
                            const _Panel(Text('No notifications yet.')),
                          for (final n in _rows(data))
                            _Panel(
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(n['message'].toString()),
                                  Text(_when(n['created'])),
                                ],
                              ),
                            ),
                          _Pager(data, page, (p) => setState(() => page = p)),
                        ],
                      ),
                    )
                  : section == 'Pharmacy'
                  ? _Pharmacy(role: role, campus: widget.user['location'] as int?)
                  : section == 'Overview'
                  ? const _Stats()
                  : section == 'Audit events'
                  ? const _Audit()
                  : section == 'Schedule'
                  ? _Schedule(user: widget.user)
                  : _Management(role: role);
              if (wide)
                return Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    SizedBox(width: 248, child: nav),
                    const SizedBox(width: 22),
                    Expanded(child: body),
                  ],
                );
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [nav, const SizedBox(height: 16), body],
              );
            },
          ),
        ],
      ),
      maxWidth: 1320,
    );
  }
}

final _appointmentLookup = FutureProvider.autoDispose.family<Json, (String, String)>((ref, key) async {
  final uri = Uri.parse(key.$1);
  final path = uri.replace(path: 'appointments/lookup/').toString();
  return Map<String,dynamic>.from(await ref.watch(apiProvider).post(path, {'term':key.$2}));
});

class _BookingList extends ConsumerWidget {
  final String url, term;
  final Widget Function(Json) builder;
  const _BookingList({required this.url,required this.term,required this.builder});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (term.isEmpty) return _Data(url,builder);
    final provider = _appointmentLookup((url,term));
    return ref.watch(provider).when(data:builder,
      loading:()=>const LinearProgressIndicator(),
      error:(e,_)=>_Notice(_error(e),retry:()=>ref.invalidate(provider)));
  }
}

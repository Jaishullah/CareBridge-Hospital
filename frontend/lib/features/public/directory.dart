part of '../public.dart';

class DirectoryPage extends StatefulWidget {
  final String kind, initial, department, initialLocation;
  const DirectoryPage({
    super.key,
    required this.kind,
    this.initial = '',
    this.department = '',
    this.initialLocation = '',
  });
  @override
  State<DirectoryPage> createState() => _DirectoryState();
}

class _DirectoryState extends State<DirectoryPage> {
  late String term = widget.initial;
  String language = '';
  late String location = widget.initialLocation;
  bool onlyAvailable = false;
  String ordering = 'name,id';
  int page = 1;
  Timer? debounce;
  late final search = TextEditingController(text: widget.initial);
  final languageField = TextEditingController();
  @override
  void dispose() {
    debounce?.cancel();
    search.dispose();
    languageField.dispose();
    super.dispose();
  }

  void updateSearch() {
    debounce?.cancel();
    debounce = Timer(
      const Duration(milliseconds: 260),
      () => setState(() {
        term = search.text.trim();
        language = languageField.text.trim();
        page = 1;
      }),
    );
  }

  @override
  Widget build(BuildContext context) {
    final doctors = widget.kind == 'doctors';
    final url = pathFor('${widget.kind}/', {
      'search': term,
      'page': '$page',
      if (doctors) ...{
        'language': language,
        'ordering':ordering,
        'location': location,
        'department': widget.department,
        if (onlyAvailable) 'available': 'true',
      },
    });
    return PageBody(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SectionTitle(
            doctors ? 'Find a doctor' : 'Departments & specialties',
            subtitle: doctors
                ? 'Browse the physician directory by name, location and availability.'
                : 'Explore clinical teams, support services and department locations.',
          ),
          const SizedBox(height: 18),
          TextField(
            controller: search,
            onChanged: (_) => updateSearch(),
            decoration: InputDecoration(
              labelText: doctors ? 'Name or specialty' : 'Department name',
              prefixIcon: const Icon(Icons.search),
            ),
          ),
          if (doctors) ...[
            const SizedBox(height: 12),
            AdaptiveGrid(
              minimum: 200,
              children: [
                DataView(
                  'locations/',
                  (v) => DropdownButtonFormField<String>(
                    key: ValueKey(location),
                    initialValue: location,
                    decoration: const InputDecoration(labelText: 'Location'),
                    isExpanded: true,
                    items: [
                      const DropdownMenuItem(
                        value: '',
                        child: Text('All locations'),
                      ),
                      if(location.isNotEmpty && !rows(v).any((item)=>'${item['id']}'==location))
                        DropdownMenuItem(value:location,child:Text('Selected campus #$location')),
                      for (final item in rows(v))
                        DropdownMenuItem(
                          value: '${item['id']}',
                          child: Text('${item['name']}'),
                        ),
                    ],
                    onChanged: (value) => setState(() {
                      location = value ?? '';
                      page = 1;
                    }),
                  ),
                ),
                TextField(
                  controller: languageField,
                  decoration: const InputDecoration(
                    labelText: 'Spoken language',
                  ),
                  onChanged: (_) => updateSearch(),
                ),
                CheckboxListTile(
                  contentPadding: EdgeInsets.zero,
                  value: onlyAvailable,
                  onChanged: (v) => setState(() {
                    onlyAvailable = v ?? false;
                    page = 1;
                  }),
                  title: const Text('Available appointments'),
                ),
                DropdownButtonFormField<String>(
                  initialValue:ordering,isExpanded:true,
                  decoration:const InputDecoration(labelText:'Sort physicians'),
                  items:const [
                    DropdownMenuItem(value:'name,id',child:Text('Name (A–Z)')),
                    DropdownMenuItem(value:'next_available,id',child:Text('Earliest appointment')),
                  ],
                  onChanged:(value)=>setState((){ordering=value??'name,id';page=1;}),
                ),
              ],
            ),
          ],
          const SizedBox(height: 18),
          DataView(url, (v) {
            final items = rows(v);
            return Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  '${v['count'] ?? items.length} ${doctors ? 'physicians' : 'departments'}',
                  style: AppTypography.body,
                ),
                const SizedBox(height: 10),
                if (items.isEmpty)
                  const EmptyView(
                    'No matches. Try a different search or location.',
                  )
                else
                  AdaptiveGrid(
                    children: [
                      for (final item in items)
                        if (doctors)
                          DoctorCard(item)
                        else
                          _LinkCard(
                            Icons.apartment,
                            item['name'].toString(),
                            item['group']?.toString() ?? '',
                            () => context.go('/departments/${item['id']}'),
                          ),
                    ],
                  ),
                const SizedBox(height: 16),
                Wrap(
                  alignment: WrapAlignment.end,
                  spacing: 12,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  children: [
                    OutlinedButton(
                      onPressed: page <= 1
                          ? null
                          : () => setState(() => page--),
                      child: const Text('Previous'),
                    ),
                    Text('Page $page'),
                    OutlinedButton(
                      onPressed: v['next'] == null
                          ? null
                          : () => setState(() => page++),
                      child: const Text('Next'),
                    ),
                  ],
                ),
              ],
            );
          }),
        ],
      ),
    );
  }
}

class DoctorCard extends StatelessWidget {
  final RowData data;
  const DoctorCard(this.data, {super.key});
  @override
  Widget build(BuildContext context) {
    final name = data['name'].toString();
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const CircleAvatar(
                backgroundColor: AppColors.pale,
                child: Icon(Icons.person_outline, color: AppColors.teal),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  name,
                  style: const TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 18,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            '${data['department_name'] ?? ''}',
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
          Text('${data['location_name'] ?? ''}'),
          if ((data['qualifications'] ?? '').toString().isNotEmpty)
            Text(
              '${data['qualifications']}',
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
          if (data['available'] is bool)
            Text(
              data['next_available'] != null
                  ? 'Next opening · ${localTime(data['next_available'])}'
                  : data['available'] ? 'Appointments available' : 'No open slots',
              style: const TextStyle(
                color: AppColors.teal,
                fontWeight: FontWeight.w600,
              ),
            ),
          const SizedBox(height: 10),
          Wrap(
            spacing: 5,
            children: [
              TextButton(
                onPressed: () => context.go('/doctors/${data['id']}'),
                child: const Text('View profile'),
              ),
              OutlinedButton(
                onPressed: () => context.go('/book/${data['id']}'),
                child: const Text('Book visit'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class DoctorPage extends StatelessWidget {
  final String id;
  const DoctorPage({super.key, required this.id});
  @override
  Widget build(BuildContext context) => PageBody(
    child: DataView(
      'doctors/$id/',
      (d) => Panel(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextButton(
              onPressed: () => context.go('/doctors'),
              child: const Text('Physician directory'),
            ),
            SectionTitle(
              '${d['name']}',
              subtitle: '${d['department_name']} · ${d['location_name']}',
            ),
            const SizedBox(height: 16),
            Text('${d['biography'] ?? ''}', style: AppTypography.body),
            const SizedBox(height: 12),
            Text('Qualifications: ${d['qualifications'] ?? ''}'),
            Text('Languages: ${d['language'] ?? ''}'),
            if(d['next_available']!=null)
              Text('Next opening · ${localTime(d['next_available'])} (your local time)'),
            TextButton.icon(onPressed:()=>context.go('/departments/${d['department']}'),
              icon:const Icon(Icons.apartment_outlined),label:const Text('Explore department')),
            const SizedBox(height: 18),
            FilledButton(
              onPressed: () => context.go('/book/$id'),
              child: const Text('Request an appointment'),
            ),
          ],
        ),
      ),
    ),
  );
}

class DepartmentPage extends StatelessWidget {
  final String id;
  const DepartmentPage({super.key, required this.id});
  @override
  Widget build(BuildContext context) => PageBody(
    child: DataView(
      'departments/$id/',
      (d) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SectionTitle(
            '${d['name']}',
            subtitle: '${d['group']} · ${d['location_name']}',
          ),
          const SizedBox(height: 14),
          Text('${d['overview'] ?? ''}', style: AppTypography.body),
          if ((d['services'] ?? '').toString().isNotEmpty) ...[
            const SizedBox(height: 12),
            Text('Services', style: Theme.of(context).textTheme.titleLarge),
            Text('${d['services']}'),
          ],
          const SizedBox(height: 16),
          DataView(
            'doctors/?department=$id&page_size=3',
            (v) => rows(v).isEmpty
                ? const EmptyView(
                    'This service does not list individual physicians.',
                  )
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const SectionTitle('Department clinicians'),
                      const SizedBox(height: 12),
                      AdaptiveGrid(
                        children: rows(
                          v,
                        ).take(3).map((d) => DoctorCard(d)).toList(),
                      ),
                      TextButton(
                        onPressed: () => context.go('/doctors?department=$id'),
                        child: const Text('Browse the full team'),
                      ),
                    ],
                  ),
          ),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton(
              onPressed: () => context.go('/pages'),
              child: const Text('Patient and visitor information'),
            ),
          ),
        ],
      ),
    ),
  );
}

part of '../public.dart';

class LocationsPage extends StatefulWidget {
  const LocationsPage({super.key});
  @override
  State<LocationsPage> createState()=>_LocationsState();
}

class _LocationsState extends State<LocationsPage> {
  int page=1;
  String search='';

  @override
  Widget build(BuildContext context) => PageBody(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SectionTitle(
          'Hospital locations',
          subtitle: 'Find a campus and its visitor information.',
        ),
        const SizedBox(height: 20),
        TextField(
          decoration:const InputDecoration(labelText:'Search campus or address',prefixIcon:Icon(Icons.search)),
          textInputAction:TextInputAction.search,
          onSubmitted:(value)=>setState((){search=value.trim();page=1;}),
        ),
        const SizedBox(height:16),
        DataView(
          pathFor('locations/',{'search':search,'page':'$page'}),
          (data) => Column(
            crossAxisAlignment:CrossAxisAlignment.stretch,
            children: [
              if(rows(data).isEmpty) const EmptyView('No campuses match this search.'),
              AdaptiveGrid(children:[for (final item in rows(data))
                Panel(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(
                        Icons.location_on_outlined,
                        color: AppColors.teal,
                      ),
                      const SizedBox(height: 8),
                      Text(
                        item['name'].toString(),
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      Text(item['address'].toString()),
                      TextButton(
                        onPressed: () =>
                            context.go('/doctors?location=${item['id']}'),
                        child: const Text('Find a physician here'),
                      ),
                    ],
                  ),
                ),
              ]),
              if(page>1 || data['next']!=null) _ListPager(page:page,more:data['next']!=null,onChange:(v)=>setState(()=>page=v)),
            ],
          ),
        ),
      ],
    ),
  );
}

class _ListPager extends StatelessWidget {
  final int page;
  final bool more;
  final ValueChanged<int> onChange;
  const _ListPager({required this.page,required this.more,required this.onChange});
  @override
  Widget build(BuildContext context)=>Wrap(spacing:10, crossAxisAlignment:WrapCrossAlignment.center,children:[
    TextButton(onPressed:page<=1?null:()=>onChange(page-1),child:const Text('Previous')),
    Text('Page $page'),
    TextButton(onPressed:more?()=>onChange(page+1):null,child:const Text('Next'))
  ]);
}

class ContentPage extends StatefulWidget {
  const ContentPage({super.key, required this.kind, this.id});
  final String kind;
  final String? id;
  @override
  State<ContentPage> createState() => _ContentState();
}

class _ContentState extends State<ContentPage> {
  int page = 1;
  String search='';
  @override
  Widget build(BuildContext context) {
    final title = widget.kind == 'pages'
        ? 'Patient and visitor guide'
        : 'Health library';
    if (widget.id != null) {
      return PageBody(
        max: 850,
        child: DataView(
          '${widget.kind}/${widget.id}/',
          (value) => Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              TextButton(
                onPressed: () => context.go('/${widget.kind}'),
                child: Text(title),
              ),
              SectionTitle(value['title'].toString()),
              if(value['slug']=='about') const Text('CareBridge Hospital 1.6 — Emergency Department · Build 50001'),
              const SizedBox(height: 20),
              SelectableText(
                value['body'].toString(),
                style: AppTypography.body,
              ),
            ],
          ),
        ),
      );
    }
    return PageBody(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SectionTitle(title),
          const SizedBox(height: 18),
          TextField(
            decoration:InputDecoration(labelText:widget.kind=='pages'?'Search patient information':'Search published articles',prefixIcon:const Icon(Icons.search)),
            textInputAction:TextInputAction.search,
            onSubmitted:(value)=>setState((){search=value.trim();page=1;}),
          ),
          const SizedBox(height:16),
          DataView(
            pathFor('${widget.kind}/',{'page':'$page','search':search}),
            (data) => Column(
              children: [
                if (rows(data).isEmpty)
                  EmptyView(search.isEmpty?'No content has been published yet.':'No results match this search.'),
                AdaptiveGrid(
                  children: [
                    for (final item in rows(data))
                      _LinkCard(
                        widget.kind == 'pages'
                            ? Icons.info_outline
                            : Icons.menu_book_outlined,
                        item['title'].toString(),
                        excerpt(item['body'].toString()),
                        () => context.go('/${widget.kind}/${item['id']}'),
                      ),
                  ],
                ),
                if(page>1 || data['next']!=null) _ListPager(page:page,more:data['next']!=null,onChange:(v)=>setState(()=>page=v)),
              ],
            ),
          ),
        ],
      ),
    );
  }

  String excerpt(String value) =>
      value.length <= 105 ? value : '${value.substring(0, 104).trimRight()}…';
}

class ContactPage extends ConsumerStatefulWidget {
  const ContactPage({super.key});
  @override
  ConsumerState<ContactPage> createState() => _ContactState();
}

class _ContactState extends ConsumerState<ContactPage> {
  final formKey = GlobalKey<FormState>();
  final name = TextEditingController(),
      email = TextEditingController(),
      message = TextEditingController();
  bool sending = false;
  String feedback = '';
  @override
  void dispose() {
    name.dispose();
    email.dispose();
    message.dispose();
    super.dispose();
  }

  Future<void> send() async {
    if (sending || !formKey.currentState!.validate()) return;
    setState(() => sending = true);
    try {
      await ref.read(apiProvider).post('inquiries/', {
        'name': name.text.trim(),
        'email': email.text.trim(),
        'message': message.text.trim(),
      });
      if (!mounted) return;
      message.clear();
      setState(() => feedback = 'Your administrative inquiry was received.');
    } catch (err) {
      if (mounted) setState(() => feedback = err.toString());
    } finally {
      if (mounted) setState(() => sending = false);
    }
  }

  @override
  Widget build(BuildContext context) => PageBody(
    max: 800,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SectionTitle(
          'Contact the hospital',
          subtitle: 'Send an administrative inquiry using fictional details.',
        ),
        const SizedBox(height: 18),
        DataView(
          'settings/',
          (s) => Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  s['name'].toString(),
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                for (final field in ['address', 'email', 'phone'])
                  if ((s[field] ?? '').toString().isNotEmpty)
                    SelectableText(s[field].toString()),
              ],
            ),
          ),
        ),
        const SizedBox(height: 18),
        Form(
          key: formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextFormField(
                controller: name,
                decoration: const InputDecoration(labelText: 'Name'),
                maxLength: 100,
                validator: (v) =>
                    v == null || v.trim().isEmpty ? 'Enter a name.' : null,
              ),
              TextFormField(
                controller: email,
                decoration: const InputDecoration(labelText: 'Email'),
                keyboardType: TextInputType.emailAddress,
                maxLength: 254,
                validator: (v) => v == null || !v.contains('@')
                    ? 'Enter an email address.'
                    : null,
              ),
              TextFormField(
                controller: message,
                decoration: const InputDecoration(
                  labelText: 'How can we help?',
                ),
                maxLines: 4,
                maxLength: 2000,
                validator: (v) => v == null || v.trim().isEmpty
                    ? 'Enter your inquiry.'
                    : null,
              ),
              if (feedback.isNotEmpty)
                Semantics(liveRegion: true, child: Text(feedback)),
              FilledButton(
                onPressed: sending ? null : send,
                child: Text(sending ? 'Sending…' : 'Send inquiry'),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

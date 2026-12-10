part of '../account.dart';

const _labRoles = {'lab_collector', 'lab_tech', 'lab_reviewer', 'lab_supervisor'};
String _labTestLabel(Json row) => "${row['code']} · ${row['name']} · ${row['campus_name'] ?? row['campus']}";
String _labCampusLabel(Json row) => row['name'].toString();
List<Json> _labList(Object? value) => (value is List ? value : const []).whereType<Map>().map((v) => Json.from(v)).toList();

Future<void> _newLabOrder(BuildContext context, WidgetRef ref, [Json? appointment]) async {
  final saved = await showDialog<bool>(
    context: context, barrierDismissible: false,
    builder: (_) => _LabOrderForm(appointment: appointment),
  );
  if (saved == true && context.mounted) {
    ref.invalidate(_resource);
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Laboratory order submitted')));
  }
}

class _LabOrderForm extends ConsumerStatefulWidget {
  final Json? appointment;
  const _LabOrderForm({this.appointment});
  @override
  ConsumerState<_LabOrderForm> createState() => _LabOrderFormState();
}

class _LabOrderFormState extends ConsumerState<_LabOrderForm> {
  final form = GlobalKey<FormState>();
  final patient = TextEditingController(), notes = TextEditingController();
  final tests = <int,Json>{}, panels = <int,Json>{};
  Json? campus;
  String requestKey = newRequestKey(), error = '';
  bool checking = false, busy = false;

  @override
  void dispose() { patient.dispose(); notes.dispose(); super.dispose(); }

  Future<void> choose({required bool panel}) async {
    final row = await showDialog<Json>(context: context, builder: (_) => _LookupDialog(
      panel ? 'test panel' : 'laboratory test',
      _Lookup('laboratory/${panel ? 'panels' : 'tests'}/', _labTestLabel, searchable: true,
          query: {'active': 'true', if(campus != null) 'campus': campus!['id']}),
    ));
    if (!mounted || row == null) return;
    setState(() {
      campus ??= {'id':row['campus'], 'name':row['campus_name'] ?? 'Campus ${row['campus']}'};
      (panel ? panels : tests)[row['id'] as int] = row;
      requestKey = newRequestKey(); error = '';
    });
  }

  Future<void> chooseCampus() async {
    final row = await showDialog<Json>(context:context,builder:(_)=>const _LookupDialog('performing campus',
      _Lookup('locations/',_labCampusLabel,searchable:true)));
    if(row!=null && mounted) setState(() {
      if (row['id'] != campus?['id']) { tests.clear(); panels.clear(); requestKey = newRequestKey(); }
      campus=row;
    });
  }

  Future<void> submit() async {
    if (busy || !form.currentState!.validate()) return;
    if (tests.isEmpty && panels.isEmpty) {setState(()=>error='Choose at least one test or panel.');return;}
    if (!checking) {setState(() {checking=true;error='';});return;}
    setState(() {busy=true;error='';});
    try {
      await ref.read(apiProvider).post('laboratory/orders/',{
        if(widget.appointment!=null) 'appointment':widget.appointment!['id'] else 'patient':int.parse(patient.text.trim()),
        'tests':tests.keys.toList(), 'panels': panels.keys.toList(), 'notes':notes.text.trim(),'request_key':requestKey,
      });
      if (mounted) Navigator.pop(context,true);
    } catch(e) {
      if (mounted) setState(()=>error=_error(e));
    } finally {
      if(mounted) setState(()=>busy=false);
    }
  }

  @override
  Widget build(BuildContext context) => PopScope(canPop:!busy,child:AlertDialog(
    title:Text(checking ? 'Review laboratory order' : 'Order laboratory tests'),
    scrollable:true,
    content:SizedBox(width:460,child:Form(key:form,child:Column(
      crossAxisAlignment:CrossAxisAlignment.stretch,
      mainAxisSize:MainAxisSize.min,children:[
        if(widget.appointment!=null) Text("${widget.appointment!['patient_name']} · Visit ${widget.appointment!['reference'] ?? widget.appointment!['id']}"),
        if(widget.appointment==null && !checking) TextFormField(controller:patient,
          keyboardType:TextInputType.number,onChanged:(_)=>requestKey=newRequestKey(),
          decoration:const InputDecoration(labelText:'Patient record ID',helperText:'Use a patient in your authorized care history.'),
          validator:(v)=>(int.tryParse(v?.trim() ?? '') ?? 0)>0 ? null:'Enter the patient record number.'),
        if(widget.appointment==null && checking) Text('Patient record ${patient.text.trim()}'),
        const SizedBox(height:12),
        if(!checking) OutlinedButton.icon(onPressed:chooseCampus, icon:const Icon(Icons.location_on_outlined),
          label:Text(campus==null?'Choose performing campus':'Performing campus: ${campus!['name']}')),
        if(checking && campus!=null) Text('Performing campus: ${campus!['name']}'),
        const SizedBox(height:8),
        for(final selected in [tests,panels]) for(final entry in selected.entries)
          ListTile(contentPadding:EdgeInsets.zero,title:Text(entry.value['name'].toString()),
            subtitle:Text(entry.value['code'].toString()),trailing:checking?null:IconButton(
              tooltip:'Remove ${entry.value['name']}',icon:const Icon(Icons.close),
              onPressed:()=>setState((){selected.remove(entry.key); requestKey=newRequestKey();}))),
        if(!checking) Wrap(spacing:8,children:[
          TextButton.icon(onPressed:()=>choose(panel:false),icon:const Icon(Icons.add),label:const Text('Add test')),
          TextButton.icon(onPressed:()=>choose(panel:true),icon:const Icon(Icons.add),label:const Text('Add panel')),
        ]),
        if(!checking) TextFormField(controller:notes,maxLines:2,maxLength:500,
          onChanged:(_)=>requestKey=newRequestKey(),decoration:const InputDecoration(labelText:'Ordering notes (optional)')),
        if(checking && notes.text.trim().isNotEmpty) Text(notes.text.trim()),
        if(error.isNotEmpty) _Notice(error),
      ]))),
      actions:[
        TextButton(onPressed:busy?null:()=>Navigator.pop(context,false),child:const Text('Cancel')),
        if(checking) TextButton(onPressed:busy?null:()=>setState(()=>checking=false),child:const Text('Edit order')),
        FilledButton(onPressed:busy?null:submit,child:Text(busy?'Submitting…':checking?'Submit order':'Review order')),
      ]));
}

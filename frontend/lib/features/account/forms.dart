part of '../account.dart';

class _Field {
  final String name, label;
  final bool secret, optional, numeric, multiline;
  final Map<String,String>? choices;
  final _Lookup? lookup;
  final int? min, max;
  const _Field(this.name,this.label,{this.secret=false,this.optional=false,this.numeric=false,this.multiline=false,this.choices,this.lookup,this.min,this.max});
}

Future<bool> _edit(BuildContext context, WidgetRef ref, String title, String path,
    List<_Field> fields,{Json original=const {}, Json extra=const {}, bool patch=false, String? confirm, String? description, String? fieldsKey}) async {
  return await showDialog<bool>(barrierDismissible:false,context:context,builder:(context)=>_EditDialog(
    fieldsKey:fieldsKey,title:title,path:path,fields:fields,original:original,extra:extra,patch:patch,confirm:confirm,description:description,
  )) ?? false;
}

class _EditDialog extends ConsumerStatefulWidget {
  final String title,path;
  final List<_Field> fields;
  final Json original,extra;
  final bool patch;
  final String? confirm,description,fieldsKey;
  const _EditDialog({required this.title,required this.path,required this.fields,
    this.fieldsKey,required this.original,required this.extra,required this.patch,this.confirm,this.description});
  @override
  ConsumerState<_EditDialog> createState()=>_EditDialogState();
}
class _EditDialogState extends ConsumerState<_EditDialog> {
  final form=GlobalKey<FormState>();
  final values=<String,dynamic>{};
  bool busy=false;
  String? error;
  Future<void> save() async {
    if (busy || !form.currentState!.validate()) return;
    values.clear();
    form.currentState!.save();
    final data = <String, dynamic>{...widget.extra};
    if (widget.fieldsKey == null) {
      data.addAll(values);
    } else {
      data[widget.fieldsKey!] = Map.of(values);
    }
    setState((){busy=true;error=null;});
    try {
      if(widget.patch){await ref.read(apiProvider).patch(widget.path,data);}
      else {await ref.read(apiProvider).post(widget.path,data);}
      if (mounted) Navigator.pop(context,true);
    } catch(e){if(mounted)setState(()=>error=_error(e));}
    finally{if(mounted)setState(()=>busy=false);}
  }
  @override
  Widget build(BuildContext context)=>PopScope(canPop:!busy,child:AlertDialog(
    title:Text(widget.title),scrollable:true,
    content:SizedBox(width:440,child:Form(key:form,child:Column(mainAxisSize:MainAxisSize.min,children:[
      if(widget.description!=null) Padding(padding:const EdgeInsets.only(bottom:12),child:Text(widget.description!)),
      for(final f in widget.fields) Padding(padding:const EdgeInsets.symmetric(vertical:6),child:
        f.lookup != null ? FormField<Json>(
          validator:(row)=> row==null && !f.optional ? 'Choose ${f.label.toLowerCase()}' : null,
          onSaved:(row){if(row!=null) values[f.name]=row[f.lookup!.keyField];},
          builder:(state)=>InputDecorator(decoration:InputDecoration(labelText:f.label,errorText:state.errorText),
            isEmpty:false,child:TextButton(
              onPressed:busy?null:() async{
                final row=await showDialog<Json>(context:context,builder:(_)=>_LookupDialog(f.label,f.lookup!));
                if(row!=null && state.mounted) state.didChange(row);
              },child:Text(state.value==null?'Select ${f.label.toLowerCase()}':f.lookup!.label(state.value!)))),
        ) : f.choices != null ? DropdownButtonFormField<String>(
          isExpanded:true,
          initialValue:f.choices!.containsKey(widget.original[f.name]?.toString()) ? widget.original[f.name]?.toString() : null,
          decoration:InputDecoration(labelText:f.label),
          items:f.choices!.entries.map((e)=>DropdownMenuItem(value:e.key,child:Text(e.value,overflow:TextOverflow.ellipsis))).toList(),
          onChanged:busy?null:(_){},validator:(v)=>v==null&&!f.optional?'Choose an option':null,
          onSaved:(v){if(v!=null) values[f.name]=f.numeric?int.parse(v):v;},
        ) : TextFormField(
          enabled:!busy,initialValue:widget.original[f.name]?.toString(),obscureText:f.secret,
          autocorrect:!f.secret,enableSuggestions:!f.secret,maxLines:f.multiline?4:1,
          keyboardType:f.numeric?TextInputType.number:f.name=='email'?TextInputType.emailAddress:null,
          decoration:InputDecoration(labelText:f.label),
          validator:(v){if((v??'').trim().isEmpty&&!f.optional)return 'Enter ${f.label}';if(f.numeric&&(v??'').isNotEmpty&&int.tryParse(v!)==null)return 'Enter a whole number';final number=int.tryParse((v??'').trim());if(number!=null&&f.min!=null&&number<f.min!)return 'Minimum ${f.min}';if(number!=null&&f.max!=null&&number>f.max!)return 'Maximum ${f.max}';return null;},
          onSaved:(v){final text=f.secret?(v??''):(v??'').trim();if(text.isNotEmpty||(!f.numeric&&!f.optional))values[f.name]=f.numeric?int.parse(text):text;},
        )),
      if(error!=null)_Notice(error!),
    ]))),
    actions:[TextButton(onPressed:busy?null:()=>Navigator.pop(context),child:const Text('Cancel')),
      FilledButton(onPressed:busy?null:save,child:Text(busy?'Saving…':widget.confirm??'Save'))],
  ));
}

class PasswordResetScreen extends ConsumerStatefulWidget {
  final String? uid,token;
  const PasswordResetScreen({super.key,this.uid,this.token});
  @override
  ConsumerState<PasswordResetScreen> createState()=>_PasswordResetState();
}
class _PasswordResetState extends ConsumerState<PasswordResetScreen>{
  final value=TextEditingController();
  bool busy=false,done=false;
  String? message;
  bool get confirm=>widget.uid!=null&&widget.token!=null;
  @override
  void dispose(){value.dispose();super.dispose();}
  Future<void> submit() async{
    if(value.text.trim().isEmpty){setState(()=>message='Enter the requested information.');return;}
    setState((){busy=true;message=null;});
    try{
      await ref.read(apiProvider).post(confirm?'auth/password-reset/confirm/':'auth/password-reset/',confirm?
        {'uid':widget.uid,'token':widget.token,'password':value.text}:{'email':value.text.trim()});
      if(mounted)setState((){done=true;message=confirm?'Password updated. You can sign in.':'If an eligible account exists, a recovery message will be sent through the configured email service.';});
    }catch(e){if(mounted)setState(()=>message=_error(e));}finally{if(mounted)setState(()=>busy=false);}
  }
  @override
  Widget build(BuildContext context)=>_PageFrame('Password recovery',confirm?'Choose a new account password.':'Enter the email address on your account.',_Panel(Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
    if(!done)TextField(controller:value,obscureText:confirm,decoration:InputDecoration(labelText:confirm?'New password':'Email address')),
    if(message!=null)_Notice(message!),const SizedBox(height:12),
    if(!done)FilledButton(onPressed:busy?null:submit,child:Text(confirm?'Save new password':'Request recovery email')),
    TextButton(onPressed:()=>context.go('/login'),child:const Text('Back to sign in')),
  ])),maxWidth:560);
}

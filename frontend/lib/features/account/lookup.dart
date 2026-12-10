part of '../account.dart';

class _Lookup {
  final String path;
  final String keyField;
  final String Function(Json) label;
  final Map<String,dynamic> query;
  final bool searchable;
  const _Lookup(this.path,this.label,{this.keyField='id',this.query=const {},this.searchable=false});
}

String _medicineLabel(Json m) => "${m['name']} · ${m['unit']} (${m['code']})";
String _storeLabel(Json row) => "${row['name']} · ${row['campus_name']}";
String _supplierLabel(Json row) => row['name'].toString();
String _departmentLabel(Json row) => row['name'].toString();
const _formulary = _Lookup('pharmacy/formulary/',_medicineLabel,keyField:'code',searchable:true);

class _LookupDialog extends ConsumerStatefulWidget {
  final String title;
  final _Lookup source;
  const _LookupDialog(this.title,this.source);
  @override
  ConsumerState<_LookupDialog> createState()=>_LookupDialogState();
}
class _LookupDialogState extends ConsumerState<_LookupDialog>{
  final input=TextEditingController();
  int page=1;
  String term='';
  @override
  void dispose(){input.dispose();super.dispose();}
  void search(){setState((){page=1;term=input.text.trim();});}
  @override
  Widget build(BuildContext context){
    final source=widget.source;
    final url=_url(source.path,{...source.query,'page':page,'page_size':12,'search':term});
    return AlertDialog(scrollable:true,title:Text('Select ${widget.title.toLowerCase()}'),content:SizedBox(width:440,
      child:Column(mainAxisSize:MainAxisSize.min,children:[
        if(source.searchable) TextField(controller:input,textInputAction:TextInputAction.search,onSubmitted:(_)=>search(),
          decoration:InputDecoration(labelText:'Search',suffixIcon:IconButton(onPressed:search,tooltip:'Search',icon:const Icon(Icons.search)))),
        _Data(url,(data){
          final rows=_rows(data);
          return Column(children:[
            if(rows.isEmpty)const Padding(padding:EdgeInsets.all(12),child:Text('No matching options on this page.')),
            for(final row in rows)ListTile(title:Text(source.label(row)),onTap:()=>Navigator.of(context).pop(row)),
            _Pager(data,page,(p)=>setState(()=>page=p))
          ]);
        })
      ])),
      actions:[TextButton(onPressed:()=>Navigator.of(context).pop(),child:const Text('Cancel'))]);
  }
}

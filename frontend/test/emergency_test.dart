import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'inpatient_test.dart' show IpdFixture, open;

class EmergencyFixture extends IpdFixture {
  final bool linked;
  EmergencyFixture({this.linked=false}):super('receptionist');
  @override
  Future<dynamic> get(String path,{Map<String,dynamic>? query}) async {
    if(path=='emergency/workspace/') return {'actor':8,'role':role,'units':[{'id':1,'name':'Training ED','triage':false}]};
    if(path.endsWith('/board/')) return {'count':1,'results':[{'id':'fictional','patient_id':20,'temporary':true,'verified_link':linked,'source':'ambulance','revision':1}]};
    return super.get(path,query:query);
  }
}

void main(){
  testWidgets('An active identity link appears on the board',(t) async {
    await open(t,EmergencyFixture(linked:true),390);
    final nav=find.widgetWithText(ChoiceChip,'Emergency department');
    await t.ensureVisible(nav);
    await t.tap(nav);
    await t.pumpAndSettle();
    expect(find.textContaining('Identity verified (linked)'),findsOneWidget);
    expect(find.textContaining('Temporary identity'),findsNothing);
  });
  for(final width in [390.0,1200.0]){
    testWidgets('ED board and unidentified arrival form at width $width',(t) async {
      await open(t,EmergencyFixture(),width);
      final nav=find.widgetWithText(ChoiceChip,'Emergency department');
      await t.ensureVisible(nav);
      await t.tap(nav);
      await t.pumpAndSettle();
      expect(find.textContaining('Temporary identity'),findsOneWidget);
      final arrival=find.text('Unidentified arrival');
      await t.ensureVisible(arrival);
      await t.tap(arrival);
      await t.pumpAndSettle();
      expect(find.text('Arrival source'),findsOneWidget);
      expect(find.text('Verified patient identifier'),findsNothing);
    });
  }
}

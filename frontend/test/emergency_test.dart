import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'inpatient_test.dart' show IpdFixture, open, press;

class EmergencyFixture extends IpdFixture {
  final bool linked;
  final boardQueries = <Map<String, dynamic>>[];

  EmergencyFixture({this.linked = false}) : super('receptionist');

  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'emergency/workspace/') {
      return {
        'actor': 8,
        'role': role,
        'units': [{'id': 1, 'name': 'Training ED', 'triage': false}],
      };
    }
    if (path == 'emergency/units/1/staff/' && query?['role'] == 'nurse') {
      return {
        'count': 1,
        'results': [{'id': 42, 'username': 'Training Nurse', 'role': 'nurse'}],
      };
    }
    if (path.endsWith('/board/')) {
      boardQueries.add({...?query});
      return {
        'count': 1,
        'as_of': '2026-12-11T12:30:00Z',
        'results': [
          {
            'id': 'fictional',
            'patient_id': 20,
            'temporary': true,
            'verified_link': linked,
            'source': 'ambulance',
            'revision': 1,
            'arrived': '2026-12-11T11:15:00Z',
            'reassess_at': '2026-12-11T12:29:00Z',
          },
        ],
      };
    }
    return super.get(path, query: query);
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
  testWidgets('ED board filters and refreshes the current snapshot', (t) async {
    final api = EmergencyFixture();
    await open(t, api, 390);
    await press(t, 'Emergency department');
    expect(find.textContaining('In ED 1h 15m'), findsOneWidget);
    expect(find.textContaining('Reassessment overdue'), findsOneWidget);

    await press(t, 'Filter assigned nurse');
    await press(t, 'Training Nurse');
    expect(api.boardQueries.last['nurse'], '42');

    final reads = api.boardQueries.length;
    await press(t, 'Refresh board');
    expect(api.boardQueries, hasLength(reads + 1));
    expect(api.boardQueries.last['nurse'], '42');

    await press(t, 'Clear filters');
    expect(api.boardQueries.last.containsKey('nurse'), isFalse);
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

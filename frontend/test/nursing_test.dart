import 'package:flutter_test/flutter_test.dart';
import 'inpatient_test.dart' show IpdFixture, open, press;

class NursingFixture extends IpdFixture {
  NursingFixture() : super('nurse');
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'nursing/workspace/') {
      return {
        'resources': ['assignments', 'observations'],
        'actions': {},
        'demo_emar': false
      };
    }
    if (path.startsWith('nursing/assignments/')) {
      return {
        'count': 1,
        'results': [
          {'id': 1, 'placement': 7, 'patient': 'Training patient'}
        ]
      };
    }
    if (path == 'nursing/chart/7/') {
      return {
        'patient': 'Training patient',
        'patient_reference': 'TRAIN-7',
        'allergy_status': 'unknown',
        'ward': 'Demo',
        'bed': '7'
      };
    }
    return super.get(path, query: query);
  }
}

void main() {
  for (final width in [390.0, 768.0, 1280.0]) {
    testWidgets('Assigned nursing chart and allergy status at width $width',
        (t) async {
      await open(t, NursingFixture(), width);
      await press(t, 'Nursing management');
      await press(t, 'Training patient');
      await press(t, 'Open nursing chart');
      expect(find.text('Allergy status: unknown'), findsOneWidget);
      await press(t, 'Close chart');
      expect(find.text('Allergy status: unknown'), findsNothing);
    });
  }
}

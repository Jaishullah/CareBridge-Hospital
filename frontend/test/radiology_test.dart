import 'package:flutter_test/flutter_test.dart';
import 'inpatient_test.dart' show IpdFixture, open;

class RadiologyFixture extends IpdFixture {
  RadiologyFixture() : super('radiologist');
  @override
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) async {
    if (path == 'radiology/workspace/')
      return {
        'resources': ['orders', 'reports'],
        'actions': {}
      };
    if (path == 'radiology/orders/')
      return {
        'count': 1,
        'results': [
          {
            'id': 3,
            'state': 'completed',
            'accession': 'TRAIN-RIS',
            'revision': 4,
            'procedure__name': 'Synthetic CT'
          }
        ]
      };
    return super.get(path, query: query);
  }
}

void main() {
  for (final width in [390.0, 1280.0]) {
    testWidgets('Radiologist sees assigned examination at width $width',
        (t) async {
      await open(t, RadiologyFixture(), width);
      expect(find.text('TRAIN-RIS'), findsOneWidget);
      expect(find.textContaining('PACS disconnected'), findsOneWidget);
    });
  }
}

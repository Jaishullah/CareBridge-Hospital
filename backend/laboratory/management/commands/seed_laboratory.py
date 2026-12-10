from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from care.models import HospitalLocation, Department
from laboratory.catalog_models import LabCategory, LabTest, LabPanel

CATEGORIES = (
    'Hematology', 'Clinical Chemistry', 'Microbiology', 'Immunology', 'Serology',
    'Urinalysis', 'Clinical Pathology', 'Molecular Diagnostics', 'Endocrine Testing',
    'Coagulation Studies', 'Histopathology',
)


class Command(BaseCommand):
    help = 'Create the fictional CareBridge laboratory training catalog at seeded demo campuses.'

    @transaction.atomic
    def handle(self, *args, **options):
        campuses = HospitalLocation.objects.filter(hospital__name='CareBridge Hospital').order_by('pk')
        if not campuses.exists():
            raise CommandError('Run seed_demo before seed_laboratory.')
        for campus in campuses:
            department = Department.objects.filter(location=campus, name__icontains='laboratory').first()
            items = []
            for i, label in enumerate(CATEGORIES, 1):
                category, _ = LabCategory.objects.get_or_create(name=label)
                numeric = i in (1, 2)
                test, _ = LabTest.objects.get_or_create(
                    campus=campus, code=f'DEMO-{i:02}', defaults={
                        'name': f'{label} training observation', 'category': category,
                        'department': department, 'unit': 'demo units' if numeric else '',
                        'result_type': 'numeric' if numeric else 'text', 'requires_specimen': True,
                        'specimen_type': 'Synthetic training sample', 'requires_qc': True,
                        'method': 'Training method 1', 'description': 'Fictional catalog item for software testing.',
                    })
                items.append(test)
            panel, created = LabPanel.objects.get_or_create(
                campus=campus, code='DEMO-PANEL', defaults={'name':'Core training observations'})
            if created:
                panel.tests.add(*items[:2])
        self.stdout.write(f'Laboratory training catalog available at {campuses.count()} campus(es).')

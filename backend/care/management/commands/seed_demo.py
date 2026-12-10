"""Install synthetic medical directories and a rolling two-week appointment horizon."""
from datetime import datetime, time, timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from care import models as m

GROUPS = {
    "Heart and vascular": "Cardiology|Interventional cardiology|Cardiac electrophysiology|Heart failure cardiology|Cardiac surgery|Vascular surgery",
    "Neurosciences": "Neurology|Neurosurgery|Stroke medicine|Epilepsy|Movement disorders|Neurophysiology|Neuroradiology|Neurorehabilitation",
    "Internal medicine": "Internal medicine|Family medicine|Geriatric medicine|Endocrinology|Rheumatology|Allergy and immunology|Infectious diseases|Pulmonology|Sleep medicine|Nephrology|Dermatology|Palliative medicine|Occupational medicine|Psychiatry",
    "Digestive and transplant": "Gastroenterology|Hepatology|Advanced endoscopy|Colorectal surgery|Hepatobiliary surgery|Transplant surgery|Bariatric surgery",
    "Cancer and blood": "Medical oncology|Radiation oncology|Surgical oncology|Hematology|Stem cell transplantation|Gynecologic oncology|Breast surgery",
    "Surgery and perioperative care": "General surgery|Anesthesiology|Pain medicine|Thoracic surgery|Plastic surgery|Urology|Ear, nose and throat|Ophthalmology|Dentistry and maxillofacial surgery",
    "Orthopedics and mobility": "Orthopedics|Spine surgery|Hand surgery|Sports medicine|Physical medicine and rehabilitation",
    "Women and children": "Obstetrics|Gynecology|Maternal-fetal medicine|Reproductive medicine|Pediatrics|Neonatology|Pediatric cardiology|Pediatric surgery|Pediatric intensive care|Child and adolescent psychiatry",
    "Emergency and critical care": "Emergency medicine|Critical care medicine|Trauma surgery|Burn care|Clinical toxicology",
    "Diagnostic services": "Diagnostic radiology|Interventional radiology|Nuclear medicine|Anatomic pathology|Clinical pathology|Transfusion medicine|Clinical genetics",
    "Allied health": "Physiotherapy|Occupational therapy|Speech and language therapy|Audiology|Dietetics|Medical social work",
    "Clinical support": "Hospital pharmacy|Sterile processing|Patient transport|Health information management|Infection prevention|Patient safety and quality",
    "Hospital operations": "Admissions and registration|Patient financial services|Procurement and supply chain|Biomedical engineering|Facilities and maintenance|Environmental services|Health informatics|Workforce and staffing|Food services|Emergency preparedness",
}
FIRST = "Amina Ben Clara Daniel Elisa Farah Grace Hana Idris Joel Kai Leila Mina Noah Omar Priya Raya Sana Tariq Una Vera Willa Yasir Zoe".split()
LAST = "Abbasi Baker Chen Diaz Ellis Farouk Green Hassan Iqbal Jones Kim Leone Moore Nasser Omar Park Quinn Reed Silva Tan Ueda Vale Wang Xu Younis Zaki".split()
PAGES = {
    "about": ("About CareBridge Hospital 1.6 — Emergency Department", "CareBridge is a fictional teaching hospital network created to demonstrate patient and staff workflows."),
    "mission": ("Mission and vision", "Our demonstration service brings specialist discovery, appointment booking and hospital information together."),
    "history": ("Hospital history", "This fictional hospital has no operating history. The campus directory illustrates how a growing network can organize services."),
    "facilities": ("Facilities", "The demonstration includes outpatient consultation rooms, diagnostic services and campus-based reception teams."),
    "leadership": ("Leadership", "Hospital and campus administrators oversee the demonstration directory and manage access by role."),
    "quality": ("Quality and safety", "Use fictional records only. Administrators can review a history of appointment changes. No accreditation is claimed."),
    "accreditations": ("Accreditations", "No accreditation or clinical certification has been verified for this fictional hospital."),
    "patient-guide": ("Patient guide", "Find a physician, choose an available date and sign in to request a slot. Your dashboard shows the current status."),
    "visiting-guidelines": ("Visiting guidelines", "Check the campus on your appointment confirmation before a fictional visit. The reception team can review booking changes."),
    "insurance": ("Insurance information", "This demonstration does not process claims or verify insurance benefits."),
    "international-patients": ("International patients", "Compare appointment times in the hospital time zone and check the campus address before planning a visit."),
    "careers": ("Careers", "There are currently no advertised vacancies at the fictional hospital."),
    "news": ("News and announcements", "The demonstration directory is open. Patients can search by name, specialty, language and location."),
    "faq": ("Frequently asked questions", "Where can I find my booking? Sign in and open your dashboard. How do I make a change? Open an active booking to see the available actions."),
    "privacy": ("Demonstration privacy notice", "Use invented contact details. This test application stores accounts, requests and operational logs in its configured database. Contact the local administrator about deletion."),
    "terms": ("Terms of use", "This local software demonstrates administrative workflows. It does not arrange actual hospital care."),
    "accessibility": ("Accessibility", "Use keyboard navigation and browser zoom to explore the app. Report barriers through Contact. Independent accessibility testing remains necessary."),
    "contact": ("Contact the hospital", "Use the non-urgent contact form to send an administrative inquiry to the local demonstration administrator."),
}


class Command(BaseCommand):
    help = "Seed 100 demonstration departments and 624 fictional physicians. Existing editorial content is preserved."

    @transaction.atomic
    def handle(self, *args, **options):
        hospital, _ = m.Hospital.objects.get_or_create(name="CareBridge Hospital")
        names = ["Central Medical Campus", "North Specialist Centre", "Riverside Medical Campus"]
        locations = [m.HospitalLocation.objects.get_or_create(name=name, defaults={
            "hospital": hospital, "address": f"Demo campus {i+1}, fictional hospital district"})[0]
            for i, name in enumerate(names)]
        m.SiteSetting.objects.get_or_create(pk=1)
        today = timezone.localdate()
        zone = timezone.get_current_timezone()
        doctor_number = 0
        slots = []
        available = []
        links = []
        for group_index, (group, names) in enumerate(GROUPS.items()):
            clinical = group_index < 10
            for idx, name in enumerate(names.split("|")):
                location = locations[(group_index+idx) % len(locations)]
                department, _ = m.Department.objects.get_or_create(name=name, defaults={
                    "group": group, "location": location,
                    "overview": f"{name} is part of the {group.lower()} service line at {location.name}.",
                    "services": "Specialist consultations and follow-up appointments" if clinical else "Hospital service coordination and administrative support"})
                if not clinical:
                    continue
                specialty, _ = m.Specialty.objects.get_or_create(name=name)
                for _ in range(8):
                    n = doctor_number
                    doctor_number += 1
                    doctor_name = f"Dr. {FIRST[n % 24]} {LAST[(n // 24 + n) % 26]}"
                    doctor, _ = m.Doctor.objects.get_or_create(name=doctor_name, defaults={
                        "department": department, "location": department.location,
                        "qualifications": "Fictional specialist credentials (demonstration)",
                        "biography": f"Fictional consultant in {name.lower()} at {location.name}.",
                        "language": ["English", "English, Urdu", "English, Arabic", "English, French"][n % 4]})
                    links.append(m.DoctorSpecialty(doctor=doctor, specialty=specialty))
                    begin = time(9 + n % 7, (n % 2) * 30)
                    end = time(9 + n % 7 + (1 if begin.minute == 30 else 0), 0 if begin.minute else 30)
                    for weekday in (n % 5, (n + 2) % 5):
                        available.append(m.DoctorAvailability(doctor=doctor, weekday=weekday, start=begin, end=end))
                    for offset in range(1,15):
                        day = today + timedelta(days=offset)
                        if day.weekday() in (n % 5, (n + 2) % 5):
                            start = timezone.make_aware(datetime.combine(day, begin), zone)
                            slots.append(m.AppointmentSlot(doctor=doctor, location=doctor.location, start=start, end=start+timedelta(minutes=30)))
        for model, objects in [(m.DoctorSpecialty, links), (m.DoctorAvailability, available), (m.AppointmentSlot, slots)]:
            model.objects.bulk_create(objects, batch_size=500, ignore_conflicts=True)
        for slug, (title, body) in PAGES.items():
            m.Page.objects.get_or_create(slug=slug, defaults={"title":title,"body":body})
        for slug, title, body in [
            ("prepare-for-your-visit", "Preparing for a specialist appointment", "Confirm the campus, physician and time in your dashboard before the visit. Please use only synthetic data in this demonstration."),
            ("booking-reference", "Using your appointment reference", "Your reference identifies your request. Sign in to see the current status and available changes."),
            ("department-directory", "Finding the right department", "Browse the specialty directory or search by service line, then open a physician profile to see available times."),
        ]:
            m.Article.objects.get_or_create(slug=slug, defaults={"title":title,"body":body})
        from pharmacy_ops.models import Store
        for campus in locations:
            for kind, label in Store.Kind.choices:
                if kind == Store.Kind.DEPARTMENT:
                    department = m.Department.objects.filter(location=campus).order_by("pk").first()
                    if department is None:
                        continue
                    Store.objects.get_or_create(campus=campus, name=f"{department.name} dispensary",
                                                defaults={"kind": kind, "department": department})
                elif kind == Store.Kind.CENTRAL:
                    Store.objects.get_or_create(campus=campus, kind=kind, defaults={"name":label})
                else:
                    Store.objects.get_or_create(campus=campus, name=label, defaults={"kind":kind})
        for code, name, unit in [
            ("DEMO-T01", "Demonstration tablet A", "tablet"),
            ("DEMO-C02", "Demonstration capsule B", "capsule"),
            ("DEMO-U03", "Demonstration unit pack C", "pack"),
        ]:
            medicine, _ = m.Medicine.objects.get_or_create(code=code, defaults={"name": name, "unit": unit})
            # Fill missing metadata only for the original synthetic catalog entries.
            if medicine.name == name:
                m.Medicine.objects.filter(pk=medicine.pk, form="").update(form=unit)
                demo_barcode = f"CB-{code}"
                if not m.Medicine.objects.filter(barcode=demo_barcode).exists():
                    m.Medicine.objects.filter(pk=medicine.pk, barcode="").update(barcode=demo_barcode)
            for campus in locations:
                for batch, days, quantity in [("A", 60, 20), ("B", 365, 80)]:
                    lot, created = m.PharmacyLot.objects.get_or_create(
                        location=campus, store=None, medicine=medicine, lot=f"{code}-{batch}",
                        defaults={"expiry": today + timedelta(days=days), "balance": quantity})
                    if created:
                        m.PharmacyEvent.objects.create(lot=lot, kind="Opening", delta=quantity)
        self.stdout.write(f"Directory includes {m.Department.objects.count()} departments and {m.Doctor.objects.count()} doctors.")

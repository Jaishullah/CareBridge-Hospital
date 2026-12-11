from io import BytesIO
from xml.sax.saxutils import escape

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from reportlab.graphics.barcode.code128 import Code128
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.throttling import UserRateThrottle
from rest_framework.permissions import IsAuthenticated

from .catalog_api import audit
from .models import LabSpecimen
from .permissions import require, visible_items, visible_reports


class LaboratoryDownloadThrottle(UserRateThrottle):
    scope = "lab_document"
    rate = "120/minute"


def private_pdf(content, filename, inline):
    response = HttpResponse(content, content_type='application/pdf')
    disposition = 'inline' if inline else 'attachment'
    response['Content-Disposition'] = f'{disposition}; filename="{filename}"'
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


def render_report(report):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, title='CareBridge laboratory report',
                            leftMargin=20*mm, rightMargin=20*mm)
    styles = getSampleStyleSheet()
    elements = [Paragraph('Laboratory report', styles['Title'])]
    snap = dict(report.snapshot)
    snap.update(report_reference=str(report.reference), version=report.version,
                approved_at=report.approved_at.isoformat(),
                released_at=report.released_at.isoformat() if report.released_at else 'Awaiting release')
    for title, keys in (
        ('Report details', ('hospital','campus','department','report_reference','version','reference','approved_at','released_at')),
        ('Patient and order', ('patient_name','patient','doctor_name','doctor','name','code')),
        ('Specimen', ('specimen_type','accession','collected_at')),
        ('Reviewed result', ('value','unit','flag','reference_interval','basis','method','comment')),
        ('Authorization', ('reviewer','amendment_reason')),
    ):
        elements.append(Paragraph(title, styles['Heading2']))
        for key in keys:
            value = snap.get(key)
            if value is None or value == '':
                continue
            value = escape(''.join(c for c in str(value) if c >= ' ' or c in '\n\t')).replace('\n','<br/>')
            caption = {'reference':'Order reference','basis':'Interpretation basis'}.get(key,key.replace('_',' ').capitalize())
            elements.extend((Paragraph(f'<b>{caption}</b> &nbsp; {value}', styles['BodyText']), Spacer(1,2)))
    def footer(canvas, document):
        canvas.setFillColor(colors.HexColor('#335459'))
        canvas.drawString(20*mm, 12*mm, f'CareBridge Hospital | Laboratory | Page {document.page}')
    doc.build(elements, onFirstPage=footer, onLaterPages=footer)
    return out.getvalue()


@extend_schema(responses={(200, "application/pdf"):OpenApiTypes.BINARY})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@throttle_classes([LaboratoryDownloadThrottle])
def report_file(request, reference):
    report = get_object_or_404(visible_reports(request.user).select_related('item__order'), reference=reference)
    data = render_report(report)
    audit(request.user, 'report.download', report, report.item.order.campus_id)
    return private_pdf(data, f'lab-report-{reference}.pdf', request.query_params.get('inline') == '1')


@extend_schema(responses={(200, "application/pdf"):OpenApiTypes.BINARY})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@throttle_classes([LaboratoryDownloadThrottle])
def specimen_label(request, accession):
    require(request.user, ('lab_collector','lab_tech','lab_supervisor'))
    specimen = get_object_or_404(LabSpecimen.objects.filter(item__in=visible_items(request.user)), accession=accession)
    value = str(specimen.accession)
    barcode = Code128(value, barWidth=0.8, barHeight=35, quiet=True)
    width = barcode.width + 24
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=(width,100))
    canvas.setTitle('CareBridge specimen label')
    canvas.drawString(12,82,'CareBridge Hospital | Specimen accession')
    barcode.drawOn(canvas,12,33)
    canvas.setFont('Courier',10)
    canvas.drawCentredString(width/2,15,value)
    canvas.save()
    audit(request.user,'specimen.label',specimen,specimen.campus_id)
    return private_pdf(buffer.getvalue(),f'accession-{value}.pdf', request.query_params.get('inline') == '1')

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import generics, serializers
from rest_framework.response import Response

from care.services import Conflict
from .catalog_api import QC_READERS, audit, selected_campus
from .catalog_models import LabEquipment
from .models import EquipmentReview, QualityIncident
from .permissions import require, SUPERVISOR
from .views import Private


class IncidentData(serializers.ModelSerializer):
    status = serializers.SerializerMethodField()

    def get_status(self, obj) -> str:
        return "reviewed" if obj.reviewed_at else "open"

    class Meta:
        model = QualityIncident
        fields = ("id","campus","recorded_by","description","created","reviewed_by",
                  "reviewed_at","corrective_action","status")
        read_only_fields = ("id","campus","recorded_by","created","reviewed_by","reviewed_at","corrective_action")


class Incidents(Private, generics.ListCreateAPIView):
    serializer_class = IncidentData
    queryset = QualityIncident.objects.all()

    def get_queryset(self):
        user = self.request.user
        require(user, QC_READERS)
        return self.queryset.filter(campus_id=user.location_id)

    @transaction.atomic
    def perform_create(self, serializer):
        user = self.request.user
        require(user, QC_READERS)
        record = serializer.save(recorded_by=user,campus_id=user.location_id)
        audit(user,"quality_incident_opened",record,user.location_id)


class LaboratoryIncidentReviewInput(serializers.Serializer):
    corrective_action = serializers.CharField(max_length=1000)


class IncidentReview(Private, generics.GenericAPIView):
    serializer_class = LaboratoryIncidentReviewInput
    queryset = QualityIncident.objects.all()

    @extend_schema(responses=IncidentData)
    @transaction.atomic
    def post(self, request, pk):
        require(request.user,(SUPERVISOR,))
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        row = get_object_or_404(self.queryset.select_for_update(),pk=pk,campus_id=request.user.location_id)
        if row.reviewed_at:
            raise Conflict("This incident has already been reviewed.")
        row.corrective_action = data.validated_data["corrective_action"]
        row.reviewed_by = request.user
        row.reviewed_at = timezone.now()
        row.save(update_fields=["reviewed_by","reviewed_at","corrective_action"])
        audit(request.user,"quality_incident_reviewed",row,row.campus_id)
        return Response(IncidentData(row).data)


class EquipmentReviewData(serializers.ModelSerializer):
    class Meta:
        model = EquipmentReview
        fields = ("id","equipment","actor","recorded","maintenance_note","calibration_status")


class EquipmentHistory(Private, generics.ListAPIView):
    serializer_class = EquipmentReviewData
    queryset = EquipmentReview.objects.all()

    def get_queryset(self):
        require(self.request.user, (*QC_READERS, "admin", "system_admin"))
        campus = selected_campus(self.request, scoped=True)
        equipment = LabEquipment.objects.all()
        if campus:
            equipment = equipment.filter(campus_id=campus)
        return self.queryset.filter(equipment=get_object_or_404(equipment, pk=self.kwargs["pk"]))

from django.conf import settings
from django.db import transaction
from rest_framework import filters, mixins, serializers, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated, SAFE_METHODS

from care.models import AuditEvent, HospitalLocation
from .catalog_models import LabCategory, LabEquipment, LabPanel, LabQualityControl, LabTest

MANAGERS = ('lab_supervisor', 'admin')
QC_READERS = ('lab_tech', 'lab_reviewer', 'lab_supervisor')


def integer_param(raw, name):
    try:
        value = int(raw)
        if not 0 < value < 2**63:
            raise ValueError
    except (TypeError, ValueError, OverflowError):
        raise ValidationError({name: 'Enter a positive record ID.'})
    return value


def selected_campus(request, *, scoped):
    user = request.user
    current = getattr(user, 'location_id', None)
    provided = request.query_params.get('campus')
    requested = integer_param(provided, 'campus') if provided else None
    if scoped and getattr(user, 'effective_role', None) != 'system_admin':
        if not current or (requested and current != requested):
            raise PermissionDenied('This campus is outside your assignment.')
        return current
    return requested


def audit(user, action, instance, campus):
    AuditEvent.objects.create(actor=user, location_id=campus, action=f'lab.{action}',
                              object_type=instance._meta.model_name, object_id=str(instance.pk))


class CategoryData(serializers.ModelSerializer):
    class Meta:
        model = LabCategory
        fields = ('id','name')


class TestData(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    campus_name = serializers.CharField(source='campus.name', read_only=True)
    choices = serializers.ListField(child=serializers.CharField(max_length=150), max_length=60, required=False)

    class Meta:
        model = LabTest
        fields = ('id','campus','campus_name','department','category','category_name','code','name',
                  'description','requires_specimen','specimen_type','collection_requirements','result_type',
                  'choices','unit','method','reference_interval','interval_source','turnaround_minutes',
                  'active','requires_qc','permits_critical','qc_valid_minutes','critical_ack_minutes')
        extra_kwargs = {k:{'min_value':1,'max_value':525600} for k in ('turnaround_minutes','qc_valid_minutes','critical_ack_minutes')}

    def validate(self, data):
        for key in ("qc_valid_minutes", "critical_ack_minutes"):
            if (
                data.get(key) is not None
                and data[key] != getattr(self.instance, key, None)
                and not settings.LABORATORY_DEMO_POLICY_WINDOWS
            ):
                raise ValidationError({key: "Configure policy windows only in an approved synthetic environment."})

        def field(k, default=None):
            return data.get(k, getattr(self.instance, k, default))
        campus = field('campus')
        department = field('department')
        if department and department.location_id != campus.pk:
            raise serializers.ValidationError({'department':'Choose a department at the performing campus.'})
        if field('requires_specimen',True) and not field('specimen_type','').strip():
            raise serializers.ValidationError({'specimen_type':'Specify the required specimen type.'})
        choices = field('choices',[])
        if field('result_type', 'text') == 'categorical' and not choices:
            raise serializers.ValidationError({'choices':'Provide the authorized result choices.'})
        if len(set(choices)) != len(choices):
            raise serializers.ValidationError({'choices':'Enter each choice once.'})
        if field('reference_interval','') and not field('interval_source','').strip():
            raise serializers.ValidationError({'interval_source':'Document the approved interval source and version.'})
        return data


class PanelData(serializers.ModelSerializer):
    campus_name = serializers.CharField(source='campus.name', read_only=True)
    class Meta:
        model = LabPanel
        fields = ('id','campus','campus_name','code','name','active','tests')

    def validate(self, data):
        campus = data.get('campus') or self.instance.campus
        tests = data.get('tests')
        if tests is not None and (not tests or len(tests)>50 or any(t.campus_id != campus.pk for t in tests)):
            raise serializers.ValidationError({'tests':'Select 1–50 tests at the panel campus.'})
        return data


class EquipmentData(serializers.ModelSerializer):
    campus_name = serializers.CharField(source='campus.name', read_only=True)
    class Meta:
        model = LabEquipment
        fields = ('id','campus','campus_name','name','code','maintenance_note','calibration_status')


class QCData(serializers.ModelSerializer):
    test_name = serializers.CharField(source='test.name', read_only=True)
    campus_name = serializers.CharField(source='campus.name', read_only=True)
    actor_name = serializers.CharField(source='actor.username', read_only=True)
    class Meta:
        model = LabQualityControl
        fields = ('id','campus','campus_name','test','test_name','equipment','actor','actor_name',
                  'status','note','corrective_action','created')
        read_only_fields = ('campus','actor','created')


class CatalogView(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                  mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = (AllowAny,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ('name','code')
    ordering_fields = ('name','code','id')
    ordering = ('name','id')
    http_method_names = ['get','post','patch','head','options']

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in SAFE_METHODS:
            role = getattr(request.user, 'effective_role', '')
            if role != 'system_admin' and (role not in MANAGERS or not request.user.location_id):
                raise PermissionDenied('Laboratory configuration permission is required.')

    def get_queryset(self):
        qs = super().get_queryset()
        if getattr(self, 'swagger_fake_view', False):
            return qs.none()
        if self.queryset.model == LabCategory:
            return qs
        is_write = self.request.method not in SAFE_METHODS
        include_inactive = self.request.query_params.get('include_inactive') == 'true'
        role = getattr(self.request.user, 'effective_role', '')
        manage_scope = is_write or self.queryset.model == LabEquipment or (include_inactive and role in (*MANAGERS, 'system_admin'))
        campus = selected_campus(self.request, scoped=manage_scope)
        if campus:
            qs = qs.filter(campus_id=campus)
        if self.queryset.model != LabEquipment and not manage_scope:
            qs = qs.filter(active=True)
            if self.queryset.model == LabPanel:
                qs = qs.exclude(tests__active=False)
        category = self.request.query_params.get('category')
        if category and self.queryset.model == LabTest:
            qs = qs.filter(category_id=integer_param(category,'category'))
        return qs

    def write(self, serializer, existing=None):
        user = self.request.user
        if self.queryset.model == LabCategory:
            if user.effective_role != 'system_admin':
                raise PermissionDenied('Category changes require system administration.')
            campus = None
        else:
            campus = serializer.validated_data.get('campus', getattr(existing,'campus',None)).pk
            if existing and existing.campus_id != campus:
                raise ValidationError({'campus':'Create a new catalog entry to change campus.'})
            if user.effective_role != 'system_admin' and user.location_id != campus:
                raise PermissionDenied('This campus is outside your assignment.')
        result = serializer.save()
        audit(user,'configuration',result,campus)

    @transaction.atomic
    def perform_create(self, serializer):
        self.write(serializer)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        original = self.get_object()
        current = type(original).objects.select_for_update().get(pk=original.pk)
        data = self.get_serializer(current, data=request.data, partial=kwargs.get('partial',False))
        data.is_valid(raise_exception=True)
        self.write(data,current)
        from rest_framework.response import Response
        return Response(data.data)


class Tests(CatalogView):
    serializer_class = TestData
    queryset = LabTest.objects.select_related('category','campus','department')


class Panels(CatalogView):
    serializer_class = PanelData
    queryset = LabPanel.objects.select_related('campus').prefetch_related('tests')


class Categories(CatalogView):
    serializer_class = CategoryData
    queryset = LabCategory.objects.all()
    search_fields = ('name',)
    ordering_fields = ('name','id')


class Locations(viewsets.ReadOnlyModelViewSet):
    permission_classes = (AllowAny,)
    queryset = HospitalLocation.objects.filter(labtest__active=True).distinct().order_by('name')
    class LocationData(serializers.ModelSerializer):
        class Meta:
            model = HospitalLocation
            fields = ('id','name','address')
    serializer_class = LocationData


class Equipment(CatalogView):
    permission_classes = (IsAuthenticated,)
    serializer_class = EquipmentData
    queryset = LabEquipment.objects.select_related('campus')

    def write(self, serializer, existing=None):
        previous = (existing.maintenance_note, existing.calibration_status) if existing else None
        super().write(serializer, existing)
        equipment = serializer.instance
        current = (equipment.maintenance_note, equipment.calibration_status)
        if current != previous:
            from .models import EquipmentReview
            EquipmentReview.objects.create(equipment=equipment, actor=self.request.user,
                                          maintenance_note=equipment.maintenance_note,
                                          calibration_status=equipment.calibration_status)

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.user.effective_role not in (*QC_READERS,'admin','system_admin'):
            raise PermissionDenied('Laboratory equipment access is required.')


class QualityControl(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = QCData
    queryset = LabQualityControl.objects.select_related('test','campus','actor')
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        if getattr(self,'swagger_fake_view',False):
            return self.queryset.none()
        user = self.request.user
        if user.effective_role not in QC_READERS:
            raise PermissionDenied('Laboratory quality access is required.')
        qs = self.queryset.filter(campus_id=selected_campus(self.request, scoped=True))
        if value := self.request.query_params.get('test'):
            qs = qs.filter(test_id=integer_param(value,'test'))
        return qs

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        if request.user.effective_role != 'lab_supervisor' or not request.user.location_id:
            raise PermissionDenied('A campus laboratory supervisor must record quality control.')
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = self.request.user
        test = LabTest.objects.select_for_update().filter(pk=serializer.validated_data['test'].pk, campus_id=user.location_id).first()
        if not test:
            raise PermissionDenied('Choose a test at your assigned campus.')
        equipment = serializer.validated_data.get('equipment')
        if equipment and equipment.campus_id != user.location_id:
            raise ValidationError({'equipment':'Choose equipment at the performing campus.'})
        record = serializer.save(campus_id=user.location_id, actor=user)
        audit(user,'quality_recorded',record,user.location_id)

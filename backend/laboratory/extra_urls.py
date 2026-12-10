from django.urls import path
from rest_framework.routers import SimpleRouter
from . import catalog_api as catalog
from .analytics import analytics, operational_report
from .print_views import report_file, specimen_label

router = SimpleRouter()
for route, handler in [('tests',catalog.Tests), ('categories',catalog.Categories), ('panels',catalog.Panels),
                       ('locations',catalog.Locations), ('equipment',catalog.Equipment),
                       ('quality-control',catalog.QualityControl)]:
    router.register(route, handler, basename='lab-'+route)
urlpatterns = [
    path('reports/<uuid:reference>/download/', report_file),
    path('specimens/<uuid:accession>/label/', specimen_label),
    path('analytics/', analytics), path('dashboard/', analytics),
    path('operational-reports/', operational_report),
] + router.urls

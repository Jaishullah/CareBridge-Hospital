from django.urls import path
from .views import Workspace, Records, Command, ReportPDF, ReportFHIR
from .archive import Images, Preview

urlpatterns=[
    path("orders/<int:pk>/images/",Images.as_view()),
    path("orders/<int:pk>/images/<str:series>/<str:instance>/",Preview.as_view()),
    path("workspace/",Workspace.as_view()),
    path("reports/<int:pk>/pdf/",ReportPDF.as_view()),
    path("reports/<int:pk>/fhir/",ReportFHIR.as_view()),
    path("actions/<slug:name>/",Command.as_view()),
    path("<slug:resource>/",Records.as_view()),
]

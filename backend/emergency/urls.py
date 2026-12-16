from django.urls import path
from . import views, inputs

urlpatterns = [
    path("workspace/", views.Workspace.as_view()),
    path("units/<int:unit>/board/", views.Board.as_view()),
    path("units/<int:unit>/visits/<uuid:pk>/", views.Detail.as_view()),
    path("units/<int:unit>/visits/<uuid:pk>/resuscitation/", views.ResuscitationTimeline.as_view()),
    path("units/<int:unit>/visits/<uuid:pk>/safeguarding/", views.SafeguardingDocumentation.as_view()),
    path("units/<int:unit>/result-followups/<uuid:pk>/", views.DiagnosticFollowUp.as_view()),
    path("units/<int:unit>/inbox/", views.Inbox.as_view()),
    path("units/<int:unit>/report/", views.Report.as_view()),
    path("units/<int:unit>/campus-comparison/", views.CampusComparison.as_view()),
    path("units/<int:unit>/<slug:resource>/", views.Directory.as_view()),
] + [
    path("actions/" + action + "/", views.command_view(action))
    for action in inputs.SCHEMAS
]

from django.urls import path
from . import intake, nursing, referrals, workflows
from .timeline import Timeline
from .views import Action, Chart, Start

urlpatterns = [
    path("referrals/", referrals.Inbox.as_view()),
    path("referrals/recipients/", referrals.Candidates.as_view()),
    path("referrals/<uuid:order_id>/respond/", referrals.Respond.as_view()),
    path("appointments/<int:pk>/start/", Start.as_view()),
    path("nursing/", nursing.Worklist.as_view()),
    path("nursing/<int:assignment_id>/record/", nursing.Record.as_view()),
    path("intake/", intake.VisitRequests.as_view()),
    path("intake/doctors/", intake.AvailableDoctors.as_view()),
    path("intake/<int:request_id>/decision/", intake.Decide.as_view()),
]

for prefix in ("appointments/<int:pk>/", "encounters/<uuid:pk>/"):
    urlpatterns += [
        path(prefix, Chart.as_view()),
        path(prefix + "entries/<int:entry_id>/withdraw/", workflows.WithdrawEntry.as_view()),
        path(prefix + "timeline/", Timeline.as_view()),
        path(prefix + "orders/", workflows.Orders.as_view()),
        path(prefix + "orders/<uuid:order_id>/transition/", workflows.OrderTransition.as_view()),
        path(prefix + "medication-reviews/", workflows.Reconcile.as_view()),
        path(prefix + "documents/", workflows.Documents.as_view()),
        path(prefix + "documents/<int:doc_id>/download/", workflows.Download.as_view()),
        path(prefix + "available-nurses/", nursing.AvailableNurses.as_view()),
        path(prefix + "nursing/", nursing.Assign.as_view()),
        path(prefix + "nursing/<int:assignment_id>/revoke/", nursing.Revoke.as_view()),
        *[
            path(prefix + action + "/", Action.as_view(), {"action": action})
            for action in ("entries", "sign", "consent", "export")
        ],
    ]

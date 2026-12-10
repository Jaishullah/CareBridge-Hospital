from django.urls import include, path
from . import views

urlpatterns = [
    path("orders/",views.Orders.as_view()),
    path("orders/<int:pk>/",views.OrderDetail.as_view()),
    path("orders/<int:pk>/cancel/",views.Cancel.as_view()),
    path("worklist/",views.Worklist.as_view()),
    path("items/<int:pk>/<str:action>/",views.ItemAction.as_view()),
    path("reports/",views.Reports.as_view()),
    path("reports/<int:pk>/",views.ReportDetail.as_view()),
    path("critical-events/",views.CriticalList.as_view()),
    path("critical-events/<int:pk>/history/",views.CommunicationHistory.as_view()),
    path("critical-events/<int:pk>/<str:action>/",views.CriticalAction.as_view()),
    path("",include("laboratory.extra_urls")),
]

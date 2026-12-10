from django.urls import path
from .views import Trend,Chart,Command,Records,Workspace
urlpatterns=[path("chart/<int:placement>/trend/",Trend.as_view()),path("workspace/",Workspace.as_view()),path("chart/<int:placement>/",Chart.as_view()),
             path("actions/<slug:name>/",Command.as_view()),path("<slug:resource>/",Records.as_view())]

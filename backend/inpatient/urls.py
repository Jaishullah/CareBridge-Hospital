from django.urls import path
from .views import Records,Action,Workspace
urlpatterns=[path("workspace/",Workspace.as_view()),path("actions/<slug:action>/",Action.as_view()),path("<slug:resource>/",Records.as_view())]

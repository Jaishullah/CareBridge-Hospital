from django.urls import path
from .views import ConfirmAction, EmailAction

urlpatterns = [
    path("password-reset/", EmailAction.as_view()),
    path("password-reset/confirm/", ConfirmAction.as_view()),
    path("verify/resend/", EmailAction.as_view(action="resend")),
    path("verify/", ConfirmAction.as_view(action="verify")),
]

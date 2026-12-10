from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import SimpleRouter
from care import accounts, views

from care import pharmacy
from care.pharmacy_reports import PharmacyDashboard, PharmacyReport
router = SimpleRouter()
for name, view in [
    ("pharmacy/formulary", pharmacy.Formulary), ("pharmacy/stock", pharmacy.Stock),
    ("pharmacy/orders", pharmacy.Orders), ("pharmacy/ledger", pharmacy.Ledger),
    ("doctors", views.Doctors), ("departments", views.Departments), ("locations", views.Locations),
    ("pages", views.Pages), ("articles", views.Articles), ("slots", views.Slots),
    ("appointments", views.Appointments), ("notifications", views.Notifications),
    ("inquiries", views.Inquiries), ("admin/audit", views.Audit), ("admin/users", views.Users),
]:
    router.register(name, view, basename=name.replace("/", "-"))

api = [
    path("laboratory/", include("laboratory.urls")),
    path("emergency/", include("emergency.urls")),
    path("radiology/", include("radiology.urls")),
    path("inpatient/", include("inpatient.urls")),
    path("nursing/", include("nursing.urls")),
    path("ehr/", include("ehr.urls")),
    path("pharmacy/dashboard/", PharmacyDashboard.as_view()),
    path("pharmacy/reports/<slug:report>/", PharmacyReport.as_view()),
    path("pharmacy/", include("pharmacy_ops.urls")),
    path("auth/me/", accounts.Me.as_view()), path("auth/login/", accounts.Login.as_view()),
    path("auth/register/", accounts.Register.as_view()), path("auth/logout/", accounts.Logout.as_view()),
    path("auth/profile/", accounts.Profile.as_view()), path("auth/password/", accounts.Password.as_view()),
    path("auth/", include("identity.urls")), path("health/", views.Health.as_view()),
    path("admin/stats/", views.Stats.as_view()), path("settings/", views.Settings.as_view()),
    path("schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="api-schema")),
    path("", include(router.urls)),
]
urlpatterns = [path("admin/", admin.site.urls), path("api/v1/", include(api))]

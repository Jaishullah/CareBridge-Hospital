from rest_framework.routers import SimpleRouter
from . import views

router = SimpleRouter()
for name, endpoint in [
    ("stores", views.Stores), ("suppliers", views.Suppliers),
    ("purchases", views.Purchases), ("transfers", views.Transfers),
]:
    router.register(name, endpoint, basename="pharmacy-" + name)
urlpatterns = router.urls

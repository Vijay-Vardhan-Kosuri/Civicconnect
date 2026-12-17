from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MunicipalityViewSet, WardViewSet, ZoneViewSet

router = DefaultRouter()
router.register("municipalities", MunicipalityViewSet, basename="municipalities")
router.register("zones", ZoneViewSet, basename="zones")
router.register("wards", WardViewSet, basename="wards")

urlpatterns = [
    path("", include(router.urls)),
]

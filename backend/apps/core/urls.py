from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import HealthCheckView, SystemSettingViewSet

router = DefaultRouter()
router.register("settings", SystemSettingViewSet, basename="system-settings")

urlpatterns = [
    path("", HealthCheckView.as_view(), name="health-check"),
    path("", include(router.urls)),
]

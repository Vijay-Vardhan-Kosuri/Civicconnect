from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ComplaintAssignmentViewSet

router = DefaultRouter()
router.register("", ComplaintAssignmentViewSet, basename="assignments")

urlpatterns = [
    path("", include(router.urls)),
]

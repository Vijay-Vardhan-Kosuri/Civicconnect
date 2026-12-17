from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FieldOfficerTasksView,
    FieldProgressCreateView,
    FieldResolutionSubmitView,
    ResolutionSubmissionViewSet,
)

router = DefaultRouter()
router.register("resolutions", ResolutionSubmissionViewSet, basename="resolutions")

urlpatterns = [
    path("tasks/", FieldOfficerTasksView.as_view(), name="field-tasks"),
    path("<int:complaint_id>/progress/", FieldProgressCreateView.as_view(), name="field-progress"),
    path(
        "<int:complaint_id>/resolution/",
        FieldResolutionSubmitView.as_view(),
        name="field-resolution",
    ),
    path("", include(router.urls)),
]

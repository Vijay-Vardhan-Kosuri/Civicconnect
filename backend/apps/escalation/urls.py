from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EscalationEventViewSet,
    EscalationRuleViewSet,
    RunSLACheckView,
    SLAPolicyViewSet,
)

router = DefaultRouter()
router.register("policies", SLAPolicyViewSet, basename="sla-policies")
router.register("rules", EscalationRuleViewSet, basename="escalation-rules")
router.register("events", EscalationEventViewSet, basename="escalation-events")

urlpatterns = [
    path("run-sla-check/", RunSLACheckView.as_view(), name="run-sla-check"),
    path("", include(router.urls)),
]

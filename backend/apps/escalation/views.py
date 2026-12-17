from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import RoleCode
from apps.accounts.permissions import (
    IsDepartmentAdminOrAbove,
    IsMunicipalAdminOrAbove,
    IsSuperAdmin,
)

from .models import EscalationEvent, EscalationRule, SLAPolicy
from .serializers import EscalationEventSerializer, EscalationRuleSerializer, SLAPolicySerializer
from .services import process_overdue_complaints


class SLAPolicyViewSet(viewsets.ModelViewSet):
    queryset = SLAPolicy.objects.select_related("category")
    serializer_class = SLAPolicySerializer
    filterset_fields = ["priority", "category", "is_active", "target_type"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [IsAuthenticated()]
        return [IsSuperAdmin()]


class EscalationRuleViewSet(viewsets.ModelViewSet):
    queryset = EscalationRule.objects.all()
    serializer_class = EscalationRuleSerializer

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [IsAuthenticated()]
        return [IsSuperAdmin()]


class EscalationEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EscalationEventSerializer
    permission_classes = [IsDepartmentAdminOrAbove]
    filterset_fields = ["escalation_level", "is_automatic", "acknowledged"]

    def get_queryset(self):
        user = self.request.user
        qs = EscalationEvent.objects.select_related("complaint", "triggered_by", "rule")
        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality=user.municipality)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(complaint__department=user.department)
        return qs.none()

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        event = self.get_object()
        event.acknowledged = True
        event.acknowledged_by = request.user
        event.acknowledged_at = timezone.now()
        event.save(
            update_fields=["acknowledged", "acknowledged_by", "acknowledged_at", "updated_at"]
        )
        return Response(EscalationEventSerializer(event).data)


class RunSLACheckView(APIView):
    """Triggers an on-demand SLA overdue check and escalation sweep."""

    permission_classes = [IsMunicipalAdminOrAbove]

    def post(self, request):
        count = process_overdue_complaints()
        return Response({"escalated_count": count}, status=status.HTTP_200_OK)

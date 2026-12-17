from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import RoleCode, User
from apps.accounts.permissions import IsMunicipalAdminOrAbove
from apps.accounts.serializers import UserSummarySerializer
from apps.audit.services import record_audit_log

from .models import Department
from .serializers import DepartmentSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    """CRUD and statistics for municipal departments."""

    serializer_class = DepartmentSerializer
    filterset_fields = ["municipality", "is_active"]
    search_fields = ["name", "code", "description"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "deactivate"):
            return [IsMunicipalAdminOrAbove()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = Department.objects.select_related("municipality", "head_admin").annotate(
            total_complaints=Count("complaints", distinct=True),
            open_complaints=Count(
                "complaints",
                filter=~Q(complaints__status__in=["RESOLVED", "CLOSED", "REJECTED"]),
                distinct=True,
            ),
            resolved_complaints=Count(
                "complaints",
                filter=Q(complaints__status__in=["RESOLVED", "CLOSED"]),
                distinct=True,
            ),
        )
        user = self.request.user
        if user.has_role(RoleCode.MUNICIPAL_ADMIN) and user.municipality_id:
            return qs.filter(municipality_id=user.municipality_id)
        return qs

    def perform_create(self, serializer):
        dept = serializer.save()
        record_audit_log(
            action="ADMIN_ACTION",
            entity_type="Department",
            entity_id=dept.id,
            user=self.request.user,
            description=f"Created department {dept.name}",
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        dept = self.get_object()
        dept.is_active = False
        dept.save(update_fields=["is_active", "updated_at"])
        record_audit_log(
            action="ADMIN_ACTION",
            entity_type="Department",
            entity_id=dept.id,
            user=request.user,
            description=f"Deactivated department {dept.name}",
            request=request,
        )
        return Response({"detail": "Department deactivated."}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"])
    def officers(self, request, pk=None):
        """List active field officers belonging to this department with workload counts."""
        dept = self.get_object()
        officers = (
            User.objects.filter(
                department=dept,
                role__code=RoleCode.FIELD_OFFICER,
                is_active=True,
            )
            .annotate(
                active_assignments=Count(
                    "officer_assignments",
                    filter=Q(officer_assignments__status="ACTIVE"),
                )
            )
            .order_by("full_name")
        )
        data = []
        for officer in officers:
            item = UserSummarySerializer(officer).data
            item["active_assignments"] = officer.active_assignments
            data.append(item)
        return Response(data)

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import RoleCode
from apps.accounts.permissions import IsDepartmentAdminOrAbove
from apps.audit.services import record_audit_log
from apps.complaints.models import ComplaintStatus
from apps.complaints.services import transition_complaint_status
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification

from .models import AssignmentHistory, ComplaintAssignment
from .serializers import AssignmentHistorySerializer, ComplaintAssignmentSerializer


class ComplaintAssignmentViewSet(viewsets.ModelViewSet):
    """Manage complaint assignments and reassignments to field officers."""

    serializer_class = ComplaintAssignmentSerializer
    filterset_fields = ["complaint", "department", "field_officer", "status"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "reassign"):
            return [IsDepartmentAdminOrAbove()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = ComplaintAssignment.objects.select_related(
            "complaint", "department", "field_officer", "assigned_by"
        )
        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(department_id=user.department_id)
        if user.has_role(RoleCode.FIELD_OFFICER):
            return qs.filter(field_officer=user)
        return qs.filter(complaint__citizen=user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        complaint = serializer.validated_data["complaint"]
        department = serializer.validated_data["department"]
        field_officer = serializer.validated_data.get("field_officer")
        comments = serializer.validated_data.get("comments", "")

        if (
            request.user.has_role(RoleCode.DEPARTMENT_ADMIN)
            and not request.user.has_role(RoleCode.SUPER_ADMIN, RoleCode.MUNICIPAL_ADMIN)
            and department.id != request.user.department_id
        ):
            return Response(
                {"detail": "You can only assign complaints within your own department."},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():
            prev_dept = complaint.department
            prev_officer = complaint.assigned_officer
            ComplaintAssignment.objects.filter(complaint=complaint, status="ACTIVE").update(
                status="REASSIGNED"
            )

            assignment = ComplaintAssignment.objects.create(
                complaint=complaint,
                department=department,
                field_officer=field_officer,
                assigned_by=request.user,
                status="ACTIVE",
                comments=comments,
                due_at=complaint.expected_resolution_at,
            )

            complaint.department = department
            complaint.assigned_officer = field_officer
            complaint.save(update_fields=["department", "assigned_officer", "updated_at"])

            AssignmentHistory.objects.create(
                complaint=complaint,
                previous_department=prev_dept,
                new_department=department,
                previous_officer=prev_officer,
                new_officer=field_officer,
                changed_by=request.user,
                reason=comments,
            )

        if complaint.can_transition_to(ComplaintStatus.ASSIGNED):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.ASSIGNED,
                actor=request.user,
                notes=f"Assigned to {field_officer.full_name if field_officer else department.name}. {comments}".strip(),
                request=request,
            )

        record_audit_log(
            action="COMPLAINT_ASSIGNED",
            entity_type="Complaint",
            entity_id=complaint.id,
            user=request.user,
            description=f"Assigned {complaint.reference_number} to {field_officer.email if field_officer else department.name}",
            request=request,
        )

        if field_officer:
            event = (
                NotificationEventType.OFFICER_REASSIGNED
                if prev_officer and prev_officer != field_officer
                else NotificationEventType.COMPLAINT_ASSIGNED
            )
            send_notification(
                recipient=field_officer,
                complaint=complaint,
                event_type=event,
                title=f"New Assignment: {complaint.reference_number}",
                message=f"You have been assigned complaint '{complaint.title}' ({complaint.priority}).",
            )

        return Response(
            ComplaintAssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["get"])
    def history(self, request):
        complaint_id = request.query_params.get("complaint")
        qs = AssignmentHistory.objects.select_related(
            "previous_officer", "new_officer", "changed_by"
        )
        if complaint_id:
            qs = qs.filter(complaint_id=complaint_id)
        return Response(AssignmentHistorySerializer(qs[:50], many=True).data)

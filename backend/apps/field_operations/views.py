from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import RoleCode
from apps.accounts.permissions import IsDepartmentAdminOrAbove, IsFieldOfficer
from apps.assignments.models import ComplaintAssignment
from apps.audit.services import record_audit_log
from apps.complaints.models import Complaint, ComplaintStatus
from apps.complaints.serializers import ComplaintListSerializer
from apps.complaints.services import transition_complaint_status
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification

from .models import FieldOfficerActivity, ResolutionSubmission
from .serializers import FieldOfficerActivitySerializer, ResolutionSubmissionSerializer


class FieldOfficerTasksView(APIView):
    """Returns assigned tasks for the logged-in Field Officer."""

    permission_classes = [IsFieldOfficer]

    def get(self, request):
        qs = Complaint.objects.filter(assigned_officer=request.user).select_related(
            "category", "department", "municipality", "ward", "citizen"
        )
        status_filter = request.query_params.get("status")
        if status_filter == "pending":
            qs = qs.exclude(
                status__in=[
                    ComplaintStatus.RESOLVED,
                    ComplaintStatus.CLOSED,
                    ComplaintStatus.REJECTED,
                ]
            )
        elif status_filter == "completed":
            qs = qs.filter(
                status__in=[
                    ComplaintStatus.RESOLUTION_SUBMITTED,
                    ComplaintStatus.RESOLVED,
                    ComplaintStatus.CLOSED,
                ]
            )
        return Response(ComplaintListSerializer(qs, many=True).data)


class FieldProgressCreateView(APIView):
    """Field officer records investigation notes or progress updates."""

    permission_classes = [IsFieldOfficer]

    def get(self, request, complaint_id):
        complaint = get_object_or_404(Complaint, id=complaint_id)
        if (
            not request.user.has_role(RoleCode.SUPER_ADMIN)
            and complaint.assigned_officer_id != request.user.id
        ):
            return Response(
                {"detail": "You are not assigned to this complaint."},
                status=status.HTTP_403_FORBIDDEN,
            )
        activities = FieldOfficerActivity.objects.filter(complaint=complaint).select_related(
            "officer"
        )
        return Response(FieldOfficerActivitySerializer(activities, many=True).data)

    def post(self, request, complaint_id):
        complaint = get_object_or_404(Complaint, id=complaint_id)
        if (
            not request.user.has_role(RoleCode.SUPER_ADMIN)
            and complaint.assigned_officer_id != request.user.id
        ):
            return Response(
                {"detail": "You are not assigned to this complaint."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = FieldOfficerActivitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        activity = serializer.save(complaint=complaint, officer=request.user)

        target_status = request.data.get("new_status")
        if target_status and complaint.can_transition_to(target_status):
            transition_complaint_status(
                complaint,
                to_status=target_status,
                actor=request.user,
                notes=activity.notes,
                is_visible_to_citizen=activity.is_visible_to_citizen,
                request=request,
            )
        elif complaint.status == ComplaintStatus.ASSIGNED:
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.UNDER_INVESTIGATION,
                actor=request.user,
                notes=activity.notes,
                is_visible_to_citizen=activity.is_visible_to_citizen,
                request=request,
            )

        return Response(
            FieldOfficerActivitySerializer(activity).data,
            status=status.HTTP_201_CREATED,
        )


class FieldResolutionSubmitView(APIView):
    """Field officer submits formal resolution evidence for department admin review."""

    permission_classes = [IsFieldOfficer]

    def post(self, request, complaint_id):
        complaint = get_object_or_404(Complaint, id=complaint_id)
        if (
            not request.user.has_role(RoleCode.SUPER_ADMIN)
            and complaint.assigned_officer_id != request.user.id
        ):
            return Response(
                {"detail": "You are not assigned to this complaint."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ResolutionSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resolution = serializer.save(complaint=complaint, submitted_by=request.user)

        if complaint.can_transition_to(ComplaintStatus.RESOLUTION_SUBMITTED):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.RESOLUTION_SUBMITTED,
                actor=request.user,
                notes=resolution.resolution_description,
                request=request,
            )

        record_audit_log(
            action="RESOLUTION_SUBMITTED",
            entity_type="Complaint",
            entity_id=complaint.id,
            user=request.user,
            description=f"Resolution submitted for {complaint.reference_number}",
            request=request,
        )

        if complaint.department and complaint.department.head_admin:
            send_notification(
                recipient=complaint.department.head_admin,
                complaint=complaint,
                event_type=NotificationEventType.RESOLUTION_SUBMITTED,
                title=f"Resolution Pending Approval: {complaint.reference_number}",
                message=f"Field officer {request.user.full_name} submitted resolution for '{complaint.title}'.",
            )

        return Response(
            ResolutionSubmissionSerializer(resolution).data,
            status=status.HTTP_201_CREATED,
        )


class ResolutionSubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    """Department Admin review and approval/rejection of submitted resolutions."""

    serializer_class = ResolutionSubmissionSerializer
    filterset_fields = ["complaint", "approval_status"]

    def get_permissions(self):
        if self.action in ("approve", "reject"):
            return [IsDepartmentAdminOrAbove()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = ResolutionSubmission.objects.select_related("complaint", "submitted_by", "reviewed_by")
        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(complaint__department_id=user.department_id)
        if user.has_role(RoleCode.FIELD_OFFICER):
            return qs.filter(submitted_by=user)
        return qs.filter(complaint__citizen=user)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        resolution = self.get_object()
        comments = request.data.get("comments", "Resolution verified and approved.")
        resolution.approval_status = "APPROVED"
        resolution.reviewed_by = request.user
        resolution.reviewed_at = timezone.now()
        resolution.review_comments = comments
        resolution.save(
            update_fields=[
                "approval_status",
                "reviewed_by",
                "reviewed_at",
                "review_comments",
                "updated_at",
            ]
        )

        complaint = resolution.complaint
        if complaint.can_transition_to(ComplaintStatus.RESOLVED):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.RESOLVED,
                actor=request.user,
                notes=comments,
                request=request,
            )

        ComplaintAssignment.objects.filter(complaint=complaint, status="ACTIVE").update(
            status="COMPLETED", completed_at=timezone.now()
        )

        record_audit_log(
            action="RESOLUTION_APPROVED",
            entity_type="Complaint",
            entity_id=complaint.id,
            user=request.user,
            description=f"Resolution approved for {complaint.reference_number}",
            request=request,
        )
        return Response(ResolutionSubmissionSerializer(resolution).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        resolution = self.get_object()
        comments = request.data.get("comments", "").strip()
        if not comments:
            return Response(
                {"comments": ["Review comments are required when rejecting a resolution."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        resolution.approval_status = "REJECTED"
        resolution.reviewed_by = request.user
        resolution.reviewed_at = timezone.now()
        resolution.review_comments = comments
        resolution.save(
            update_fields=[
                "approval_status",
                "reviewed_by",
                "reviewed_at",
                "review_comments",
                "updated_at",
            ]
        )

        complaint = resolution.complaint
        if complaint.can_transition_to(ComplaintStatus.IN_PROGRESS):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.IN_PROGRESS,
                actor=request.user,
                notes=f"Resolution rejected: {comments}",
                request=request,
            )

        send_notification(
            recipient=resolution.submitted_by,
            complaint=complaint,
            event_type=NotificationEventType.STATUS_UPDATED,
            title=f"Resolution Returned: {complaint.reference_number}",
            message=f"Your resolution submission was returned for rework: {comments}",
        )
        record_audit_log(
            action="RESOLUTION_REJECTED",
            entity_type="Complaint",
            entity_id=complaint.id,
            user=request.user,
            description=f"Resolution rejected for {complaint.reference_number}",
            request=request,
        )
        return Response(ResolutionSubmissionSerializer(resolution).data)

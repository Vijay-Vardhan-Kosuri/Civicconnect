from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.models import RoleCode
from apps.accounts.permissions import IsCitizen, IsGrievanceReviewer
from apps.audit.services import record_audit_log
from apps.complaints.models import ComplaintStatus
from apps.complaints.services import transition_complaint_status
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification
from .models import ComplaintReview, Feedback
from .serializers import ComplaintReviewSerializer, FeedbackSerializer


class FeedbackViewSet(viewsets.ModelViewSet):
    """Citizen feedback submission and retrieval."""

    serializer_class = FeedbackSerializer
    filterset_fields = ["complaint", "is_disputed", "resolution_quality"]

    def get_permissions(self):
        if self.action == "create":
            return [IsCitizen()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Feedback.objects.select_related("complaint", "citizen")
        if user.has_role(RoleCode.SUPER_ADMIN, RoleCode.GRIEVANCE_REVIEWER):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(complaint__department_id=user.department_id)
        return qs.filter(citizen=user)

    def perform_create(self, serializer):
        feedback = serializer.save(citizen=self.request.user)
        complaint = feedback.complaint
        if not feedback.is_disputed and complaint.can_transition_to(ComplaintStatus.CLOSED):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.CLOSED,
                actor=self.request.user,
                notes="Citizen confirmed satisfaction and submitted feedback.",
                request=self.request,
            )
        elif feedback.is_disputed and complaint.can_transition_to(ComplaintStatus.REOPENED):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.REOPENED,
                actor=self.request.user,
                notes=f"Citizen disputed resolution: {feedback.dispute_reason}",
                request=self.request,
            )

        record_audit_log(
            action="FEEDBACK_SUBMITTED",
            entity_type="Feedback",
            entity_id=feedback.id,
            user=self.request.user,
            description=f"Feedback submitted for {complaint.reference_number}",
            request=self.request,
        )
        if complaint.department and complaint.department.head_admin:
            send_notification(
                recipient=complaint.department.head_admin,
                complaint=complaint,
                event_type=NotificationEventType.FEEDBACK_SUBMITTED,
                title=f"Citizen Feedback: {complaint.reference_number}",
                message=f"Citizen rated resolution {feedback.resolution_rating}/5.",
            )


class ComplaintReviewViewSet(viewsets.ModelViewSet):
    """Independent Grievance Reviewer assessment workflow."""

    serializer_class = ComplaintReviewSerializer
    filterset_fields = ["complaint", "decision"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update"):
            return [IsGrievanceReviewer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = ComplaintReview.objects.select_related("complaint", "reviewer")
        if user.has_role(RoleCode.SUPER_ADMIN, RoleCode.GRIEVANCE_REVIEWER):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(complaint__department_id=user.department_id)
        return qs.filter(complaint__citizen=user)

    def perform_create(self, serializer):
        review = serializer.save(reviewer=self.request.user, reviewed_at=timezone.now())
        record_audit_log(
            action="REVIEW_RECORDED",
            entity_type="ComplaintReview",
            entity_id=review.id,
            user=self.request.user,
            description=f"Reviewer recorded decision {review.decision} for {review.complaint.reference_number}",
            request=self.request,
        )
        if (
            review.decision == "REOPEN_RECOMMENDED"
            and review.complaint.can_transition_to(ComplaintStatus.REOPENED)
        ):
            transition_complaint_status(
                review.complaint,
                to_status=ComplaintStatus.REOPENED,
                actor=self.request.user,
                notes=f"Reopened following grievance review: {review.findings}",
                request=self.request,
            )

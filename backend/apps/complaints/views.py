from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import RoleCode
from apps.accounts.permissions import (
    IsDepartmentAdminOrAbove,
    IsMunicipalAdminOrAbove,
    IsSuperAdmin,
)
from apps.escalation.services import escalate_complaint
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification

from .models import (
    Complaint,
    ComplaintCategory,
    ComplaintStatus,
    ComplaintSubcategory,
)
from .serializers import (
    ComplaintCategorySerializer,
    ComplaintCreateSerializer,
    ComplaintDetailSerializer,
    ComplaintListSerializer,
    ComplaintSubcategorySerializer,
)
from .services import transition_complaint_status


class ComplaintCategoryViewSet(viewsets.ModelViewSet):
    queryset = ComplaintCategory.objects.prefetch_related("subcategories").select_related(
        "default_department"
    )
    serializer_class = ComplaintCategorySerializer
    filterset_fields = ["is_active", "default_department"]
    search_fields = ["name", "code", "description"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsMunicipalAdminOrAbove()]


class ComplaintSubcategoryViewSet(viewsets.ModelViewSet):
    queryset = ComplaintSubcategory.objects.select_related("category")
    serializer_class = ComplaintSubcategorySerializer
    filterset_fields = ["category", "is_active"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsMunicipalAdminOrAbove()]


class ComplaintViewSet(viewsets.ModelViewSet):
    """Full grievance lifecycle API with strict RBAC and object-level isolation."""

    filterset_fields = [
        "status",
        "priority",
        "category",
        "department",
        "municipality",
        "ward",
        "is_overdue",
        "assigned_officer",
    ]
    search_fields = ["reference_number", "title", "description", "exact_location", "address"]
    ordering_fields = ["created_at", "updated_at", "priority", "expected_resolution_at"]

    def get_queryset(self):
        user = self.request.user
        qs = Complaint.objects.select_related(
            "category",
            "subcategory",
            "department",
            "municipality",
            "ward",
            "citizen",
            "assigned_officer",
            "verified_by",
        ).prefetch_related("attachments")

        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(department_id=user.department_id)
        if user.has_role(RoleCode.FIELD_OFFICER):
            return qs.filter(assigned_officer=user)
        if user.has_role(RoleCode.GRIEVANCE_REVIEWER):
            return qs.filter(
                Q(
                    status__in=[
                        ComplaintStatus.REJECTED,
                        ComplaintStatus.RESOLVED,
                        ComplaintStatus.REOPENED,
                        ComplaintStatus.ESCALATED,
                    ]
                )
                | Q(feedback__is_disputed=True)
                | Q(reviews__isnull=False)
            ).distinct()
        # Citizen: strictly own complaints
        return qs.filter(citizen=user)

    def get_serializer_class(self):
        if self.action == "create":
            return ComplaintCreateSerializer
        if self.action in ("retrieve", "verify", "reject", "transition", "reopen"):
            return ComplaintDetailSerializer
        return ComplaintListSerializer

    def get_permissions(self):
        if self.action in ("verify", "reject", "escalate"):
            return [IsDepartmentAdminOrAbove()]
        if self.action == "destroy":
            return [IsSuperAdmin()]
        return [IsAuthenticated()]

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        complaint = self.get_object()
        notes = request.data.get("notes", "Complaint verified by department administrator.")
        department_id = request.data.get("department")
        priority = request.data.get("priority")
        if department_id:
            complaint.department_id = department_id
        if priority:
            complaint.priority = priority
        if department_id or priority:
            complaint.save(update_fields=["department", "priority", "updated_at"])

        if complaint.status == ComplaintStatus.SUBMITTED:
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.UNDER_VERIFICATION,
                actor=request.user,
                notes="Verification started.",
                request=request,
            )
        transition_complaint_status(
            complaint,
            to_status=ComplaintStatus.VERIFIED,
            actor=request.user,
            notes=notes,
            request=request,
        )
        return Response(ComplaintDetailSerializer(complaint, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        complaint = self.get_object()
        reason = request.data.get("reason", "").strip()
        if not reason:
            return Response(
                {"reason": ["A rejection reason is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        transition_complaint_status(
            complaint,
            to_status=ComplaintStatus.REJECTED,
            actor=request.user,
            notes=reason,
            request=request,
        )
        return Response(ComplaintDetailSerializer(complaint, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="request-info")
    def request_info(self, request, pk=None):
        complaint = self.get_object()
        message = request.data.get("message", "").strip()
        if not message:
            return Response(
                {"message": ["Please specify what additional information is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if complaint.can_transition_to(ComplaintStatus.ON_HOLD):
            transition_complaint_status(
                complaint,
                to_status=ComplaintStatus.ON_HOLD,
                actor=request.user,
                notes=f"Additional information requested: {message}",
                request=request,
            )
        send_notification(
            recipient=complaint.citizen,
            complaint=complaint,
            event_type=NotificationEventType.INFO_REQUESTED,
            title=f"Information Requested: {complaint.reference_number}",
            message=message,
        )
        return Response(ComplaintDetailSerializer(complaint, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        complaint = self.get_object()
        to_status = request.data.get("status")
        notes = request.data.get("notes", "")
        is_visible = request.data.get("is_visible_to_citizen", True)
        if not to_status:
            return Response(
                {"status": ["Target status is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if request.user.has_role(RoleCode.CITIZEN):
            return Response(
                {"detail": "Citizens cannot arbitrarily change complaint status."},
                status=status.HTTP_403_FORBIDDEN,
            )
        transition_complaint_status(
            complaint,
            to_status=to_status,
            actor=request.user,
            notes=notes,
            is_visible_to_citizen=bool(is_visible),
            request=request,
        )
        return Response(ComplaintDetailSerializer(complaint, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def reopen(self, request, pk=None):
        complaint = self.get_object()
        if request.user.has_role(RoleCode.CITIZEN) and complaint.citizen_id != request.user.id:
            return Response(
                {"detail": "You can only reopen your own complaints."},
                status=status.HTTP_403_FORBIDDEN,
            )
        reason = request.data.get("reason", "Citizen requested reopening of complaint.")
        transition_complaint_status(
            complaint,
            to_status=ComplaintStatus.REOPENED,
            actor=request.user,
            notes=reason,
            request=request,
        )
        return Response(ComplaintDetailSerializer(complaint, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def escalate(self, request, pk=None):
        complaint = self.get_object()
        reason = request.data.get("reason", "Escalated by administrator.")
        event = escalate_complaint(
            complaint, triggered_by=request.user, reason=reason, is_automatic=False
        )
        return Response({"escalation_id": event.id, "escalation_level": event.escalation_level})

    @action(detail=False, methods=["get"], url_path="map")
    def map_markers(self, request):
        """Return geo-located complaints for Leaflet map without exposing private addresses."""
        qs = self.filter_queryset(self.get_queryset()).filter(
            latitude__isnull=False, longitude__isnull=False
        )
        markers = []
        for c in qs[:500]:
            markers.append(
                {
                    "id": c.id,
                    "reference_number": c.reference_number,
                    "title": c.title,
                    "status": c.status,
                    "priority": c.priority,
                    "category_name": c.category.name if c.category else "",
                    "ward_name": c.ward.name if c.ward else "",
                    "municipality_name": c.municipality.name if c.municipality else "",
                    "latitude": float(c.latitude),
                    "longitude": float(c.longitude),
                    "is_overdue": c.is_overdue,
                    "created_at": c.created_at,
                }
            )
        return Response(markers)

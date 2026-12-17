from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.complaints.models import Complaint, ComplaintStatus
from .models import CitizenProfile
from .serializers import CitizenProfileSerializer


class CitizenProfileView(APIView):
    """Retrieve or update the authenticated citizen's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = CitizenProfile.objects.get_or_create(user=request.user)
        return Response(CitizenProfileSerializer(profile).data)

    def patch(self, request):
        profile, _ = CitizenProfile.objects.get_or_create(user=request.user)
        serializer = CitizenProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CitizenDashboardView(APIView):
    """Returns summary metrics and recent activity for the logged-in citizen."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Complaint.objects.filter(citizen=request.user)
        counts = qs.aggregate(
            total=Count("id"),
            pending=Count(
                "id",
                filter=Q(
                    status__in=[
                        ComplaintStatus.SUBMITTED,
                        ComplaintStatus.ACKNOWLEDGED,
                        ComplaintStatus.UNDER_VERIFICATION,
                        ComplaintStatus.VERIFIED,
                        ComplaintStatus.ASSIGNED,
                        ComplaintStatus.ON_HOLD,
                        ComplaintStatus.REOPENED,
                        ComplaintStatus.ESCALATED,
                    ]
                ),
            ),
            under_investigation=Count(
                "id", filter=Q(status=ComplaintStatus.UNDER_INVESTIGATION)
            ),
            in_progress=Count(
                "id",
                filter=Q(
                    status__in=[
                        ComplaintStatus.IN_PROGRESS,
                        ComplaintStatus.RESOLUTION_SUBMITTED,
                    ]
                ),
            ),
            resolved=Count(
                "id",
                filter=Q(status__in=[ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED]),
            ),
            rejected=Count("id", filter=Q(status=ComplaintStatus.REJECTED)),
        )

        resolved_qs = qs.filter(resolved_at__isnull=False)
        avg_duration = resolved_qs.aggregate(
            avg_time=Avg(
                ExpressionWrapper(
                    F("resolved_at") - F("created_at"), output_field=DurationField()
                )
            )
        )["avg_time"]
        avg_hours = round(avg_duration.total_seconds() / 3600, 1) if avg_duration else 0.0

        recent = list(
            qs.select_related("category", "department", "ward")
            .order_by("-updated_at")[:5]
            .values(
                "id",
                "reference_number",
                "title",
                "status",
                "priority",
                "category__name",
                "department__name",
                "created_at",
                "updated_at",
            )
        )

        return Response(
            {
                "stats": {
                    "total_complaints": counts["total"],
                    "pending_complaints": counts["pending"],
                    "under_investigation": counts["under_investigation"],
                    "in_progress": counts["in_progress"],
                    "resolved_complaints": counts["resolved"],
                    "rejected_complaints": counts["rejected"],
                    "average_resolution_hours": avg_hours,
                },
                "recent_complaints": recent,
            }
        )

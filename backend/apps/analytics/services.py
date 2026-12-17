"""Database-backed analytics queries with role-based scoping and filtering."""

from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.db.models.functions import TruncMonth

from apps.accounts.models import RoleCode
from apps.complaints.models import Complaint, ComplaintStatus


def get_scoped_complaints(user, params=None):
    """Apply RBAC scope and optional query filters (date range, department, category, ward, status)."""
    qs = Complaint.objects.select_related("department", "category", "ward", "municipality")
    if user.has_role(RoleCode.SUPER_ADMIN):
        pass
    elif user.has_role(RoleCode.MUNICIPAL_ADMIN):
        qs = qs.filter(municipality_id=user.municipality_id)
    elif user.has_role(RoleCode.DEPARTMENT_ADMIN):
        qs = qs.filter(department_id=user.department_id)
    elif user.has_role(RoleCode.FIELD_OFFICER):
        qs = qs.filter(assigned_officer=user)
    elif user.has_role(RoleCode.CITIZEN):
        qs = qs.filter(citizen=user)

    if params:
        if params.get("start_date"):
            qs = qs.filter(created_at__date__gte=params["start_date"])
        if params.get("end_date"):
            qs = qs.filter(created_at__date__lte=params["end_date"])
        if params.get("department"):
            qs = qs.filter(department_id=params["department"])
        if params.get("category"):
            qs = qs.filter(category_id=params["category"])
        if params.get("ward"):
            qs = qs.filter(ward_id=params["ward"])
        if params.get("status"):
            qs = qs.filter(status=params["status"])
        if params.get("municipality"):
            qs = qs.filter(municipality_id=params["municipality"])
    return qs


def compute_overview_metrics(qs):
    resolved_statuses = [ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED]
    agg = qs.aggregate(
        total_complaints=Count("id"),
        resolved_complaints=Count("id", filter=Q(status__in=resolved_statuses)),
        pending_complaints=Count(
            "id",
            filter=~Q(status__in=resolved_statuses + [ComplaintStatus.REJECTED]),
        ),
        rejected_complaints=Count("id", filter=Q(status=ComplaintStatus.REJECTED)),
        overdue_complaints=Count(
            "id",
            filter=Q(is_overdue=True)
            & ~Q(status__in=resolved_statuses + [ComplaintStatus.REJECTED]),
        ),
        escalated_complaints=Count("id", filter=Q(escalation_level__gt=0)),
        sla_compliant=Count(
            "id",
            filter=Q(status__in=resolved_statuses, resolved_at__lte=F("expected_resolution_at")),
        ),
    )

    total = agg["total_complaints"] or 0
    resolved = agg["resolved_complaints"] or 0
    resolution_rate = round((resolved / total) * 100, 1) if total else 0.0
    sla_compliance = round((agg["sla_compliant"] / resolved) * 100, 1) if resolved else 100.0

    avg_duration = qs.filter(resolved_at__isnull=False).aggregate(
        avg_time=Avg(
            ExpressionWrapper(F("resolved_at") - F("created_at"), output_field=DurationField())
        )
    )["avg_time"]
    avg_resolution_hours = round(avg_duration.total_seconds() / 3600, 1) if avg_duration else 0.0

    return {
        "total_complaints": total,
        "resolved_complaints": resolved,
        "pending_complaints": agg["pending_complaints"] or 0,
        "rejected_complaints": agg["rejected_complaints"] or 0,
        "overdue_complaints": agg["overdue_complaints"] or 0,
        "escalated_complaints": agg["escalated_complaints"] or 0,
        "resolution_rate": resolution_rate,
        "sla_compliance_percentage": sla_compliance,
        "average_resolution_hours": avg_resolution_hours,
    }


def compute_department_breakdown(qs):
    resolved_statuses = [ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED]
    return list(
        qs.values("department__id", "department__name", "department__code")
        .annotate(
            total=Count("id"),
            resolved=Count("id", filter=Q(status__in=resolved_statuses)),
            pending=Count(
                "id", filter=~Q(status__in=resolved_statuses + [ComplaintStatus.REJECTED])
            ),
            overdue=Count(
                "id",
                filter=Q(is_overdue=True)
                & ~Q(status__in=resolved_statuses + [ComplaintStatus.REJECTED]),
            ),
        )
        .order_by("-total")
    )


def compute_category_breakdown(qs):
    return list(
        qs.values("category__id", "category__name", "category__code")
        .annotate(total=Count("id"))
        .order_by("-total")
    )


def compute_ward_breakdown(qs):
    resolved_statuses = [ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED]
    return list(
        qs.values("ward__id", "ward__name", "ward__ward_number")
        .annotate(
            total=Count("id"),
            resolved=Count("id", filter=Q(status__in=resolved_statuses)),
            pending=Count(
                "id", filter=~Q(status__in=resolved_statuses + [ComplaintStatus.REJECTED])
            ),
        )
        .order_by("-total")
    )


def compute_monthly_trends(qs):
    resolved_statuses = [ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED]
    rows = (
        qs.annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(
            submitted=Count("id"),
            resolved=Count("id", filter=Q(status__in=resolved_statuses)),
            escalated=Count("id", filter=Q(escalation_level__gt=0)),
        )
        .order_by("month")
    )
    return [
        {
            "month": r["month"].strftime("%Y-%m") if r["month"] else "",
            "submitted": r["submitted"],
            "resolved": r["resolved"],
            "escalated": r["escalated"],
        }
        for r in rows
    ]

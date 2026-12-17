from rest_framework import serializers
from .models import EscalationEvent, EscalationRule, SLAPolicy


class SLAPolicySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = SLAPolicy
        fields = [
            "id",
            "name",
            "category",
            "category_name",
            "priority",
            "target_hours",
            "warning_threshold_percent",
            "target_type",
            "is_active",
            "created_at",
        ]


class EscalationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = EscalationRule
        fields = [
            "id",
            "name",
            "level",
            "overdue_hours_threshold",
            "escalate_to_role",
            "notify_department_admin",
            "notify_municipal_admin",
            "notify_super_admin",
            "is_active",
        ]


class EscalationEventSerializer(serializers.ModelSerializer):
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )
    complaint_title = serializers.CharField(source="complaint.title", read_only=True)
    triggered_by_name = serializers.CharField(
        source="triggered_by.full_name", read_only=True
    )

    class Meta:
        model = EscalationEvent
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "complaint_title",
            "rule",
            "escalation_level",
            "triggered_by",
            "triggered_by_name",
            "is_automatic",
            "reason",
            "acknowledged",
            "acknowledged_by",
            "acknowledged_at",
            "created_at",
        ]

from rest_framework import serializers
from .models import AssignmentHistory, ComplaintAssignment


class ComplaintAssignmentSerializer(serializers.ModelSerializer):
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )
    complaint_title = serializers.CharField(source="complaint.title", read_only=True)
    complaint_status = serializers.CharField(source="complaint.status", read_only=True)
    complaint_priority = serializers.CharField(
        source="complaint.priority", read_only=True
    )
    department_name = serializers.CharField(source="department.name", read_only=True)
    field_officer_name = serializers.CharField(
        source="field_officer.full_name", read_only=True
    )
    assigned_by_name = serializers.CharField(
        source="assigned_by.full_name", read_only=True
    )

    class Meta:
        model = ComplaintAssignment
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "complaint_title",
            "complaint_status",
            "complaint_priority",
            "department",
            "department_name",
            "field_officer",
            "field_officer_name",
            "assigned_by",
            "assigned_by_name",
            "status",
            "comments",
            "due_at",
            "completed_at",
            "created_at",
        ]
        read_only_fields = ["assigned_by", "status", "completed_at"]


class AssignmentHistorySerializer(serializers.ModelSerializer):
    previous_officer_name = serializers.CharField(
        source="previous_officer.full_name", read_only=True
    )
    new_officer_name = serializers.CharField(
        source="new_officer.full_name", read_only=True
    )
    changed_by_name = serializers.CharField(
        source="changed_by.full_name", read_only=True
    )

    class Meta:
        model = AssignmentHistory
        fields = [
            "id",
            "complaint",
            "previous_department",
            "new_department",
            "previous_officer",
            "previous_officer_name",
            "new_officer",
            "new_officer_name",
            "changed_by",
            "changed_by_name",
            "reason",
            "created_at",
        ]

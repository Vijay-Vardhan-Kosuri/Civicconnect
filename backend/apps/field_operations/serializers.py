from rest_framework import serializers
from .models import FieldOfficerActivity, ResolutionSubmission


class FieldOfficerActivitySerializer(serializers.ModelSerializer):
    officer_name = serializers.CharField(source="officer.full_name", read_only=True)
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )

    class Meta:
        model = FieldOfficerActivity
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "officer",
            "officer_name",
            "activity_type",
            "notes",
            "is_visible_to_citizen",
            "captured_latitude",
            "captured_longitude",
            "created_at",
        ]
        read_only_fields = ["officer", "complaint"]


class ResolutionSubmissionSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(
        source="submitted_by.full_name", read_only=True
    )
    reviewed_by_name = serializers.CharField(
        source="reviewed_by.full_name", read_only=True
    )
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )

    class Meta:
        model = ResolutionSubmission
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "submitted_by",
            "submitted_by_name",
            "resolution_description",
            "work_completed_at",
            "observations",
            "approval_status",
            "reviewed_by",
            "reviewed_by_name",
            "reviewed_at",
            "review_comments",
            "created_at",
        ]
        read_only_fields = [
            "complaint",
            "submitted_by",
            "approval_status",
            "reviewed_by",
            "reviewed_at",
            "review_comments",
        ]

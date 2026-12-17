from rest_framework import serializers
from apps.complaints.models import ComplaintStatus
from .models import ComplaintReview, Feedback


class FeedbackSerializer(serializers.ModelSerializer):
    citizen_name = serializers.CharField(source="citizen.full_name", read_only=True)
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )

    class Meta:
        model = Feedback
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "citizen",
            "citizen_name",
            "resolution_rating",
            "satisfaction_rating",
            "officer_professionalism_rating",
            "resolution_quality",
            "comments",
            "is_disputed",
            "dispute_reason",
            "created_at",
        ]
        read_only_fields = ["citizen"]

    def validate(self, attrs):
        request = self.context["request"]
        complaint = attrs.get("complaint")
        if complaint.citizen_id != request.user.id:
            raise serializers.ValidationError(
                "You can only submit feedback for your own complaints."
            )
        if complaint.status not in (ComplaintStatus.RESOLVED, ComplaintStatus.CLOSED):
            raise serializers.ValidationError(
                "Feedback can only be submitted after a complaint is resolved or closed."
            )
        if Feedback.objects.filter(complaint=complaint).exists():
            raise serializers.ValidationError(
                "Feedback has already been submitted for this complaint."
            )
        if attrs.get("is_disputed") and not attrs.get("dispute_reason", "").strip():
            raise serializers.ValidationError(
                {"dispute_reason": "Please provide a reason when disputing a resolution."}
            )
        return attrs


class ComplaintReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source="reviewer.full_name", read_only=True)
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )

    class Meta:
        model = ComplaintReview
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "reviewer",
            "reviewer_name",
            "decision",
            "findings",
            "recommended_action",
            "reviewed_at",
            "created_at",
        ]
        read_only_fields = ["reviewer", "reviewed_at"]

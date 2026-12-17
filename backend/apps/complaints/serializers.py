from rest_framework import serializers

from apps.accounts.models import RoleCode
from apps.documents.models import ComplaintAttachment

from .models import (
    Complaint,
    ComplaintCategory,
    ComplaintStatusHistory,
    ComplaintSubcategory,
)
from .services import create_complaint_record


class ComplaintSubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintSubcategory
        fields = ["id", "category", "name", "code", "description", "is_active"]


class ComplaintCategorySerializer(serializers.ModelSerializer):
    subcategories = ComplaintSubcategorySerializer(many=True, read_only=True)
    default_department_name = serializers.CharField(
        source="default_department.name", read_only=True
    )

    class Meta:
        model = ComplaintCategory
        fields = [
            "id",
            "name",
            "code",
            "description",
            "default_department",
            "default_department_name",
            "icon_name",
            "is_active",
            "subcategories",
        ]


class ComplaintStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source="changed_by.full_name", read_only=True)

    class Meta:
        model = ComplaintStatusHistory
        fields = [
            "id",
            "from_status",
            "to_status",
            "changed_by",
            "changed_by_name",
            "notes",
            "is_visible_to_citizen",
            "created_at",
        ]


class ComplaintAttachmentSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintAttachment
        fields = [
            "id",
            "attachment_type",
            "file",
            "original_filename",
            "mime_type",
            "file_size",
            "caption",
            "created_at",
        ]


class ComplaintListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    subcategory_name = serializers.CharField(source="subcategory.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)
    ward_name = serializers.CharField(source="ward.name", read_only=True)
    ward_number = serializers.CharField(source="ward.ward_number", read_only=True)
    citizen_name = serializers.CharField(source="citizen.full_name", read_only=True)
    assigned_officer_name = serializers.CharField(
        source="assigned_officer.full_name", read_only=True
    )

    class Meta:
        model = Complaint
        fields = [
            "id",
            "reference_number",
            "title",
            "category",
            "category_name",
            "subcategory",
            "subcategory_name",
            "department",
            "department_name",
            "municipality",
            "municipality_name",
            "ward",
            "ward_name",
            "ward_number",
            "citizen",
            "citizen_name",
            "assigned_officer",
            "assigned_officer_name",
            "status",
            "priority",
            "exact_location",
            "latitude",
            "longitude",
            "is_overdue",
            "escalation_level",
            "expected_resolution_at",
            "resolved_at",
            "created_at",
            "updated_at",
        ]


class ComplaintDetailSerializer(ComplaintListSerializer):
    status_history = serializers.SerializerMethodField()
    attachments = ComplaintAttachmentSummarySerializer(many=True, read_only=True)
    has_feedback = serializers.SerializerMethodField()

    class Meta(ComplaintListSerializer.Meta):
        fields = ComplaintListSerializer.Meta.fields + [
            "description",
            "address",
            "preferred_contact_method",
            "verified_by",
            "verified_at",
            "verification_notes",
            "rejection_reason",
            "sla_start_at",
            "closed_at",
            "reopened_count",
            "status_history",
            "attachments",
            "has_feedback",
        ]

    def get_status_history(self, obj):
        request = self.context.get("request")
        qs = obj.status_history.select_related("changed_by")
        if request and request.user.has_role(RoleCode.CITIZEN):
            qs = qs.filter(is_visible_to_citizen=True)
        return ComplaintStatusHistorySerializer(qs, many=True).data

    def get_has_feedback(self, obj):
        return hasattr(obj, "feedback")


class ComplaintCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = [
            "id",
            "reference_number",
            "title",
            "description",
            "category",
            "subcategory",
            "department",
            "municipality",
            "ward",
            "exact_location",
            "address",
            "latitude",
            "longitude",
            "priority",
            "preferred_contact_method",
        ]
        read_only_fields = ["id", "reference_number"]

    def validate(self, attrs):
        municipality = attrs.get("municipality")
        ward = attrs.get("ward")
        if ward and municipality and ward.municipality_id != municipality.id:
            raise serializers.ValidationError(
                {"ward": "Selected ward does not belong to the selected municipality."}
            )
        subcategory = attrs.get("subcategory")
        category = attrs.get("category")
        if subcategory and category and subcategory.category_id != category.id:
            raise serializers.ValidationError(
                {"subcategory": "Subcategory does not belong to the selected category."}
            )
        return attrs

    def create(self, validated_data):
        citizen = self.context["request"].user
        return create_complaint_record(
            validated_data, citizen=citizen, request=self.context.get("request")
        )

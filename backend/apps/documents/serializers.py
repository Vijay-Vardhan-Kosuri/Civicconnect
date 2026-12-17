from rest_framework import serializers
from .models import ComplaintAttachment, validate_upload_file


class ComplaintAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(
        source="uploaded_by.full_name", read_only=True
    )

    class Meta:
        model = ComplaintAttachment
        fields = [
            "id",
            "complaint",
            "uploaded_by",
            "uploaded_by_name",
            "resolution_submission",
            "attachment_type",
            "file",
            "original_filename",
            "mime_type",
            "file_size",
            "caption",
            "created_at",
        ]
        read_only_fields = ["uploaded_by", "original_filename", "mime_type", "file_size"]

    def validate_file(self, value):
        validate_upload_file(value)
        return value

    def create(self, validated_data):
        file_obj = validated_data["file"]
        validated_data["original_filename"] = getattr(file_obj, "name", "attachment")[:255]
        validated_data["mime_type"] = getattr(file_obj, "content_type", "") or ""
        validated_data["file_size"] = getattr(file_obj, "size", 0) or 0
        validated_data["uploaded_by"] = self.context["request"].user
        return super().create(validated_data)

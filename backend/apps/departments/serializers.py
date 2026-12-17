from rest_framework import serializers

from .models import Department


class DepartmentSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)
    head_admin_name = serializers.CharField(source="head_admin.full_name", read_only=True)
    total_complaints = serializers.IntegerField(read_only=True, default=0)
    open_complaints = serializers.IntegerField(read_only=True, default=0)
    resolved_complaints = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Department
        fields = [
            "id",
            "municipality",
            "municipality_name",
            "name",
            "code",
            "description",
            "head_admin",
            "head_admin_name",
            "contact_email",
            "contact_phone",
            "office_address",
            "is_active",
            "total_complaints",
            "open_complaints",
            "resolved_complaints",
            "created_at",
        ]

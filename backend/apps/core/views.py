"""Health check and system settings views."""

from django.db import connection
from rest_framework import serializers, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsSuperAdmin

from .models import SystemSetting


class HealthCheckView(APIView):
    """Public health check endpoint verifying API and database connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            db_ok = False

        http_status = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(
            {
                "status": "healthy" if db_ok else "degraded",
                "service": "CivicConnect API",
                "database": "connected" if db_ok else "unavailable",
            },
            status=http_status,
        )


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "category", "description", "is_public", "updated_at"]


class SystemSettingViewSet(viewsets.ModelViewSet):
    """Super Admin management of dynamic system settings."""

    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [IsSuperAdmin]
    filterset_fields = ["category", "is_public"]
    search_fields = ["key", "description"]

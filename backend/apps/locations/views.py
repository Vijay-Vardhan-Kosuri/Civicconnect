from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from apps.accounts.permissions import IsSuperAdmin
from apps.audit.services import record_audit_log

from .models import Municipality, Ward, Zone
from .serializers import MunicipalitySerializer, WardSerializer, ZoneSerializer


class MunicipalityViewSet(viewsets.ModelViewSet):
    queryset = Municipality.objects.all()
    serializer_class = MunicipalitySerializer
    filterset_fields = ["is_active", "state"]
    search_fields = ["name", "code", "state"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsSuperAdmin()]

    def perform_create(self, serializer):
        obj = serializer.save()
        record_audit_log(
            action="ADMIN_ACTION",
            entity_type="Municipality",
            entity_id=obj.id,
            user=self.request.user,
            description=f"Created municipality {obj.name}",
            request=self.request,
        )


class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.select_related("municipality")
    serializer_class = ZoneSerializer
    filterset_fields = ["municipality", "is_active"]
    search_fields = ["name", "code"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsSuperAdmin()]


class WardViewSet(viewsets.ModelViewSet):
    queryset = Ward.objects.select_related("municipality", "zone")
    serializer_class = WardSerializer
    filterset_fields = ["municipality", "zone", "is_active"]
    search_fields = ["name", "ward_number", "postal_code"]

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsSuperAdmin()]

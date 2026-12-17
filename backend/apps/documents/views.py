from rest_framework import status, viewsets
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.models import RoleCode
from .models import ComplaintAttachment
from .serializers import ComplaintAttachmentSerializer


class ComplaintAttachmentViewSet(viewsets.ModelViewSet):
    """Upload and list complaint photos and resolution evidence."""

    serializer_class = ComplaintAttachmentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    filterset_fields = ["complaint", "attachment_type"]

    def get_queryset(self):
        user = self.request.user
        qs = ComplaintAttachment.objects.select_related("complaint", "uploaded_by")
        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(complaint__municipality_id=user.municipality_id)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(complaint__department_id=user.department_id)
        if user.has_role(RoleCode.FIELD_OFFICER):
            return qs.filter(complaint__assigned_officer=user)
        return qs.filter(complaint__citizen=user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        complaint = serializer.validated_data["complaint"]
        if (
            request.user.has_role(RoleCode.CITIZEN)
            and complaint.citizen_id != request.user.id
        ):
            return Response(
                {"detail": "You can only upload attachments to your own complaints."},
                status=status.HTTP_403_FORBIDDEN,
            )
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

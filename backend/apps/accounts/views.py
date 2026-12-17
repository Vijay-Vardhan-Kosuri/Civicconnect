"""Authentication, RBAC, and User Management API views."""

from datetime import datetime
from datetime import timezone as dt_timezone

from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.audit.middleware import get_client_ip
from apps.audit.services import record_audit_log

from .models import Permission, Role, RoleCode, User, UserSession
from .permissions import IsMunicipalAdminOrAbove, IsSuperAdmin
from .serializers import (
    AdminUserCreateSerializer,
    AdminUserUpdateSerializer,
    ChangePasswordSerializer,
    CitizenRegisterSerializer,
    LoginSerializer,
    LogoutSerializer,
    PermissionSerializer,
    RoleSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)


def _issue_tokens_for_user(user, request):
    refresh = RefreshToken.for_user(user)
    jti = str(refresh.get("jti", ""))
    exp_ts = refresh.get("exp")
    expires_at = datetime.fromtimestamp(exp_ts, tz=dt_timezone.utc) if exp_ts else timezone.now()
    UserSession.objects.create(
        user=user,
        jti=jti,
        ip_address=get_client_ip(request),
        user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:512],
        expires_at=expires_at,
    )
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


class CitizenRegisterView(generics.CreateAPIView):
    """Public endpoint for citizen registration."""

    serializer_class = CitizenRegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = _issue_tokens_for_user(user, request)
        record_audit_log(
            action="ACCOUNT_CREATED",
            entity_type="User",
            entity_id=user.id,
            user=user,
            description=f"Citizen registered: {user.email}",
            request=request,
        )
        return Response(
            {
                "user": UserSummarySerializer(user).data,
                "tokens": tokens,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """JWT login with brute-force lockout protection and audit logging."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            email = request.data.get("email", "")
            record_audit_log(
                action="LOGIN_FAILED",
                entity_type="User",
                entity_id=email,
                description=f"Failed login attempt for {email}",
                request=request,
            )
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

        user = serializer.validated_data["user"]
        user.reset_failed_logins(ip_address=get_client_ip(request))
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])
        tokens = _issue_tokens_for_user(user, request)

        record_audit_log(
            action="LOGIN_SUCCESS",
            entity_type="User",
            entity_id=user.id,
            user=user,
            description=f"User logged in: {user.email}",
            request=request,
        )
        return Response(
            {
                "user": UserSummarySerializer(user).data,
                "tokens": tokens,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """Logs out user by blacklisting the refresh token."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit_log(
            action="LOGOUT",
            entity_type="User",
            entity_id=request.user.id,
            user=request.user,
            description=f"User logged out: {request.user.email}",
            request=request,
        )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class CustomTokenRefreshView(TokenRefreshView):
    """Refreshes JWT access token."""

    permission_classes = [AllowAny]


class MeView(APIView):
    """Retrieve or update the authenticated user's basic profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        allowed_fields = {
            "full_name",
            "phone_number",
            "address",
            "preferred_contact_method",
            "profile_photo",
        }
        data = {k: v for k, v in request.data.items() if k in allowed_fields}
        serializer = UserSummarySerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ChangePasswordView(APIView):
    """Allows authenticated users to change their password."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"current_password": ["Current password is incorrect."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password", "updated_at"])
        record_audit_log(
            action="ACCOUNT_UPDATED",
            entity_type="User",
            entity_id=request.user.id,
            user=request.user,
            description="User changed password",
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class UserViewSet(viewsets.ModelViewSet):
    """Admin management of users with municipal/department isolation."""

    queryset = User.objects.select_related("role", "municipality", "department", "ward")
    permission_classes = [IsAuthenticated]
    filterset_fields = ["role__code", "municipality", "department", "is_active"]
    search_fields = ["full_name", "email", "phone_number", "employee_id"]

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
            "deactivate",
            "activate",
        ):
            return [IsMunicipalAdminOrAbove()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == "create":
            return AdminUserCreateSerializer
        if self.action in ("update", "partial_update"):
            return AdminUserUpdateSerializer
        return UserSummarySerializer

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.has_role(RoleCode.SUPER_ADMIN):
            return qs
        if user.has_role(RoleCode.MUNICIPAL_ADMIN):
            return qs.filter(municipality=user.municipality)
        if user.has_role(RoleCode.DEPARTMENT_ADMIN):
            return qs.filter(department=user.department)
        return qs.filter(id=user.id)

    def perform_create(self, serializer):
        user = serializer.save()
        record_audit_log(
            action="ACCOUNT_CREATED",
            entity_type="User",
            entity_id=user.id,
            user=self.request.user,
            description=f"Admin created user {user.email} with role {user.role_code}",
            request=self.request,
        )

    def perform_update(self, serializer):
        prev_role = serializer.instance.role_id
        user = serializer.save()
        action_name = "ROLE_CHANGED" if prev_role != user.role_id else "ACCOUNT_UPDATED"
        record_audit_log(
            action=action_name,
            entity_type="User",
            entity_id=user.id,
            user=self.request.user,
            description=f"Updated user {user.email}",
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        target = self.get_object()
        if target.id == request.user.id:
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target.is_active = False
        target.save(update_fields=["is_active", "updated_at"])
        record_audit_log(
            action="ACCOUNT_UPDATED",
            entity_type="User",
            entity_id=target.id,
            user=request.user,
            description=f"Deactivated user {target.email}",
            request=request,
        )
        return Response({"detail": "User deactivated."})

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        target.is_active = True
        target.locked_until = None
        target.failed_login_attempts = 0
        target.save(
            update_fields=["is_active", "locked_until", "failed_login_attempts", "updated_at"]
        )
        return Response({"detail": "User activated."})


class RoleViewSet(viewsets.ModelViewSet):
    """Super Admin management of RBAC roles."""

    queryset = Role.objects.prefetch_related("permissions")
    serializer_class = RoleSerializer
    permission_classes = [IsSuperAdmin]


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only list of system permission codes."""

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsSuperAdmin]
    filterset_fields = ["module"]


class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """View active sessions for the current user."""

    serializer_class = UserSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user, is_active=True)

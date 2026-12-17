"""Serializers for CivicConnect authentication, RBAC, and user management."""

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from apps.citizens.models import CitizenProfile
from apps.notifications.models import NotificationPreference

from .models import Permission, Role, RoleCode, User, UserSession


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Permission.objects.all(),
        write_only=True,
        required=False,
        source="permissions",
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "permissions",
            "permission_ids",
            "is_system_role",
            "is_active",
        ]


class UserSummarySerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)
    ward_name = serializers.CharField(source="ward.name", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone_number",
            "role",
            "role_code",
            "role_name",
            "municipality",
            "municipality_name",
            "ward",
            "ward_name",
            "department",
            "department_name",
            "address",
            "profile_photo",
            "preferred_contact_method",
            "employee_id",
            "designation",
            "is_active",
            "created_at",
        ]


class CitizenRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "full_name",
            "email",
            "phone_number",
            "password",
            "confirm_password",
            "address",
            "municipality",
            "ward",
            "profile_photo",
            "preferred_contact_method",
        ]

    def validate_email(self, value):
        normalized = value.lower().strip()
        if User.all_objects.filter(email=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("confirm_password"):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        municipality = attrs.get("municipality")
        ward = attrs.get("ward")
        if ward and municipality and ward.municipality_id != municipality.id:
            raise serializers.ValidationError(
                {"ward": "Selected ward does not belong to the selected municipality."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        password = validated_data.pop("password")
        citizen_role, _ = Role.objects.get_or_create(
            code=RoleCode.CITIZEN,
            defaults={"name": "Citizen", "description": "Regular civic portal user."},
        )
        user = User.objects.create_user(
            password=password,
            role=citizen_role,
            **validated_data,
        )
        CitizenProfile.objects.get_or_create(user=user)
        NotificationPreference.objects.get_or_create(user=user)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").lower().strip()
        password = attrs.get("password")
        user_obj = User.objects.filter(email=email).first()

        if user_obj and user_obj.is_locked():
            raise serializers.ValidationError(
                "Account is temporarily locked due to multiple failed login attempts. Try again later."
            )

        user = authenticate(email=email, password=password)
        if not user:
            if user_obj:
                user_obj.record_failed_login()
            raise serializers.ValidationError("Invalid email or password.")

        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")

        attrs["user"] = user
        return attrs


class AdminUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role_code = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone_number",
            "password",
            "role",
            "role_code",
            "municipality",
            "ward",
            "department",
            "address",
            "employee_id",
            "designation",
            "is_active",
        ]

    def validate_email(self, value):
        normalized = value.lower().strip()
        if User.all_objects.filter(email=normalized).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return normalized

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        NotificationPreference.objects.get_or_create(user=user)
        if user.role and user.role.code == RoleCode.CITIZEN:
            CitizenProfile.objects.get_or_create(user=user)
        return user


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "full_name",
            "phone_number",
            "role",
            "municipality",
            "ward",
            "department",
            "address",
            "employee_id",
            "designation",
            "is_active",
        ]


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "New passwords do not match."})
        return attrs


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=True)

    def save(self, **kwargs):
        refresh_token = self.validated_data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                jti = token.get("jti")
                token.blacklist()
                if jti:
                    UserSession.objects.filter(jti=jti).update(is_active=False)
            except Exception:
                pass


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ["id", "ip_address", "user_agent", "is_active", "expires_at", "created_at"]

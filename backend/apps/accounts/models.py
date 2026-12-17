"""Custom User, Role, Permission, and Session models for CivicConnect RBAC."""
from datetime import timedelta
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from apps.core.models import SoftDeleteModel, TimeStampedModel


class RoleCode(models.TextChoices):
    SUPER_ADMIN = "SUPER_ADMIN", "Super Admin"
    MUNICIPAL_ADMIN = "MUNICIPAL_ADMIN", "Municipal Admin"
    DEPARTMENT_ADMIN = "DEPARTMENT_ADMIN", "Department Admin"
    FIELD_OFFICER = "FIELD_OFFICER", "Field Officer"
    CITIZEN = "CITIZEN", "Citizen"
    GRIEVANCE_REVIEWER = "GRIEVANCE_REVIEWER", "Grievance Reviewer"


class Permission(TimeStampedModel):
    """Granular permission code assignable to roles."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=60, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "cc_permissions"
        ordering = ["module", "code"]

    def __str__(self):
        return f"{self.code} ({self.module})"


class Role(TimeStampedModel):
    """System or custom role grouping granular permissions."""

    code = models.CharField(
        max_length=40, unique=True, choices=RoleCode.choices, db_index=True
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, blank=True, related_name="roles")
    is_system_role = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_roles"
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    """Custom manager for email-based authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")
        role, _ = Role.objects.get_or_create(
            code=RoleCode.SUPER_ADMIN,
            defaults={"name": "Super Admin", "description": "Highest system authority."},
        )
        extra_fields.setdefault("role", role)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, SoftDeleteModel):
    """Custom CivicConnect User supporting 6-role RBAC and municipal isolation."""

    CONTACT_METHODS = [
        ("EMAIL", "Email"),
        ("SMS", "SMS"),
        ("IN_APP", "In-App"),
    ]

    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=25, blank=True, db_index=True)
    role = models.ForeignKey(
        Role, on_delete=models.PROTECT, null=True, blank=True, related_name="users"
    )
    municipality = models.ForeignKey(
        "locations.Municipality",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    ward = models.ForeignKey(
        "locations.Ward",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="staff_members",
    )
    address = models.TextField(blank=True)
    profile_photo = models.ImageField(upload_to="profiles/", null=True, blank=True)
    preferred_contact_method = models.CharField(
        max_length=20, choices=CONTACT_METHODS, default="EMAIL"
    )
    employee_id = models.CharField(max_length=50, blank=True)
    designation = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=True)

    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "cc_users"
        indexes = [
            models.Index(fields=["role", "is_active"]),
            models.Index(fields=["municipality", "department"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        role_code = self.role.code if self.role else "NO_ROLE"
        return f"{self.full_name} <{self.email}> [{role_code}]"

    @property
    def role_code(self):
        if self.is_superuser:
            return RoleCode.SUPER_ADMIN
        return self.role.code if self.role else None

    def has_role(self, *codes):
        if self.is_superuser:
            return True
        if self.role and self.role.code in codes:
            return True
        return self.user_roles.filter(role__code__in=codes, is_active=True).exists()

    def has_permission_code(self, perm_code):
        if self.is_superuser or (self.role and self.role.code == RoleCode.SUPER_ADMIN):
            return True
        if self.role and self.role.permissions.filter(code=perm_code).exists():
            return True
        return self.user_roles.filter(
            is_active=True, role__permissions__code=perm_code
        ).exists()

    def is_locked(self):
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False

    def record_failed_login(self, max_attempts=5, lockout_minutes=15):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= max_attempts:
            self.locked_until = timezone.now() + timedelta(minutes=lockout_minutes)
        self.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])

    def reset_failed_logins(self, ip_address=None):
        self.failed_login_attempts = 0
        self.locked_until = None
        if ip_address:
            self.last_login_ip = ip_address
        self.save(
            update_fields=[
                "failed_login_attempts",
                "locked_until",
                "last_login_ip",
                "updated_at",
            ]
        )


class UserRole(TimeStampedModel):
    """Explicit user-to-role assignment supporting secondary roles and auditability."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="role_assignments_made",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_user_roles"
        unique_together = [("user", "role")]

    def __str__(self):
        return f"{self.user.email} -> {self.role.code}"


class UserSession(TimeStampedModel):
    """Tracks active user sessions for security auditing and revocation."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    jti = models.CharField(max_length=255, unique=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "cc_user_sessions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Session({self.user.email}, active={self.is_active})"

"""DRF Role-Based and Object-Level Permission Classes for CivicConnect."""

from rest_framework.permissions import BasePermission

from .models import RoleCode


class IsSuperAdmin(BasePermission):
    """Allows access only to Super Admin users."""

    message = "Super Admin privileges are required for this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(RoleCode.SUPER_ADMIN)
        )


class IsMunicipalAdminOrAbove(BasePermission):
    """Allows access to Super Admin and Municipal Admin."""

    message = "Municipal Admin or Super Admin privileges are required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(RoleCode.SUPER_ADMIN, RoleCode.MUNICIPAL_ADMIN)
        )


class IsDepartmentAdminOrAbove(BasePermission):
    """Allows access to Super Admin, Municipal Admin, and Department Admin."""

    message = "Department Admin or higher privileges are required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(
                RoleCode.SUPER_ADMIN,
                RoleCode.MUNICIPAL_ADMIN,
                RoleCode.DEPARTMENT_ADMIN,
            )
        )


class IsFieldOfficer(BasePermission):
    """Allows access to Field Officers (and Super Admin for inspection)."""

    message = "Field Officer privileges are required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(RoleCode.FIELD_OFFICER, RoleCode.SUPER_ADMIN)
        )


class IsCitizen(BasePermission):
    """Allows access to Citizens."""

    message = "Citizen account is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(RoleCode.CITIZEN)
        )


class IsGrievanceReviewer(BasePermission):
    """Allows access to Grievance Reviewers and Super Admin."""

    message = "Grievance Reviewer privileges are required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(RoleCode.GRIEVANCE_REVIEWER, RoleCode.SUPER_ADMIN)
        )


class HasRoles(BasePermission):
    """Factory-style permission checking any of the specified role codes."""

    def __init__(self, *allowed_roles):
        self.allowed_roles = allowed_roles

    def __call__(self):
        return self

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_role(*self.allowed_roles)
        )


class HasPermissionCode(BasePermission):
    """Checks a granular permission code on the authenticated user."""

    def __init__(self, perm_code):
        self.perm_code = perm_code

    def __call__(self):
        return self

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_permission_code(self.perm_code)
        )


class IsStaffOrReadOnly(BasePermission):
    """Allows read access to authenticated users, write access to admin roles."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user.has_role(RoleCode.SUPER_ADMIN, RoleCode.MUNICIPAL_ADMIN)

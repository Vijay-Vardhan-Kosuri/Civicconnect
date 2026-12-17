"""Shared pytest fixtures for CivicConnect backend test suite."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Role, RoleCode, User
from apps.citizens.models import CitizenProfile
from apps.complaints.models import Complaint, ComplaintCategory, ComplaintPriority
from apps.departments.models import Department
from apps.locations.models import Municipality, Ward, Zone
from apps.notifications.models import NotificationPreference


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def roles(db):
    created = {}
    for code in RoleCode.values:
        role, _ = Role.objects.get_or_create(
            code=code, defaults={"name": code.replace("_", " ").title()}
        )
        created[code] = role
    return created


@pytest.fixture
def municipality(db):
    return Municipality.objects.create(
        name="Metro North Municipality",
        code="METRO-N",
        state="Maharashtra",
        contact_email="metro@civicconnect.gov.example",
    )


@pytest.fixture
def second_municipality(db):
    return Municipality.objects.create(
        name="South Valley Council",
        code="SOUTH-V",
        state="Karnataka",
        contact_email="south@civicconnect.gov.example",
    )


@pytest.fixture
def zone(municipality):
    return Zone.objects.create(municipality=municipality, name="Central Zone", code="ZN-1")


@pytest.fixture
def ward(municipality, zone):
    return Ward.objects.create(
        municipality=municipality,
        zone=zone,
        name="Gandhi Nagar",
        ward_number="W-01",
        postal_code="400001",
        center_latitude=19.082,
        center_longitude=72.881,
    )


@pytest.fixture
def second_ward(second_municipality):
    return Ward.objects.create(
        municipality=second_municipality,
        name="Indiranagar",
        ward_number="W-101",
        postal_code="560038",
    )


@pytest.fixture
def department(municipality):
    return Department.objects.create(
        municipality=municipality,
        name="Roads & Infrastructure",
        code="ROADS",
        contact_email="roads@civicconnect.gov.example",
    )


@pytest.fixture
def second_department(municipality):
    return Department.objects.create(
        municipality=municipality,
        name="Water Supply",
        code="WATER",
        contact_email="water@civicconnect.gov.example",
    )


@pytest.fixture
def user_factory(roles):
    def create_user(
        email,
        role_code,
        full_name="Test User",
        password="StrongPassword@123",
        municipality=None,
        department=None,
        ward=None,
        is_superuser=False,
    ):
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=full_name,
            role=roles[role_code],
            municipality=municipality,
            department=department,
            ward=ward,
            is_superuser=is_superuser,
            is_staff=is_superuser,
        )
        NotificationPreference.objects.get_or_create(user=user)
        if role_code == RoleCode.CITIZEN:
            CitizenProfile.objects.get_or_create(user=user)
        return user

    return create_user


@pytest.fixture
def super_admin(user_factory):
    return user_factory("super@civic.gov", RoleCode.SUPER_ADMIN, "Super Admin", is_superuser=True)


@pytest.fixture
def municipal_admin(user_factory, municipality):
    return user_factory(
        "muni@civic.gov", RoleCode.MUNICIPAL_ADMIN, "Municipal Admin", municipality=municipality
    )


@pytest.fixture
def dept_admin(user_factory, municipality, department):
    admin = user_factory(
        "dept@civic.gov",
        RoleCode.DEPARTMENT_ADMIN,
        "Roads Dept Admin",
        municipality=municipality,
        department=department,
    )
    department.head_admin = admin
    department.save(update_fields=["head_admin"])
    return admin


@pytest.fixture
def other_dept_admin(user_factory, municipality, second_department):
    return user_factory(
        "waterdept@civic.gov",
        RoleCode.DEPARTMENT_ADMIN,
        "Water Dept Admin",
        municipality=municipality,
        department=second_department,
    )


@pytest.fixture
def field_officer(user_factory, municipality, department):
    return user_factory(
        "officer@civic.gov",
        RoleCode.FIELD_OFFICER,
        "Field Officer One",
        municipality=municipality,
        department=department,
    )


@pytest.fixture
def other_officer(user_factory, municipality, department):
    return user_factory(
        "officer2@civic.gov",
        RoleCode.FIELD_OFFICER,
        "Field Officer Two",
        municipality=municipality,
        department=department,
    )


@pytest.fixture
def reviewer(user_factory, municipality):
    return user_factory(
        "reviewer@civic.gov",
        RoleCode.GRIEVANCE_REVIEWER,
        "Grievance Reviewer",
        municipality=municipality,
    )


@pytest.fixture
def citizen(user_factory, municipality, ward):
    return user_factory(
        "citizen@example.com",
        RoleCode.CITIZEN,
        "Citizen One",
        municipality=municipality,
        ward=ward,
    )


@pytest.fixture
def other_citizen(user_factory, municipality, ward):
    return user_factory(
        "citizen2@example.com",
        RoleCode.CITIZEN,
        "Citizen Two",
        municipality=municipality,
        ward=ward,
    )


@pytest.fixture
def category(department):
    return ComplaintCategory.objects.create(
        name="Road Damage",
        code="ROAD_DAMAGE",
        default_department=department,
    )


@pytest.fixture
def complaint(citizen, category, department, municipality, ward):
    return Complaint.objects.create(
        citizen=citizen,
        title="Pothole on Main Street",
        description="Large pothole causing traffic hazards.",
        category=category,
        department=department,
        municipality=municipality,
        ward=ward,
        exact_location="Main Street Junction",
        address="12 Main Street",
        latitude=19.082,
        longitude=72.881,
        priority=ComplaintPriority.HIGH,
    )


@pytest.fixture
def auth_client():
    def _make(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    return _make

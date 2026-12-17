import re
import pytest
from apps.complaints.models import Complaint


@pytest.mark.django_db
def test_reference_number_increments_uniquely(citizen, category, department, municipality, ward):
    c1 = Complaint.objects.create(
        citizen=citizen, title="First", description="Desc 1", category=category,
        department=department, municipality=municipality, ward=ward,
        exact_location="Loc 1", address="Addr 1",
    )
    c2 = Complaint.objects.create(
        citizen=citizen, title="Second", description="Desc 2", category=category,
        department=department, municipality=municipality, ward=ward,
        exact_location="Loc 2", address="Addr 2",
    )
    assert re.match(r"^CC-\d{4}-\d{6}$", c1.reference_number)
    assert re.match(r"^CC-\d{4}-\d{6}$", c2.reference_number)
    assert c1.reference_number != c2.reference_number

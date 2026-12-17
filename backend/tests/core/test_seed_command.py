import pytest
from django.core.management import call_command
from apps.accounts.models import User
from apps.complaints.models import Complaint, ComplaintCategory


@pytest.mark.django_db
def test_seed_demo_data_command_populates_environment():
    call_command("seed_demo_data")
    assert User.objects.count() >= 10
    assert ComplaintCategory.objects.count() >= 11
    assert Complaint.objects.count() >= 5
    # Idempotency check
    call_command("seed_demo_data")
    assert ComplaintCategory.objects.count() >= 11

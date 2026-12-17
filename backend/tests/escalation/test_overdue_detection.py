from datetime import timedelta
import pytest
from django.utils import timezone
from apps.escalation.services import process_overdue_complaints


@pytest.mark.django_db
def test_overdue_complaint_detected_and_marked(complaint):
    complaint.expected_resolution_at = timezone.now() - timedelta(hours=3)
    complaint.save(update_fields=["expected_resolution_at"])
    count = process_overdue_complaints()
    assert count == 1
    complaint.refresh_from_db()
    assert complaint.is_overdue is True
    assert complaint.escalation_level == 1

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse


@pytest.mark.django_db
def test_other_citizen_cannot_upload_to_foreign_complaint(
    auth_client, other_citizen, complaint, settings, tmp_path
):
    settings.MEDIA_ROOT = tmp_path
    img = SimpleUploadedFile("test.png", b"\x89PNG\r\n\x1a\n", content_type="image/png")
    client = auth_client(other_citizen)
    res = client.post(
        reverse("documents-list"),
        {"complaint": complaint.id, "attachment_type": "COMPLAINT_PHOTO", "file": img},
        format="multipart",
    )
    assert res.status_code == 403

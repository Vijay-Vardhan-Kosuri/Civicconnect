import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse


@pytest.mark.django_db
def test_upload_rejects_disallowed_mime_type(auth_client, citizen, complaint, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    exe = SimpleUploadedFile("malware.exe", b"MZ...", content_type="application/x-msdownload")
    client = auth_client(citizen)
    res = client.post(
        reverse("documents-list"),
        {"complaint": complaint.id, "attachment_type": "SUPPORTING_DOC", "file": exe},
        format="multipart",
    )
    assert res.status_code == 400

import re

import pytest


@pytest.mark.django_db
def test_password_reset_flow(api, citizen, mailoutbox):
    response = api.post("/api/v1/auth/password-reset/", {"email": citizen.email}, format="json")
    assert response.status_code == 200
    assert len(mailoutbox) == 1
    match = re.search(r"/reset-password/([^/]+)/(\S+)", mailoutbox[0].body)
    assert match, "reset link missing from email"
    uid, token = match.group(1), match.group(2)
    response = api.post(
        "/api/v1/auth/password-reset/confirm/",
        {"uid": uid, "token": token, "password": "New-strong-pass-456"},
        format="json",
    )
    assert response.status_code == 200
    citizen.refresh_from_db()
    assert citizen.check_password("New-strong-pass-456")


@pytest.mark.django_db
def test_password_reset_unknown_email_sends_nothing(api, mailoutbox):
    response = api.post("/api/v1/auth/password-reset/", {"email": "nobody@example.invalid"}, format="json")
    assert response.status_code == 200
    assert len(mailoutbox) == 0


@pytest.mark.django_db
def test_password_reset_rejects_bad_token(api, citizen):
    response = api.post(
        "/api/v1/auth/password-reset/confirm/",
        {"uid": "abc", "token": "bad-token", "password": "New-strong-pass-456"},
        format="json",
    )
    assert response.status_code == 400
    citizen.refresh_from_db()
    assert citizen.check_password("A-strong-test-pass-123")

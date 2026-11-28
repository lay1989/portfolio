from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime

from conftest import create_owner, token


def _owner_cookie_expiry(response):
    for header in response.headers.getlist("Set-Cookie"):
        if header.startswith("portfolio_owner="):
            for part in header.split(";"):
                name, _, value = part.strip().partition("=")
                if name.lower() == "expires":
                    return parsedate_to_datetime(value)
    return None


def test_sign_in_lasts_days_not_hours(app, client):
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(days=14)
    csrf = token(client.get("/admin/setup"))
    response = client.post(
        "/admin/setup",
        data={
            "csrf_token": csrf,
            "username": "test-owner",
            "password": "test-only-password-for-isolated-database",
        },
    )
    expiry = _owner_cookie_expiry(response)
    assert expiry is not None, "sign-in cookie must persist across browser restarts"
    assert expiry - datetime.now(UTC) > timedelta(days=13)


def test_form_token_stays_valid_past_two_hours(app, client, monkeypatch):
    assert app.config["WTF_CSRF_TIME_LIMIT"] is None
    create_owner(client)
    csrf = token(client.get("/admin/"))
    real_time = __import__("time").time
    monkeypatch.setattr("itsdangerous.timed.time.time", lambda: real_time() + 3 * 3600)
    # A page left open for 3 hours can still submit (here: sign out cleanly).
    response = client.post("/admin/logout", data={"csrf_token": csrf})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin/login")

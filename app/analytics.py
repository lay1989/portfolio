"""Cookie-free page-view and click counting, plus the owner's Visitors page."""

import json
from urllib.parse import urlsplit

from flask import Blueprint, current_app, render_template, request
from flask_login import current_user, login_required

from .admin import admin
from .extensions import csrf
from .services.analytics import VISITOR_RANGES, record, report

analytics = Blueprint("analytics", __name__)


@analytics.post("/api/hit")
@csrf.exempt
def hit():
    """Beacon sink. Always 204, so the response never reveals what was kept."""
    if (
        current_user.is_authenticated  # the owner's own visits are not counted
        or (request.content_length or 0) > 2048
        or request.headers.get("Sec-Fetch-Site", "same-origin")
        not in {"same-origin", "none"}
    ):
        return "", 204
    try:
        payload = json.loads(request.get_data(cache=False, as_text=True) or "{}")
    except ValueError:
        return "", 204
    own_host = (urlsplit(current_app.config["SITE_URL"]).hostname or "").lower()
    record(
        payload, request.remote_addr, request.headers.get("User-Agent", ""), own_host
    )
    return "", 204


@admin.get("/visitors")
@login_required
def visitors():
    range_key = request.args.get("range", "30")
    if range_key not in VISITOR_RANGES:
        range_key = "30"
    return render_template(
        "admin/visitors.html", data=report(range_key), ranges=VISITOR_RANGES
    )

import json

from app.extensions import db
from app.models import AnalyticsEvent, AnalyticsSalt

BROWSER = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)


def hit(client, payload, agent=BROWSER, **headers):
    return client.post(
        "/api/hit",
        data=json.dumps(payload),
        content_type="application/json",
        headers={"User-Agent": agent, **headers},
        environ_base={"REMOTE_ADDR": "203.0.113.9"},
    )


def events(app):
    with app.app_context():
        return db.session.scalars(db.select(AnalyticsEvent).order_by(AnalyticsEvent.id)).all()


def test_view_and_click_are_counted_without_ip_or_cookie(app, client):
    response = hit(client, {"k": "view", "p": "/blog.html?utm_x=1#top", "r": "https://www.google.com/search?q=secret"})
    assert response.status_code == 204
    assert "Set-Cookie" not in response.headers
    hit(client, {"k": "click", "p": "/", "l": "Book a call", "t": "cal.com"})
    view, click = events(app)
    assert (view.kind, view.path, view.source, view.device, view.browser) == (
        "view", "/blog.html", "Google", "Phone", "Safari",
    )
    assert (click.label, click.target) == ("Book a call", "cal.com")
    assert view.visitor == click.visitor and len(view.visitor) == 16
    stored = json.dumps([[getattr(e, c.name) for c in AnalyticsEvent.__table__.columns] for e in (view, click)])
    assert "203.0.113.9" not in stored and "secret" not in stored and "iPhone" not in stored


def test_bots_admin_pages_unknown_paths_and_cross_site_posts_are_ignored(app, client):
    hit(client, {"k": "view", "p": "/"}, agent="Googlebot/2.1 (+http://www.google.com/bot.html)")
    hit(client, {"k": "view", "p": "/admin/"})
    hit(client, {"k": "view", "p": "/robots.txt"})
    hit(client, {"k": "view", "p": "/"}, **{"Sec-Fetch-Site": "cross-site"})
    hit(client, {"k": "nonsense", "p": "/"})
    assert events(app) == []


def test_owner_visits_are_not_counted(app, owner):
    assert hit(owner, {"k": "view", "p": "/"}).status_code == 204
    assert events(app) == []


def test_daily_salt_rotates_and_old_salts_are_deleted(app, client):
    with app.app_context():
        db.session.add(AnalyticsSalt(day="2000-01-01", salt="old"))
        db.session.commit()
    hit(client, {"k": "view", "p": "/"})
    with app.app_context():
        assert [s.day for s in db.session.scalars(db.select(AnalyticsSalt))] != ["2000-01-01"]
        assert db.session.get(AnalyticsSalt, "2000-01-01") is None


def test_visitors_page_reports_totals_sources_and_clicks(app, owner):
    visitor = app.test_client()
    for path, ref in (("/", "https://www.linkedin.com/feed"), ("/blog.html", ""), ("/", "")):
        hit(visitor, {"k": "view", "p": path, "r": ref})
    hit(visitor, {"k": "click", "p": "/", "l": "Email me", "t": "Email"})
    response = owner.get("/admin/visitors?range=7")
    text = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "no-store" in response.headers["Cache-Control"]
    assert "noindex" in response.headers["X-Robots-Tag"]
    assert "LinkedIn" in text and "Direct" in text and "Email me" in text
    assert '<span class="admin-stat__value">3</span>' in text  # page views
    assert '<span class="admin-stat__value">1</span>' in text  # one visitor, one click
    assert visitor.get("/admin/visitors").status_code == 302


def test_overview_shows_visits_and_counts_without_visits(owner):
    text = owner.get("/admin/").get_data(as_text=True)
    assert "Visitors, last 14 days" in text and "Counting has started" in text


def test_public_pages_load_the_counter(client):
    assert "/public/js/stats.js" in client.get("/").get_data(as_text=True)

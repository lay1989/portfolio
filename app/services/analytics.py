"""Cookie-free, first-party visitor counting.

What is stored per event: the page path, a traffic source name (e.g. "Google"),
device class, browser family, and for clicks a short label and target host.
A visitor is a 16-hex code hashed from a random salt that rotates daily, plus
IP and user agent; the salt for previous days is deleted, so codes cannot be
reversed or linked across days. No IP, cookie, full referrer URL or query
string is ever written.
"""

import hashlib
import random
import re
import secrets
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from flask import current_app
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import AnalyticsEvent, AnalyticsSalt, Entry, Inquiry

RETENTION_DAYS = 400
DAILY_EVENTS_PER_VISITOR = 300
BOT = re.compile(
    r"bot|crawl|spider|slurp|preview|headless|lighthouse|pagespeed|monitor|"
    r"uptime|python|curl|wget|httpclient|okhttp|java/|go-http|axios|node-fetch|"
    r"facebookexternalhit|embedly|whatsapp|telegram|discord|bingpreview",
    re.I,
)
PAGE_ENDPOINTS = {
    "public.home",
    "public.projects",
    "public.blog",
    "public.tools",
    "public.guides",
    "public.project",
    "public.article",
    "public.tool",
    "public.guide",
}
SOURCES = (
    (re.compile(r"(^|\.)google\."), "Google"),
    (re.compile(r"(^|\.)bing\.com$"), "Bing"),
    (re.compile(r"(^|\.)duckduckgo\.com$"), "DuckDuckGo"),
    (re.compile(r"(^|\.)yahoo\."), "Yahoo"),
    (re.compile(r"(^|\.)(linkedin\.com|lnkd\.in)$"), "LinkedIn"),
    (re.compile(r"(^|\.)(t\.co|twitter\.com|x\.com)$"), "X (Twitter)"),
    (re.compile(r"(^|\.)(facebook\.com|fb\.com|fb\.me)$"), "Facebook"),
    (re.compile(r"(^|\.)instagram\.com$"), "Instagram"),
    (re.compile(r"(^|\.)github\.com$"), "GitHub"),
    (re.compile(r"(^|\.)reddit\.com$"), "Reddit"),
    (re.compile(r"(^|\.)youtube\.com$|(^|\.)youtu\.be$"), "YouTube"),
    (re.compile(r"(^|\.)(chatgpt\.com|openai\.com)$"), "ChatGPT"),
    (re.compile(r"(^|\.)perplexity\.ai$"), "Perplexity"),
    (re.compile(r"(^|\.)claude\.ai$"), "Claude"),
)


def timezone():
    return ZoneInfo(current_app.config["ANALYTICS_TIMEZONE"])


def today():
    return datetime.now(timezone()).date()


def _clean(value, limit):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", str(value or "")).strip()[:limit]


def device_for(agent):
    if re.search(
        r"ipad|tablet|kindle|silk|playbook|(android(?!.*mobile))", agent, re.I
    ):
        return "Tablet"
    if re.search(r"mobi|iphone|ipod|android|phone", agent, re.I):
        return "Phone"
    return "Desktop"


def browser_for(agent):
    for pattern, name in (
        (r"edg/", "Edge"),
        (r"opr/|opera", "Opera"),
        (r"samsungbrowser", "Samsung Internet"),
        (r"firefox|fxios", "Firefox"),
        (r"chrome|crios", "Chrome"),
        (r"safari", "Safari"),
    ):
        if re.search(pattern, agent, re.I):
            return name
    return "Other"


def source_for(referrer, campaign, own_host):
    campaign = _clean(campaign, 40).lower()
    if campaign:
        return campaign.capitalize() if campaign.isalpha() else campaign
    host = (urlsplit(referrer or "").hostname or "").lower().removeprefix("www.")
    if not host or host == own_host.removeprefix("www."):
        return "Direct"
    for pattern, name in SOURCES:
        if pattern.search(host):
            return name
    return host[:60]


def page_path(raw):
    """Accept only paths that resolve to a public page; drop query and fragment."""
    path = urlsplit(_clean(raw, 300)).path or "/"
    if not path.startswith("/") or path.startswith("/admin"):
        return None
    try:
        endpoint, _ = current_app.url_map.bind("localhost").match(path, method="GET")
    except Exception:
        return None
    if endpoint not in PAGE_ENDPOINTS:
        return None
    return "/" if path == "/index.html" else path


def _salt(day_key):
    salt = db.session.get(AnalyticsSalt, day_key)
    if salt:
        return salt.salt
    db.session.execute(db.delete(AnalyticsSalt).where(AnalyticsSalt.day != day_key))
    db.session.add(AnalyticsSalt(day=day_key, salt=secrets.token_hex(32)))
    try:
        db.session.commit()
    except IntegrityError:  # another worker created it first
        db.session.rollback()
    return db.session.get(AnalyticsSalt, day_key).salt


def record(payload, remote_addr, agent, own_host):
    """Store one event. Returns False when it is ignored (bot, bad path, flood)."""
    agent = agent or ""
    if not agent or BOT.search(agent) or not isinstance(payload, dict):
        return False
    kind = payload.get("k")
    if kind not in {"view", "click"}:
        return False
    path = page_path(payload.get("p"))
    if path is None:
        return False
    day_key = today().isoformat()
    visitor = hashlib.sha256(
        f"{_salt(day_key)}|{remote_addr or ''}|{agent}".encode()
    ).hexdigest()[:16]
    seen_today = db.session.scalar(
        db.select(db.func.count())
        .select_from(AnalyticsEvent)
        .where(AnalyticsEvent.day == day_key, AnalyticsEvent.visitor == visitor)
    )
    if seen_today >= DAILY_EVENTS_PER_VISITOR:
        return False
    label = target = ""
    if kind == "click":
        label = _clean(payload.get("l"), 80)
        target = _clean(payload.get("t"), 200)
        if not label and not target:
            return False
    db.session.add(
        AnalyticsEvent(
            created_at=int(time.time()),
            day=day_key,
            kind=kind,
            path=path,
            visitor=visitor,
            source=source_for(payload.get("r"), payload.get("s"), own_host),
            device=device_for(agent),
            browser=browser_for(agent),
            label=label,
            target=target,
        )
    )
    if random.random() < 0.002:
        cutoff = int(time.time()) - RETENTION_DAYS * 86400
        db.session.execute(
            db.delete(AnalyticsEvent).where(AnalyticsEvent.created_at < cutoff)
        )
    db.session.commit()
    return True


# ---- Reporting ---------------------------------------------------------------

RANGES = {"7": 7, "14": 14, "30": 30, "90": 90}
VISITOR_RANGES = ("7", "30", "90")


def _days(start, end):
    return [
        (start + timedelta(days=i)).isoformat() for i in range((end - start).days + 1)
    ]


def _titles():
    titles = {"/": "Home"}
    for path, draft in db.session.execute(db.select(Entry.path, Entry.draft)):
        titles[path] = (draft or {}).get("title") or path
    for name, page in (current_app.config.get("LEGACY_PAGES") or {}).items():
        title = (page or {}).get("title", "").split(" | ")[0]
        if title:
            titles.setdefault("/" + name, title)
    names = {
        "/projects.html": "Projects",
        "/blog.html": "Blog",
        "/tools.html": "Tools",
        "/guides.html": "Guides",
    }
    titles.update(names)
    return titles


def _change(now, before):
    if not before:
        return None
    return round((now - before) / before * 100)


def report(range_key="30", end=None):
    span = RANGES.get(range_key, 30)
    end = end or today()
    start = end - timedelta(days=span - 1)
    prev_start, prev_end = start - timedelta(days=span), start - timedelta(days=1)
    rows = db.session.execute(
        db.select(
            AnalyticsEvent.day,
            AnalyticsEvent.kind,
            AnalyticsEvent.path,
            AnalyticsEvent.visitor,
            AnalyticsEvent.source,
            AnalyticsEvent.device,
            AnalyticsEvent.browser,
            AnalyticsEvent.label,
            AnalyticsEvent.target,
        ).where(AnalyticsEvent.day.between(prev_start.isoformat(), end.isoformat()))
    ).all()
    current = [r for r in rows if r.day >= start.isoformat()]
    previous = [r for r in rows if r.day < start.isoformat()]

    def totals(events):
        views = [e for e in events if e.kind == "view"]
        return {
            "views": len(views),
            "visitors": len({(e.day, e.visitor) for e in views}),
            "clicks": sum(1 for e in events if e.kind == "click"),
        }

    now_t, prev_t = totals(current), totals(previous)
    zone = timezone()

    def inquiries(a, b):
        lo = datetime.combine(a, datetime.min.time(), zone)
        hi = datetime.combine(b + timedelta(days=1), datetime.min.time(), zone)
        return (
            db.session.scalar(
                db.select(db.func.count())
                .select_from(Inquiry)
                .where(
                    Inquiry.spam_reason.is_(None),
                    Inquiry.created_at >= lo,
                    Inquiry.created_at < hi,
                )
            )
            or 0
        )

    now_t["inquiries"], prev_t["inquiries"] = (
        inquiries(start, end),
        inquiries(prev_start, prev_end),
    )
    daily_views, daily_visitors = Counter(), defaultdict(set)
    for e in current:
        if e.kind == "view":
            daily_views[e.day] += 1
            daily_visitors[e.day].add(e.visitor)
    series = [
        {
            "day": d,
            "label": date.fromisoformat(d).strftime("%d %b"),
            "views": daily_views[d],
            "visitors": len(daily_visitors[d]),
        }
        for d in _days(start, end)
    ]
    peak = max((s["views"] for s in series), default=0)
    titles = _titles()

    def ranked(key, events, limit=8):
        views, people = Counter(), defaultdict(set)
        for e in events:
            views[key(e)] += 1
            people[key(e)].add((e.day, e.visitor))
        top = max(views.values(), default=0) or 1
        return [
            {
                "name": name,
                "views": count,
                "visitors": len(people[name]),
                "share": round(count / top * 100),
            }
            for name, count in views.most_common(limit)
        ]

    views = [e for e in current if e.kind == "view"]
    clicks = [e for e in current if e.kind == "click"]
    pages = ranked(lambda e: e.path, views, 10)
    for page in pages:
        page["title"] = titles.get(page["name"], page["name"])
    click_rows = ranked(lambda e: (e.label or e.target, e.target), clicks, 10)
    for row in click_rows:
        row["label"], row["target"] = row.pop("name")
    return {
        "range": str(span),
        "start": start,
        "end": end,
        "totals": now_t,
        "change": {k: _change(now_t[k], prev_t[k]) for k in now_t},
        "series": series,
        "peak": peak,
        "pages": pages,
        "sources": ranked(lambda e: e.source, views),
        "devices": ranked(lambda e: e.device, views, 3),
        "browsers": ranked(lambda e: e.browser, views, 6),
        "clicks": click_rows,
        "has_data": bool(rows),
    }


def views_by_path(days=30):
    since = (today() - timedelta(days=days - 1)).isoformat()
    return dict(
        db.session.execute(
            db.select(AnalyticsEvent.path, db.func.count())
            .where(AnalyticsEvent.kind == "view", AnalyticsEvent.day >= since)
            .group_by(AnalyticsEvent.path)
        ).all()
    )

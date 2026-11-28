"""Bounded copy fields; layout, design values and code remain authored sources."""

import re
from copy import deepcopy
from urllib.parse import urlsplit

import nh3
from flask import current_app, g

from ..extensions import db
from ..models import ManagedPage, PageRevision
from .content import ContentError, safe_web_url
from .home_sections import repeat_field, sections_for, validate_sections
from .seo import VISIBILITY_FIELD


def clean_inline(value):
    return nh3.clean(
        value, tags={"strong", "em", "br"}, attributes={}, strip_comments=True
    )


GUIDES_PAGE_FIELDS = [
    {
        "key": "heading",
        "label": "Heading",
        "group": "Introduction",
        "type": "text",
        "limit": 180,
        "default": "Guides that save you a step.",
    },
    {
        "key": "accent",
        "label": "Accent line",
        "group": "Introduction",
        "type": "text",
        "limit": 180,
        "default": "Free, short and to the point.",
    },
    {
        "key": "intro",
        "label": "Introduction",
        "group": "Introduction",
        "type": "text",
        "limit": 1000,
        "multiline": True,
        "default": "Free, practical guides for small businesses: short checklists and walkthroughs you can use today, in plain words.",
    },
    {
        "key": "seo_title",
        "label": "Search title",
        "group": "Search appearance",
        "type": "text",
        "limit": 200,
        "default": "Free Guides for Small Businesses | Lay Shah",
    },
    {
        "key": "seo_description",
        "label": "Search description",
        "group": "Search appearance",
        "type": "text",
        "limit": 500,
        "multiline": True,
        "default": "Free one-page checklists and practical guides for small businesses: websites, AI and the everyday tools that take work off your team.",
    },
]


ABOUT_PAGE_FIELDS = [
    {
        "key": "heading",
        "label": "Page heading",
        "group": "About page",
        "type": "text",
        "limit": 120,
        "default": "About Lay Shah",
    },
    {
        "key": "intro",
        "label": "Introduction",
        "group": "About page",
        "type": "text",
        "limit": 600,
        "multiline": True,
        "default": "I'm Lay Shah, a freelance web developer. I design and build websites, web apps and AI automations for businesses and founders, and I handle the whole build myself: design, frontend and backend.",
    },
    {
        "key": "body",
        "label": "More about you",
        "group": "About page",
        "type": "text",
        "limit": 4000,
        "multiline": True,
        "hint": "Leave an empty line between paragraphs.",
        "default": (
            "When you work with me, the person you talk to is the person making the "
            "decisions and writing the code. There is no account manager in between, "
            "and no handover to someone you have never met.\n\n"
            "My work ranges from a five-page website for a tyre-retreading business to "
            "a fabric catalogue system and a campaign platform for brands and creators. "
            "Each project starts with the same question: what should this make easier "
            "for your customers or your team?\n\n"
            "I also write about building and running websites, and keep a list of "
            "useful tools and free guides for small businesses on this site."
        ),
    },
    {
        "key": "faq_heading",
        "label": "Questions section heading",
        "group": "Questions people ask",
        "type": "text",
        "limit": 120,
        "default": "Questions people ask before we start",
        "optional": True,
    },
    {
        "key": "faq.1.question",
        "label": "Question 1",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'What do you build?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.1.answer",
        "label": "Answer 1",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'Websites and online shops, web apps, dashboards and admin tools, and AI automations that take repetitive work off your team. With AI, a person always approves anything that reaches a customer.',
        "optional": True,
    },
    {
        "key": "faq.2.question",
        "label": "Question 2",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'How does a project start?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.2.answer",
        "label": "Answer 2",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'With a short brief or a 30-minute call about your audience, the problem and what a useful result looks like. Nothing is built until we have agreed the scope and timeline.',
        "optional": True,
    },
    {
        "key": "faq.3.question",
        "label": "Question 3",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'Will I own the website and its code?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.3.answer",
        "label": "Answer 3",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'Yes. At handover you get the code, access to every account it runs on, and a walkthrough of how it all fits together.',
        "optional": True,
    },
    {
        "key": "faq.4.question",
        "label": "Question 4",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'What happens after launch?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.4.answer",
        "label": "Answer 4",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'Before launch we agree what support you need afterwards, from occasional updates to new features, so you know who looks after the site and how.',
        "optional": True,
    },
    {
        "key": "faq.5.question",
        "label": "Question 5",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'Do you work remotely?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.5.answer",
        "label": "Answer 5",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'Yes. Everything runs over email, calls and shared documents, so we can work together wherever you are.',
        "optional": True,
    },
    {
        "key": "faq.6.question",
        "label": "Question 6",
        "group": "Questions people ask",
        "type": "text",
        "limit": 160,
        "default": 'How quickly do you reply?',
        "optional": True,
        "hint": "Leave the question empty to hide it.",
    },
    {
        "key": "faq.6.answer",
        "label": "Answer 6",
        "group": "Questions people ask",
        "type": "text",
        "limit": 800,
        "multiline": True,
        "default": 'Usually within one business day. If you would rather talk, you can book a 30-minute call straight away.',
        "optional": True,
    },
    {
        "key": "seo_title",
        "label": "Search title",
        "group": "Search appearance",
        "type": "text",
        "limit": 200,
        "default": "About Lay Shah | Freelance Web Developer",
    },
    {
        "key": "seo_description",
        "label": "Search description",
        "group": "Search appearance",
        "type": "text",
        "limit": 500,
        "multiline": True,
        "default": "Lay Shah is a freelance web developer who designs and builds websites, web apps and AI automations for businesses and founders.",
    },
]

# Defaults live in code, not data/site.json, so a code deployment carries them.
PROFILE_DEFAULTS = {
    "jobTitle": "Freelance web developer",
    "profiles": (
        "https://www.linkedin.com/in/lay-shah-a688661b5/\n"
        "https://github.com/lay1989\n"
        "https://www.instagram.com/layshah.dev/\n"
        "https://www.threads.com/@layshah.dev\n"
        "https://www.upwork.com/freelancers/~01831b9c4e36c1cae5"
    ),
}

PROFILE_NAMES = (
    ("linkedin.com", "LinkedIn"),
    ("github.com", "GitHub"),
    ("instagram.com", "Instagram"),
    ("threads.com", "Threads"),
    ("threads.net", "Threads"),
    ("upwork.com", "Upwork"),
    ("x.com", "X"),
    ("twitter.com", "X"),
    ("youtube.com", "YouTube"),
    ("dev.to", "DEV"),
    ("medium.com", "Medium"),
    ("behance.net", "Behance"),
    ("dribbble.com", "Dribbble"),
)


def profile_links(site):
    """The owner's profile links as [{url, label}], from the contact settings."""
    links = []
    for url in str(site.get("profiles", "")).splitlines():
        url = url.strip()
        if not url:
            continue
        host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
        label = next(
            (
                name
                for domain, name in PROFILE_NAMES
                if host == domain or host.endswith("." + domain)
            ),
            host,
        )
        links.append({"url": url, "label": label})
    return links


def fields_for(key):
    if key == "guides":
        # Guides have no static source page to read defaults from.
        return [*GUIDES_PAGE_FIELDS, VISIBILITY_FIELD]
    if key == "homepage":
        return [*current_app.config["HOMEPAGE_FIELDS"], VISIBILITY_FIELD]
    if key in current_app.config["COLLECTION_FIELDS"]:
        return [*current_app.config["COLLECTION_FIELDS"][key], VISIBILITY_FIELD]
    if key == "branding":
        from .branding import fields

        return fields()
    if key == "contact":
        site = current_app.config["SITE_CONTENT"]
        return [
            {
                "key": name,
                "label": label,
                "group": group,
                "type": kind,
                "limit": limit,
                "default": str(site.get(name, PROFILE_DEFAULTS.get(name, ""))),
                "multiline": name in ("replyNote", "profiles"),
                "hint": hint,
            }
            for name, label, kind, limit, group, hint in (
                ("email", "Contact email", "email", 254, "Shared contact details", ""),
                (
                    "bookingUrl",
                    "Booking link",
                    "url",
                    1000,
                    "Shared contact details",
                    "",
                ),
                (
                    "callMinutes",
                    "Call length in minutes",
                    "number",
                    3,
                    "Shared contact details",
                    "",
                ),
                (
                    "availability",
                    "Availability message",
                    "text",
                    240,
                    "Shared contact details",
                    "",
                ),
                (
                    "replyNote",
                    "Reply time and contact note",
                    "text",
                    500,
                    "Shared contact details",
                    "",
                ),
                (
                    "jobTitle",
                    "What you do",
                    "text",
                    120,
                    "Your profiles",
                    "Short, for search engines, for example: Freelance web developer.",
                ),
                (
                    "profiles",
                    "Profile links",
                    "profiles",
                    2000,
                    "Your profiles",
                    (
                        "One full link per line: LinkedIn, GitHub, Instagram and so on. "
                        "They appear in the footer and the About page, and tell search "
                        "engines these accounts belong to you. Up to 10."
                    ),
                ),
            )
        ]
    if key == "about":
        return [*ABOUT_PAGE_FIELDS, VISIBILITY_FIELD]
    raise ContentError("Unknown page.")


def defaults(key):
    return {
        field["key"]: clean_inline(field["default"])
        if field["type"] == "inline"
        else field["default"]
        for field in fields_for(key)
    }


def seed_pages():
    for key in (
        "homepage",
        "contact",
        "branding",
        "projects",
        "blog",
        "tools",
        "guides",
        "about",
    ):
        if db.session.get(ManagedPage, key) is None:
            payload = defaults(key)
            db.session.add(
                ManagedPage(key=key, draft=payload, published=deepcopy(payload))
            )
            db.session.flush()
            db.session.add(
                PageRevision(page_key=key, payload=deepcopy(payload), action="import")
            )


def published_page(key):
    # Per-request cache only; publishing is visible on the next request.
    cache = g.setdefault("published_pages", {})
    if key not in cache:
        page = db.session.get(ManagedPage, key)
        cache[key] = {**defaults(key), **(page.published if page else {})}
    return cache[key]


def site_values(override=None):
    site = {
        **current_app.config["SITE_CONTENT"],
        **(override if override is not None else published_page("contact")),
    }
    site["callMinutes"] = int(site["callMinutes"])
    return site


def validate_page(key, payload, publishing=False):
    result = defaults(key)
    sections = sections_for(payload, result) if key == "homepage" else {}
    hidden_groups = {
        label
        for label, kind in (
            ("Services", "services"),
            ("How I work", "process"),
            ("Reviews", "reviews"),
        )
        if key == "homepage" and not sections[kind]
    }
    for field in fields_for(key):
        name = field["key"]
        value = str(payload.get(name, result[name])).strip()
        if len(value) > field["limit"]:
            raise ContentError(
                f"{field['label']}: use at most {field['limit']} characters."
            )
        if field["type"] == "inline":
            value = clean_inline(value)
        if (
            key == "contact"
            or publishing
            and not repeat_field(name)
            and not (key == "branding" and field["group"] == "Navigation")
            and field["group"] not in hidden_groups
            and not field.get("optional")
        ) and not re.sub(r"<[^>]*>", "", value).strip():
            raise ContentError(f"{field['label']}: add text before publishing.")
        if field["type"] == "visibility" and value not in ("index", "noindex"):
            raise ContentError("Choose whether search engines should index this page.")
        if field["type"] == "email" and not re.fullmatch(
            r"[^\s@]+@[^\s@]+\.[^\s@]+", value
        ):
            raise ContentError("Add a valid contact email.")
        if field["type"] == "url" and not safe_web_url(value):
            raise ContentError(
                "Add a complete HTTP(S) booking link without login details."
            )
        if field["type"] == "profiles":
            lines = [line.strip() for line in value.splitlines() if line.strip()]
            if len(lines) > 10 or not all(safe_web_url(line) for line in lines):
                raise ContentError(
                    "Profile links: use up to 10 complete HTTP(S) links, one per line."
                )
            value = "\n".join(lines)
        if field["type"] == "number" and (
            not value.isascii() or not value.isdigit() or not 1 <= int(value) <= 180
        ):
            raise ContentError("Choose a call length between 1 and 180 minutes.")
        result[name] = value
    if key == "branding":
        from .branding import validate_navigation

        validate_navigation(result)
        if "brand_media" in payload:
            result["brand_media"] = deepcopy(payload["brand_media"])
        from .branding_media import prepare_brand_media

        prepare_brand_media(result, publishing)
    if key == "homepage":
        if payload.get("sections_version", 1) != 1:
            raise ContentError("This homepage section format is not supported.")
        sections = validate_sections(sections, publishing, clean_inline)
        if any(name in payload for name in ("services", "process", "reviews")):
            result = {
                name: value for name, value in result.items() if not repeat_field(name)
            }
            result.update(sections, sections_version=1)
    return result

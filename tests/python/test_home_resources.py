"""Homepage Free resources (Guides and Tools) and Field notes (articles): the owner's
picks come first, empty positions fill themselves, and only published entries show."""
import re
from copy import deepcopy

from app.extensions import db
from app.models import Entry, EntryAddress
from test_publishing import homepage_form


def section(text, identity):
    marker = f'<section id="{identity}"'
    return text.split(marker, 1)[1].split("</section>", 1)[0] if marker in text else ""


def add_entry(app, kind, title, *, published=True, position=0, featured=None, **extra):
    prefix = {"guide": "/guides/", "tool": "/tools/", "post": "/blog-"}[kind]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    path = f"{prefix}{slug}.html"
    data = {
        "title": title,
        "summary": f"Summary of {title}.",
        "category": "Checklists",
        "seo_title": title,
        "seo_description": "Test content.",
        **extra,
    }
    with app.app_context():
        entry = Entry(
            kind=kind,
            slug=slug,
            path=path,
            position=position,
            featured_position=featured,
            draft=deepcopy(data),
            published=data if published else None,
        )
        db.session.add(entry)
        db.session.flush()
        db.session.add(EntryAddress(path=path, entry_id=entry.id))
        db.session.commit()
        return entry.id


def clear_kind(app, kind):
    with app.app_context():
        for entry in db.session.scalars(db.select(Entry).where(Entry.kind == kind)):
            entry.published = None
        db.session.commit()


def test_resources_show_guides_and_tools_side_by_side(client, app):
    first = add_entry(app, "guide", "Launch checklist", position=0, format="PDF")
    second = add_entry(app, "guide", "Order checklist", position=1)
    add_entry(app, "guide", "Private guide", published=False, position=2)
    resources = section(client.get("/").get_data(as_text=True), "resources")
    assert re.findall(r'data-guide="([^"]+)"', resources) == [first, second]
    assert len(re.findall(r'data-tool="([^"]+)"', resources)) == 3
    assert ">Guides</h3>" in resources and ">Tools</h3>" in resources
    assert "Free resources<br><span>to use today.</span>" in resources
    assert "Private guide" not in resources
    assert 'href="/guides.html"' in resources and 'href="/tools.html"' in resources
    assert "home-resources-grid--single" not in resources
    assert "<span>PDF</span>" in resources


def test_resources_picks_come_first_then_fill(owner, app):
    ids = [add_entry(app, "guide", f"Guide {n}", position=n) for n in range(4)]
    form = homepage_form(owner)
    form.update({"guide.0": ids[3], "guide.2": ids[1]})
    assert owner.post("/admin/homepage", data=form).status_code == 302
    resources = section(owner.get("/").get_data(as_text=True), "resources")
    assert re.findall(r'data-guide="([^"]+)"', resources) == [ids[3], ids[1], ids[0]]
    admin = owner.get("/admin/homepage").get_data(as_text=True)
    assert "<legend" in admin and ">Guides</legend>" in admin
    assert "Fill automatically" in admin


def test_resources_hide_without_guides_or_tools(client, app):
    clear_kind(app, "tool")
    assert '<section id="resources"' not in client.get("/").get_data(as_text=True)
    add_entry(app, "guide", "Only guide")
    resources = section(client.get("/").get_data(as_text=True), "resources")
    assert "Only guide" in resources and ">Tools</h3>" not in resources
    assert "home-resources-grid--single" in resources


def test_field_notes_fill_with_newest_articles(owner, app):
    with app.app_context():
        for entry in db.session.scalars(db.select(Entry).where(Entry.kind == "post")):
            entry.featured_position = None
        db.session.commit()
    newest = add_entry(app, "post", "Newest article", date="2099-01-02", position=99)
    older = add_entry(app, "post", "Older article", date="2099-01-01", position=98)
    add_entry(app, "post", "Unpublished article", date="2099-12-31", published=False)
    writing = section(owner.get("/").get_data(as_text=True), "latest-posts")
    posts = re.findall(r'data-post="([^"]+)"', writing)
    assert posts[:2] == [newest, older] and len(posts) == 3
    assert "Unpublished article" not in writing
    form = homepage_form(owner)
    form["post.0"] = older
    assert owner.post("/admin/homepage", data=form).status_code == 302
    writing = section(owner.get("/").get_data(as_text=True), "latest-posts")
    assert re.findall(r'data-post="([^"]+)"', writing)[:2] == [older, newest]

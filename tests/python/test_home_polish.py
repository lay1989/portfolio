"""Homepage polish: the client row, the optional availability line, the contact form's
need chips and the framed Work screenshots."""
import re
from copy import deepcopy

from app.extensions import db
from app.models import Entry, EntryAddress, Inquiry
from test_contact_spam import send, spam_filter  # noqa: F401  (fixture)
from test_pages_and_collections import page_form


def publish(owner, app, **values):
    response = owner.post(
        "/admin/pages/homepage", data=page_form(owner, app, action="publish", **values)
    )
    assert response.status_code == 302, response.get_data(as_text=True)[:400]


def project(app, title, live_url=""):
    data = {
        "title": title,
        "summary": "A client project.",
        "category": "Web Design",
        "seo_title": title,
        "seo_description": "Test content.",
        "liveUrl": live_url,
    }
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    with app.app_context():
        entry = Entry(
            kind="project",
            slug=slug,
            path=f"/projects/{slug}.html",
            position=0,
            featured_position=None,
            draft=deepcopy(data),
            published=data,
        )
        db.session.add(entry)
        db.session.flush()
        db.session.add(EntryAddress(path=entry.path, entry_id=entry.id))
        db.session.commit()
        return entry.path


def clients(text):
    return text.split('class="home-clients"', 1)[1].split("</div>", 1)[0] if 'class="home-clients"' in text else ""


def test_client_names_link_to_matching_case_studies(owner, app):
    path = project(app, "Fixture Client Ltd")
    publish(owner, app, **{"clients.names": "fixture client ltd, Someone Else", "clients.label": "Built for"})
    row = clients(owner.get("/").get_data(as_text=True))
    assert f'<a href="{path}">fixture client ltd</a>' in row
    assert "<span>Someone Else</span>" in row
    assert ">Built for</p>" in row


def test_client_row_and_availability_hide_when_empty(owner, app):
    publish(owner, app, **{"clients.names": "", "hero.availability": ""})
    text = owner.get("/").get_data(as_text=True)
    assert 'class="home-clients"' not in text and 'class="availability' not in text
    publish(owner, app, **{"hero.availability": "Taking on new projects from January."})
    text = owner.get("/").get_data(as_text=True)
    assert text.count("Taking on new projects from January.") == 2
    assert "availability--hero" in text and "availability--contact" in text


def test_need_chips_are_offered_and_added_to_the_inquiry(spam_filter, client):  # noqa: F811
    page = client.get("/").get_data(as_text=True)
    assert page.count('name="need"') == 5
    send(client, need=["AI automation", "Website", "<script>"])
    with spam_filter.app_context():
        message = db.session.scalars(db.select(Inquiry)).one().message
    assert message.startswith("Looking for: Website, AI automation\n\n")
    assert "<script>" not in message


def test_work_screenshot_frame_shows_the_live_address_only_with_a_link(client, app):
    text = client.get("/").get_data(as_text=True)
    work = text.split('<section id="work"', 1)[1].split("</section>", 1)[0]
    for card in re.findall(r'<article class="work-card.*?</article>', work, re.S):
        bar = re.search(r'home-work-image__url">([^<]+)<', card)
        if bar:
            assert "home-work-image--framed" in card and "/" not in bar.group(1) and not bar.group(1).startswith("www.")
        else:
            assert "home-work-image--framed" not in card

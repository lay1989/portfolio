import json
import re

from conftest import token

from app.extensions import db
from app.models import ManagedPage

PROFILES = [
    "https://www.linkedin.com/in/lay-shah-a688661b5/",
    "https://github.com/lay1989",
    "https://www.instagram.com/layshah.dev/",
    "https://www.threads.com/@layshah.dev",
    "https://www.upwork.com/freelancers/~01831b9c4e36c1cae5",
]


def graph(html):
    data = json.loads(
        re.search(
            r'(?s)<script type="application/ld\+json">(.*?)</script>', html
        ).group(1)
    )
    return {item["@type"]: item for item in data["@graph"]}


def page_fields(owner, app, key, **values):
    with app.app_context():
        page = db.session.get(ManagedPage, key)
        draft, version = dict(page.draft), page.version
    return {
        **draft,
        **values,
        "version": str(version),
        "csrf_token": token(owner.get(f"/admin/pages/{key}")),
    }


def test_search_engines_get_the_profiles_and_job_title(client):
    person = graph(client.get("/").get_data(as_text=True))["Person"]
    assert person["sameAs"] == PROFILES
    assert person["jobTitle"] == "Freelance web developer"
    article = client.get("/blog-seo-developers.html").get_data(as_text=True)
    assert graph(article)["BlogPosting"]["author"]["sameAs"] == PROFILES


def test_every_page_footer_links_about_and_the_profiles_as_mine(client):
    for path in ("/", "/projects.html", "/blog-seo-developers.html"):
        html = client.get(path).get_data(as_text=True)
        assert 'href="/about.html">About</a>' in html
        for url in PROFILES:
            assert f'href="{url}" rel="me noopener"' in html
        assert ">LinkedIn</a>" in html and ">Upwork</a>" in html


def test_about_page_is_indexable_and_describes_the_person(client):
    response = client.get("/about.html")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "<h1" in html and "About Lay Shah" in html
    assert '<link rel="canonical" href="https://layshahdev.com/about.html">' in html
    schema = graph(html)
    assert schema["ProfilePage"]["mainEntity"]["@id"].endswith("#person")
    assert schema["Person"]["sameAs"] == PROFILES
    assert "Questions people ask before we start" in html and "Find me elsewhere" in html
    assert "https://layshahdev.com/about.html" in client.get("/sitemap.xml").get_data(
        as_text=True
    )


def test_owner_edits_about_text_and_profiles_in_the_admin(app, owner):
    fields = page_fields(
        owner, app, "about", heading="About me, Lay Shah", action="publish"
    )
    assert owner.post("/admin/pages/about", data=fields).status_code == 302
    assert "About me, Lay Shah" in owner.get("/about.html").get_data(as_text=True)

    bad = page_fields(owner, app, "contact", profiles="not a link", action="publish")
    assert owner.post("/admin/pages/contact", data=bad).status_code == 422
    good = page_fields(
        owner,
        app,
        "contact",
        profiles="  https://github.com/lay1989 \n\nhttps://x.com/example ",
        action="publish",
    )
    assert owner.post("/admin/pages/contact", data=good).status_code == 302
    html = owner.get("/").get_data(as_text=True)
    assert graph(html)["Person"]["sameAs"] == [
        "https://github.com/lay1989",
        "https://x.com/example",
    ]
    assert ">X</a>" in html and "linkedin.com/in/lay-shah" not in html


def test_about_editor_opens_even_before_the_page_was_seeded(app, owner):
    with app.app_context():
        db.session.delete(db.session.get(ManagedPage, "about"))
        db.session.commit()
    assert owner.get("/admin/pages/about").status_code == 200
    assert owner.get("/about.html").status_code == 200


def test_about_page_tells_its_own_story_without_repeating_listings(client):
    html = client.get("/about.html").get_data(as_text=True)
    # Its own drawing, not the homepage desk; questions and answers instead of listings.
    assert "drawing--garden" in html and "drawing--desk" not in html
    # The scrolling line runs on this page, from the opening scene past each section.
    assert "data-thread-page" in html and "data-thread-start" in html and "data-thread-end" in html
    assert "How I work" in html and 'class="about-faq__list" data-accordion' in html
    assert html.count('class="about-faq__item"') == 6 and "Will I own the website and its code?" in html
    assert re.search(r'about-library__count">\d+<', html)
    for repeated in ("Recent writing", "Selected work", "about-clients__list", "about-toolkit__list"):
        assert repeated not in html


def test_about_questions_are_edited_and_hidden_in_the_admin(app, owner):
    fields = page_fields(owner, app, "about", action="publish")
    fields.update({"faq.1.question": "Can you start next month?", "faq.1.answer": "Ask me and I will check.", "faq.2.question": ""})
    assert owner.post("/admin/pages/about", data=fields).status_code == 302
    html = owner.get("/about.html").get_data(as_text=True)
    assert "Can you start next month?" in html and "How does a project start?" not in html
    assert html.count('class="about-faq__item"') == 5

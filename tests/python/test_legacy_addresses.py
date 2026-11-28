import pytest


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("/blog", "/blog.html"),
        ("/projects", "/projects.html"),
        ("/projects/", "/projects.html"),
        ("/index", "/"),
        ("/blog-responsive-design", "/blog-responsive-design.html"),
        ("/projects/capital-tyres", "/projects/capital-tyres.html"),
        ("/project-details?id=4", "/projects/kamaldeep-enterprise.html"),
        ("/project-details?id=1", "/projects/ghermar-sons.html"),
    ],
)
def test_old_addresses_redirect_permanently(client, old, new):
    response = client.get(old)
    assert response.status_code == 301
    assert response.headers["Location"] == new
    assert client.get(new).status_code == 200


@pytest.mark.parametrize(
    "path", ["/project-details?id=99", "/project-details", "/no-such-page", "/projects/nothing", "/missing.png"]
)
def test_unknown_addresses_stay_not_found_and_are_not_indexable(client, path):
    response = client.get(path)
    text = response.get_data(as_text=True)
    assert response.status_code == 404
    assert 'rel="canonical"' not in text
    assert 'content="index, follow"' not in text


def test_redirects_do_not_apply_to_posts(client):
    assert client.post("/blog").status_code in (404, 405)


def test_articles_offer_related_reading_and_projects_list_articles_that_link_to_them(app, client):
    from app.extensions import db
    from app.models import Entry

    with app.app_context():
        post = db.session.scalar(db.select(Entry).where(Entry.path == "/blog-seo-developers.html"))
        data = dict(post.published)
        data["body"] = data.get("body", "") + '<p><a href="/projects/capital-tyres.html">Capital Tyres</a></p>'
        data.pop("blocks", None)
        post.published = data
        db.session.commit()
        title = data["title"]
    article = client.get("/blog-responsive-design.html").get_data(as_text=True)
    assert "Keep reading" in article and article.count('class="entry-related__link"') == 3
    project = client.get("/projects/capital-tyres.html").get_data(as_text=True)
    assert "Written about this work" in project and title in project
    assert "Written about this work" not in client.get("/projects/stark-ev.html").get_data(as_text=True)

import re

from conftest import token

from app.extensions import db
from app.models import ManagedPage


def branding_form(owner, app, **values):
    with app.app_context():
        page = db.session.get(ManagedPage, "branding")
        draft, version = dict(page.draft), page.version
    return {
        **draft,
        **values,
        "version": str(version),
        "csrf_token": token(owner.get("/admin/pages/branding")),
    }


def bar(html):
    start = html.index("nav-links-desktop")
    return html[start : html.index("theme-toggle-btn", start)]


def test_blog_tools_and_guides_share_one_menu_in_the_top_bar(client):
    html = bar(client.get("/").get_data(as_text=True))
    group = re.search(r'(?s)<div class="site-nav__group".*?</div></div>', html).group(0)
    assert (
        'aria-expanded="false"' in group
        and 'aria-controls="nav-group-resources"' in group
    )
    assert ">Resources<" in group
    assert re.findall(r'href="([^"]+)" class="site-nav__panel-link"', group) == [
        "/blog.html",
        "/tools.html",
        "/guides.html",
    ]
    outside = html.replace(group, "")
    assert "/blog.html" not in outside and "/tools.html" not in outside


def test_owner_orders_the_bar_renames_the_menu_and_links_the_about_page(app, owner):
    order = {
        "projects": "1",
        "services": "2",
        "blog": "3",
        "tools": "4",
        "guides": "5",
        "about-page": "6",
        "about": "0",
        "principles": "0",
        "reviews": "0",
    }
    fields = branding_form(
        owner,
        app,
        **{f"nav.{key}.position": value for key, value in order.items()},
        **{"nav.resources.label": "Library", "action": "publish"},
    )
    assert owner.post("/admin/pages/branding", data=fields).status_code == 302
    page = owner.get("/").get_data(as_text=True)
    html = bar(page)
    labels = re.findall(
        r'class="site-nav__(?:link|link site-nav__trigger)"[^>]*>([^<]+)<', html
    )
    assert labels == ["Work", "Services", "Library", "About"]
    assert (
        'href="/about.html" class="site-nav__link"' in html
        and "#principles" not in html
    )
    menu = page[page.index('id="mobile-menu"') :]
    assert '<p id="site-menu-resources" class="site-menu__label">Library</p>' in menu
    empty = branding_form(
        owner, app, **{"nav.resources.label": " ", "action": "publish"}
    )
    assert owner.post("/admin/pages/branding", data=empty).status_code == 422


def test_a_single_resource_link_stays_a_plain_link(app, owner):
    fields = branding_form(
        owner,
        app,
        **{"nav.tools.position": "0", "nav.guides.position": "0", "action": "publish"},
    )
    assert owner.post("/admin/pages/branding", data=fields).status_code == 302
    html = bar(owner.get("/").get_data(as_text=True))
    assert (
        "site-nav__group" not in html
        and 'href="/blog.html" class="site-nav__link"' in html
    )

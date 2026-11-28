import base64
import hashlib
import json
import re
from datetime import timedelta

import pytest
from conftest import token

from app.extensions import db
from app.models import Inquiry, InquiryDelivery, now

REAL = "We need a new website for our clinic. Can we talk next week?"


@pytest.fixture
def spam_filter(app):
    app.config.update(
        CONTACT_SPAM_FILTER=True,
        CONTACT_MIN_SECONDS=0,
        CONTACT_IP_LIMIT=50,
        CONTACT_POW=True,
        CONTACT_POW_MAX_NUMBER=300,
    )
    return app


def solve(client):
    puzzle = client.get("/contact/challenge").json
    for number in range(puzzle["maxnumber"] + 1):
        if (
            hashlib.sha256(f"{puzzle['salt']}{number}".encode()).hexdigest()
            == puzzle["challenge"]
        ):
            break
    answer = {
        key: puzzle[key] for key in ("algorithm", "challenge", "salt", "signature")
    }
    return base64.b64encode(json.dumps({**answer, "number": number}).encode()).decode()


def send(client, *, started=True, proof=True, expect=201, **changes):
    page = client.get("/").get_data(as_text=True)
    fields = {
        "csrf_token": re.search(r'name="csrf_token" value="([^"]+)"', page).group(1),
        "name": "Asha Rao",
        "email": "asha@example.com",
        "message": REAL,
    }
    if started:
        fields["form-started"] = re.search(
            r'name="form-started" value="([^"]+)"', page
        ).group(1)
    if proof is True:
        fields["altcha"] = solve(client)
    elif proof:
        fields["altcha"] = proof
    fields.update(changes)
    response = client.post("/contact", data=fields)
    assert response.status_code == expect, response.get_data(as_text=True)
    return response


def rows(app):
    with app.app_context():
        return [
            (i.name, i.spam_reason, db.session.get(InquiryDelivery, i.id) is not None)
            for i in db.session.scalars(db.select(Inquiry).order_by(Inquiry.id))
        ]


def test_a_real_message_reaches_the_inbox_and_is_emailed(spam_filter, client):
    spam_filter.config["INQUIRY_EMAIL_ENABLED"] = True
    send(
        client, message="Please quote for a site like https://example.com/our-old-site"
    )
    assert rows(spam_filter) == [("Asha Rao", None, True)]


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "clay@layshahdev.com"},
        {"email": "Petra@Mail.LayShahDev.com"},
        {"started": False},
        {"form-started": "tampered.value.here"},
    ],
)
def test_certain_spam_is_answered_normally_but_never_saved(
    spam_filter, client, changes
):
    started = changes.pop("started", True)
    send(client, started=started, **changes)
    assert rows(spam_filter) == []


def test_instant_submissions_are_not_saved(spam_filter, client):
    spam_filter.config["CONTACT_MIN_SECONDS"] = 3
    send(client)
    assert rows(spam_filter) == []


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (
            "Great-Value Bags at Wholesale Prices! Up to 50% OFF. Shop Now: http://bags.example",
            "Advert",
        ),
        (
            "See http://a.example, then http://b.example and www.c.example today",
            "three or more",
        ),
    ],
)
def test_possible_spam_goes_to_the_spam_folder_and_is_never_emailed(
    spam_filter, client, message, expected
):
    spam_filter.config["INQUIRY_EMAIL_ENABLED"] = True
    send(client, message=message)
    [(name, reason, emailed)] = rows(spam_filter)
    assert expected in reason and not emailed


def test_spam_replies_exactly_like_a_real_message(spam_filter, client):
    real = send(client).json
    assert send(client, email="lance@layshahdev.com").json == real
    assert send(client, message="50% OFF, free shipping: http://x.example").json == real


def test_a_spam_flood_is_capped_and_never_blocks_real_visitors(spam_filter):
    spam_filter.config.update(CONTACT_SPAM_LIMIT=2, CONTACT_GLOBAL_LIMIT=1)
    flood = spam_filter.test_client()
    for _ in range(5):
        send(flood, message="Buy now, 50% OFF: http://spam.example")
    send(spam_filter.test_client(), name="Real Person")
    saved = rows(spam_filter)
    assert sum(1 for _, reason, _ in saved if reason) == 2
    assert ("Real Person", None, False) in saved


def test_spam_older_than_thirty_days_is_deleted_and_the_inbox_is_kept(
    spam_filter, client
):
    with spam_filter.app_context():
        old = now() - timedelta(days=31)
        db.session.add_all(
            [
                Inquiry(
                    name="Old spam",
                    email="a@example.com",
                    message="x",
                    spam_reason="Advert",
                    created_at=old,
                ),
                Inquiry(
                    name="Old real", email="b@example.com", message="y", created_at=old
                ),
            ]
        )
        db.session.commit()
    send(client, message="Shop now, 50% OFF: http://spam.example")
    names = [name for name, _, _ in rows(spam_filter)]
    assert "Old spam" not in names and "Old real" in names


def test_the_puzzle_must_be_solved_once_and_in_time(spam_filter, client, monkeypatch):
    send(client, proof=False, expect=400)
    send(client, proof="bm90LXZhbGlk", expect=400)
    answer = solve(client)
    data = json.loads(base64.b64decode(answer))
    wrong = base64.b64encode(
        json.dumps({**data, "number": data["number"] + 1}).encode()
    ).decode()
    send(client, proof=wrong, expect=400)
    send(client, proof=answer)
    send(client, proof=answer, expect=400)  # each answer works once
    late = solve(client)
    import time as clock

    real_time = clock.time
    monkeypatch.setattr(
        "app.services.inquiries.time.time", lambda: real_time() + 21 * 60
    )
    send(client, proof=late, expect=400)
    assert len(rows(spam_filter)) == 1
    assert client.get("/contact/challenge").headers["Cache-Control"] == "no-store"


def test_owner_sees_folders_and_can_move_messages_both_ways(spam_filter, client, owner):
    visitor = spam_filter.test_client()
    send(visitor, name="Real Person")
    send(visitor, name="Adverts", message="Order now, 50% OFF: http://spam.example")
    inbox = owner.get("/admin/inquiries").get_data(as_text=True)
    assert "Inbox (1)" in inbox and "Spam (1)" in inbox
    assert "Real Person" in inbox and "Adverts" not in inbox
    spam = owner.get("/admin/inquiries?folder=spam").get_data(as_text=True)
    assert (
        "Adverts" in spam and "Advert with a link" in spam and "after 30 days" in spam
    )
    with spam_filter.app_context():
        advert = db.session.scalar(
            db.select(Inquiry).where(Inquiry.name == "Adverts")
        ).id
        real = db.session.scalar(
            db.select(Inquiry).where(Inquiry.name == "Real Person")
        ).id
    csrf = token(owner.get("/admin/inquiries?folder=spam"))
    owner.post(
        f"/admin/inquiries/{advert}/spam", data={"csrf_token": csrf, "action": "inbox"}
    )
    owner.post(
        f"/admin/inquiries/{real}/spam", data={"csrf_token": csrf, "action": "spam"}
    )
    with spam_filter.app_context():
        assert db.session.get(Inquiry, advert).spam_reason is None
        assert db.session.get(Inquiry, real).spam_reason == "Marked as spam by you"
    assert owner.get("/admin/inquiries?folder=other").status_code == 404
    anonymous = spam_filter.test_client().post(
        f"/admin/inquiries/{advert}/spam", data={"action": "spam"}
    )
    assert anonymous.status_code in (302, 400, 401)


def test_counts_leave_spam_out(spam_filter, owner):
    visitor = spam_filter.test_client()
    send(visitor)
    send(
        visitor, name="Roxie", message="Wholesale prices, shop now: http://bags.example"
    )
    from app.services.analytics import report

    with spam_filter.test_request_context():
        assert report("7")["totals"]["inquiries"] == 1
    assert "Roxie" not in owner.get("/admin/").get_data(as_text=True)

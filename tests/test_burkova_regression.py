"""Регрессии по результатам проверки снимка main b6aaf12."""

from datetime import date, timedelta
from http import HTTPStatus

import pytest

from services import SMSNotification, create_booking


@pytest.fixture
def client(setup_db, monkeypatch):
    from werkzeug.security import generate_password_hash

    import app as app_module

    monkeypatch.setattr(app_module, "ADMIN_HASH", generate_password_hash("test-only"))
    app = app_module.app

    app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
    return app.test_client()


@pytest.fixture
def tomorrow():
    return (date.today() + timedelta(days=1)).isoformat()


@pytest.mark.parametrize("field", ["table_id", "guests"])
def test_malformed_numeric_booking_returns_400(client, tomorrow, field):
    form = {
        "table_id": "1",
        "guests": "2",
        "name": "Тест",
        "phone": "+79990000000",
        "date": tomorrow,
        "time": "18:00",
    }
    form[field] = "abc"
    assert client.post("/bookings", data=form).status_code == HTTPStatus.BAD_REQUEST


def test_notification_failure_does_not_cancel_committed_booking(setup_db, tomorrow, monkeypatch):
    def fail(*args):
        raise RuntimeError("Notification unavailable")

    monkeypatch.setattr(SMSNotification, "send", fail)
    status, number = create_booking(setup_db, 1, tomorrow, "18:00", 2, "Тест", "+79990000000")
    assert status == "ok"
    row = setup_db.execute("SELECT status FROM bookings WHERE number=?", (number,)).fetchone()
    assert row["status"] == "ОЖИДАЕТ"


def test_admin_filters_by_date_and_status(client, setup_db, tomorrow):
    from base64 import b64encode

    setup_db.execute(
        "INSERT INTO bookings(number,table_id,booking_date,booking_time,guests,"
        "name,phone,status) VALUES (?,?,?,?,?,?,?,?)",
        ("B-MATCH", 1, tomorrow, "18:00", 2, "Тест", "79990000000", "ОЖИДАЕТ"),
    )
    setup_db.execute(
        "INSERT INTO bookings(number,table_id,booking_date,booking_time,guests,"
        "name,phone,status) VALUES (?,?,?,?,?,?,?,?)",
        ("B-OTHER", 2, tomorrow, "18:00", 2, "Тест", "79990000000", "ОТКЛОНЕНА"),
    )
    headers = {"Authorization": "Basic " + b64encode(b"admin:test-only").decode()}
    response = client.get(
        "/admin", query_string={"date": tomorrow, "status": "ОЖИДАЕТ"}, headers=headers
    )
    assert response.status_code == HTTPStatus.OK
    assert b"B-MATCH" in response.data
    assert b"B-OTHER" not in response.data


def test_admin_mutation_requires_csrf(client, setup_db, tomorrow):
    from base64 import b64encode

    _, number = create_booking(setup_db, 1, tomorrow, "18:00", 2, "Тест", "+79990000000")
    bid = setup_db.execute("SELECT id FROM bookings WHERE number=?", (number,)).fetchone()["id"]
    headers = {"Authorization": "Basic " + b64encode(b"admin:test-only").decode()}
    url = f"/admin/{bid}/confirm"
    assert client.post(url, headers=headers).status_code == HTTPStatus.FORBIDDEN
    client.get("/admin", headers=headers)
    with client.session_transaction() as sess:
        token = sess["admin_csrf"]
    assert (
        client.post(url, headers=headers, data={"csrf_token": token}).status_code
        == HTTPStatus.SEE_OTHER
    )
    row = setup_db.execute("SELECT status FROM bookings WHERE id=?", (bid,)).fetchone()
    assert row["status"] == "ПОДТВЕРЖДЕНА"


def test_strategy_can_be_injected(setup_db, tomorrow):
    calls = []

    class Recorder:
        def send(self, phone, name, number):
            calls.append(number)

    status, number = create_booking(
        setup_db, 1, tomorrow, "18:00", 2, "Тест", "+79990000000", strategy=Recorder()
    )
    assert status == "ok"
    assert calls == [number]


@pytest.mark.parametrize(
    "data",
    [
        {"day": "завтра"},
        {"slot": "19:00"},
        {"name": " "},
        {"table_id": 999},
    ],
)
def test_additional_invalid_classes(setup_db, tomorrow, data):
    booking = dict(
        table_id=1, day=tomorrow, slot="18:00", guests=2, name="Тест", phone="+79990000000"
    )
    booking.update(data)
    assert create_booking(setup_db, **booking)[0] == "invalid"

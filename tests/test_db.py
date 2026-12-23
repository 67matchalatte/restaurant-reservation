from datetime import date, timedelta

from db import free_tables

SEED_TABLE_COUNT = 8
FREE_AFTER_BOOKING = 7
MINIMUM_SEATS = 6


def test_free_tables_all_free(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    tables = free_tables(setup_db, tomorrow, "18:00")
    assert len(tables) == SEED_TABLE_COUNT


def test_free_tables_excludes_booked(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    setup_db.execute(
        "INSERT INTO bookings(number, table_id, booking_date, booking_time, "
        "guests, name, phone, status) "
        "VALUES ('B-TEST1', 1, ?, '18:00', 2, 'Тест', '+79990000000', 'ПОДТВЕРЖДЕНА')",
        (tomorrow,),
    )
    tables = free_tables(setup_db, tomorrow, "18:00")
    assert len(tables) == FREE_AFTER_BOOKING
    table_ids = [t["id"] for t in tables]
    assert 1 not in table_ids


def test_free_tables_by_guests(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    tables = free_tables(setup_db, tomorrow, "18:00", guests=6)
    for t in tables:
        assert t["seats"] >= MINIMUM_SEATS

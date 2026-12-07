from datetime import date, timedelta

from db import free_tables


def test_free_tables_all_free(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    tables = free_tables(setup_db, tomorrow, "18:00")
    # В нашей базе 8 столиков
    assert len(tables) == 8

def test_free_tables_excludes_booked(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    
    # Создаем бронь на столик №1
    setup_db.execute(
        "INSERT INTO bookings(number, table_id, booking_date, booking_time, guests, name, phone, status) "
        "VALUES ('B-TEST1', 1, ?, '18:00', 2, 'Тест', '+79990000000', 'ПОДТВЕРЖДЕНА')",
        (tomorrow,)
    )
    
    tables = free_tables(setup_db, tomorrow, "18:00")
    # Должно остаться 7 столиков
    assert len(tables) == 7
    table_ids = [t["id"] for t in tables]
    assert 1 not in table_ids

def test_free_tables_by_guests(setup_db):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    
    # Ищем столики на 6 гостей
    tables = free_tables(setup_db, tomorrow, "18:00", guests=6)
    
    for t in tables:
        assert t["seats"] >= 6

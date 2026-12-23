import logging
import re
import secrets
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

SLOTS = ["10:00", "12:00", "14:00", "16:00", "18:00", "20:00"]


class NotificationStrategy(ABC):
    @abstractmethod
    def send(self, phone: str, name: str, number: str):
        pass


class SMSNotification(NotificationStrategy):
    def send(self, phone: str, name: str, number: str):
        print(f"[SMS] Уважаемый(ая) {name}, ваша бронь {number} успешно создана!")


class EmailNotification(NotificationStrategy):
    def send(self, phone: str, name: str, number: str):
        print(f"[EMAIL] Отправлено письмо для {name}. Номер брони: {number}")


class Notifier:
    def __init__(self, strategy: NotificationStrategy):
        self._strategy = strategy

    def notify(self, phone, name, number):
        self._strategy.send(phone, name, number)


@dataclass(frozen=True)
class BookingRequest:
    table_id: int
    day: str
    slot: str
    guests: int
    name: str
    phone: str


def validate_fields(booking):
    """Валидация формы без базы данных."""
    try:
        d = date.fromisoformat(booking.day)
    except ValueError:
        return "Некорректная дата"
    if d < date.today():
        return "Нельзя бронировать на прошедшую дату"
    if booking.slot not in SLOTS:
        return "Ресторан работает с 10:00 до 23:00: выберите время из списка"
    if not booking.name.strip():
        return "Укажите имя"
    if not re.fullmatch(r"\+?\d{10,15}", re.sub(r"[ ()-]", "", booking.phone)):
        return "Телефон: от 10 до 15 цифр"
    return None


def validate_request(con, booking):
    """Проверка полей без записи в базу."""
    error = validate_fields(booking)
    if error:
        return error
    t = con.execute("SELECT seats FROM tables WHERE id=?", (booking.table_id,)).fetchone()
    if t is None:
        return "Такого столика нет"
    if not 1 <= booking.guests <= t["seats"]:
        return f"За этим столиком от 1 до {t['seats']} гостей"
    return None


def persist_booking(con, booking):
    """Атомарная проверка слота и запись; уведомления находятся вне транзакции."""
    number = "B-" + secrets.token_hex(3).upper()
    con.execute("BEGIN IMMEDIATE")
    try:
        busy = con.execute(
            "SELECT 1 FROM bookings WHERE table_id=? AND booking_date=? AND booking_time=? "
            "AND status IN ('ОЖИДАЕТ','ПОДТВЕРЖДЕНА')",
            (booking.table_id, booking.day, booking.slot),
        ).fetchone()
        if busy:
            con.execute("ROLLBACK")
            return None
        con.execute(
            "INSERT INTO bookings(number,table_id,booking_date,booking_time,guests,name,phone) "
            "VALUES (?,?,?,?,?,?,?)",
            (
                number,
                booking.table_id,
                booking.day,
                booking.slot,
                booking.guests,
                booking.name.strip(),
                booking.phone.strip(),
            ),
        )
        con.execute("COMMIT")
    except Exception:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    return number


def create_booking(con, table_id, day, slot, guests, name, phone, *, strategy=None):
    """Совместимый интерфейс; передаваемая стратегия не меняет механизм записи."""
    booking = BookingRequest(table_id, day, slot, guests, name, phone)
    error = validate_request(con, booking)
    if error:
        return "invalid", error
    number = persist_booking(con, booking)
    if number is None:
        return "busy", None
    try:
        Notifier(strategy if strategy is not None else SMSNotification()).notify(
            phone, name, number
        )
    except Exception:
        # Бронь уже сохранена. Отказ внешнего уведомления не отменяет её.
        logging.getLogger(__name__).warning("Booking notification failed")
    return "ok", number

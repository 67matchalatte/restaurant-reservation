"""Локальная проверка качественного сценария; без сети и реальных данных."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from threading import Barrier
from time import perf_counter

import db
from services import create_booking


def scenario():
    original = db.DB_PATH
    with TemporaryDirectory() as directory:
        db.DB_PATH = str(Path(directory) / "quality.db")
        try:
            db.init_db()
            con = db.connect()
            con.executemany(
                "INSERT INTO bookings(number,table_id,booking_date,booking_time,guests,"
                "name,phone,status) VALUES (?,1,'2020-01-01','10:00',1,'Test','123','ОТКЛОНЕНА')",
                [(f"sample-{n}",) for n in range(1000)],
            )
            con.close()
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            timings = []
            for _ in range(30):
                start = perf_counter()
                con = db.connect()
                db.free_tables(con, tomorrow, "18:00")
                con.close()
                timings.append((perf_counter() - start) * 1000)
            print(
                f"Catalog DB, 1000 synthetic bookings, n=30: median={median(timings):.2f} ms; "
                f"max={max(timings):.2f} ms"
            )
            barrier = Barrier(10)

            def book():
                con = db.connect()
                try:
                    barrier.wait(timeout=10)
                    return create_booking(con, 1, tomorrow, "18:00", 2, "Test", "79990000000")[0]
                finally:
                    con.close()

            with ThreadPoolExecutor(max_workers=10) as pool:
                results = list(pool.map(lambda _: book(), range(10)))
            print(
                f"10 concurrent same-slot service calls: ok={results.count('ok')}, "
                f"busy={results.count('busy')}"
            )
            assert results.count("ok") == 1 and results.count("busy") == 9
            con = db.connect()
            count = con.execute(
                "SELECT COUNT(*) FROM bookings WHERE booking_date=?", (tomorrow,)
            ).fetchone()[0]
            con.close()
            assert count == 1
            print(f"Active persisted bookings: {count}")
            print("Scope: SQLite/service only; not HTTP load, not a 99% availability measurement.")
        finally:
            db.DB_PATH = original


if __name__ == "__main__":
    scenario()

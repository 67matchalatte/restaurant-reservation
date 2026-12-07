import pytest

from db import connect, init_db


@pytest.fixture
def setup_db(tmp_path):
    """Создает временную БД для тестов, чтобы не трогать основную."""
    import db
    original_path = db.DB_PATH
    db.DB_PATH = str(tmp_path / "test.db")
    init_db()
    con = connect()
    yield con
    con.close()
    db.DB_PATH = original_path

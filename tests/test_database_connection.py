from sqlalchemy import text

from app.db.database import engine, get_db


def test_database_connection():
    with engine.connect() as connection:
        database = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        user = connection.execute(
            text("SELECT current_user")
        ).scalar_one()

    assert database == "procureflow_dev"
    assert user == "procureflow_app"


def test_get_db_provides_session():
    db_generator = get_db()
    db = next(db_generator)

    try:
        result = db.execute(text("SELECT 1")).scalar_one()
        assert result == 1
    finally:
        db_generator.close()
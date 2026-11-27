
import pytest

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.database import DATABASE_URL, get_db
from app.main import app
from app.models.procurement_project import ProcurementProject
from app.models.procurement_project_item import ProcurementProjectItem


# Use a separate database for automated tests.
TEST_DATABASE_URL = DATABASE_URL.set(
    database="procureflow_test"
)

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)


@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    # Create tables in the test database.
    Base.metadata.create_all(bind=test_engine)

    # Create the project code sequence.
    with test_engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE SEQUENCE IF NOT EXISTS
                procurement_project_code_seq
                START WITH 1
                INCREMENT BY 1
                MINVALUE 1
                NO CYCLE
                """
            )
        )

    yield


@pytest.fixture
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()

    db = Session(
    bind=connection,
    expire_on_commit=False,
    join_transaction_mode="create_savepoint",
    )

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(autouse=True)
def override_database_dependency(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    yield

    app.dependency_overrides.clear()

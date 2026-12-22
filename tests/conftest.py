from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient #testing utility - test HTTP requets without starting a live server
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from insurance.fastapi_app import app as fastapi_app 
from insurance.flask_app import create_app as create_flask_app
from insurance.models import Base, Home, Homeowner, Policy  
from insurance.routes.policy_routes import get_db_session

@pytest.fixture()
def db_engine(tmp_path: Path) -> Generator[Engine, None, None]:
    db_file = tmp_path / "test_insurance.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine) #creates all tables in sqllite before testing
    try:
        yield engine 
    finally: #after yield finishes then only finally runs
        engine.dispose() 


@pytest.fixture()
def session_factory(db_engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=db_engine, autoflush=False, autocommit=False)


@pytest.fixture()
def flask_client(session_factory: sessionmaker[Session]):
    app = create_flask_app(session_factory=session_factory)
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


@pytest.fixture()
def fastapi_client(
    session_factory: sessionmaker[Session],
) -> Generator[TestClient, None, None]:
    def override_get_session() -> Generator[Session, None, None]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    fastapi_app.dependency_overrides[get_db_session] = override_get_session
    #overriding because we need to connect to sqllite and fastapi imports app directly and 
    #it's routes use get_db_session directly (explicit sql (teamdb connection))
    try:
        with TestClient(fastapi_app) as client:
            yield client
    finally:
        fastapi_app.dependency_overrides.clear()
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv(Path(__file__).resolve().parents[2]/".env")
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://team:team1234@127.0.0.1:3306/teamdb"
)

#this is to create sqlalchemy connection manager (engine) - it manages a pool of actual db connections
#pool_pre_ping - True - before reusing a connection, it sends a ping to make sure mysql is not closed due to inactivity
def get_engine(database_url: str | None = None):
    url = database_url or DATABASE_URL
    return create_engine(url, pool_pre_ping=True)

#session is what handles a single request - what actually runs the functions add(), commit()
#everytime an HTTP request arrives, a fresh session is opened to run queries, when the request finishes, close the connection goes back to pool
#this is done so that the timeout caused by TCP will be reduced.
def get_session_factory(database_url: str | None = None):
    engine = get_engine(database_url)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)
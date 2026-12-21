from insurance.config import get_engine
from insurance.models import Base, Home, Homeowner, Policy  


def init_db(database_url: str | None = None) -> None:
    engine = get_engine(database_url)
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created (if missing).")
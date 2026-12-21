from insurance.config.database import get_engine
from insurance.models.base import Base
# Import every model so they register on Base.metadata before create_all()
from insurance.models import Home, Homeowner, Policy  


def init_db() -> None:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    print("Database tables created (or already exist).")


if __name__ == "__main__":
    init_db()
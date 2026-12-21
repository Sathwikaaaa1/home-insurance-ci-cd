from sqlalchemy.orm import DeclarativeBase
#creates a internal registry called metadata. when we create a table, sqlalchemy adds to Base.metadata
#so when we want create all table at once, we do Base.metadata.create_all(bind=engine)
class Base(DeclarativeBase):
    pass
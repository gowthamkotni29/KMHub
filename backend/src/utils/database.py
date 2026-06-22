from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

DATABASE_URL = "sqlite:///app.db"

connection = create_engine(url=DATABASE_URL)

SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=connection
)
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

Base = declarative_base()
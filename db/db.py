from sqlalchemy import create_engine, Column, String
from sqlalchemy.orm import sessionmaker, declarative_base
import os
import databases

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    mail = Column(String(50), primary_key=True, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    ip = Column(String, nullable=False)
    password = Column(String, nullable=False)


engine = create_engine(os.getenv("DATABASE_URL"))
session = sessionmaker(bind=engine)
database = databases.Database(os.getenv("DATABASE_URL"))


def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

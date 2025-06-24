from datetime import datetime
from typing import Dict, List, Optional
import databases
import ormar
import sqlalchemy
import pydantic
import os

engine = sqlalchemy.create_engine(os.getenv('DATABASE_URL'))
database = databases.Database(os.getenv('DATABASE_URL'))

# Initialize the database
base_ormar_config = ormar.OrmarConfig(
    metadata=sqlalchemy.MetaData(),
    database=database,
    engine=engine,
)

# Define the User model
class User(ormar.Model):
    ormar_config = base_ormar_config.copy(tablename="users")

    email: str = ormar.String(max_length=128,primary_key=True, nullable=False)
    password: str =  ormar.String(max_length=128, nullable=False)
    active: bool = ormar.Boolean(default=True, nullable=False)



base_ormar_config.metadata.create_all(engine)
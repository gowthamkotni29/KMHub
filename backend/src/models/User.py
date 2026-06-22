from sqlalchemy.schema import Table,Column
from sqlalchemy import Integer,String,DateTime,Boolean
from src.utils.database import Base

class User(Base):

    __tablename__ = "users"

    id    = Column(primary_key=True,type_=Integer)
    username = Column(type_=String)
    email = Column(unique=True,type_=String)
    hashed_password = Column(type_=String)
    is_active  = Column(type_=Boolean)
    created_at = Column(type_=DateTime)

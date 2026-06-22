from sqlalchemy.schema import Table
from src.utils.database import Base
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    ForeignKey
)

class Document(Base):

    __tablename__ = "documents"

    doc_id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    title = Column(String)
    filename = Column(String)
    type_extension = Column(String)
    upload_date = Column(Date)
    file_size = Column(String)
from pydantic import BaseModel,field_validator
from typing import Optional
import datetime

class UserCreate(BaseModel):

    id :  Optional[int] = None
    email : str
    password : str
    full_name: str
    is_active: Optional[bool] = None
    created_at : Optional[datetime.datetime] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if "@" not in value:
            raise ValueError("Invalid email")
        return value



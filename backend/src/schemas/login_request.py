from pydantic import BaseModel, field_validator

class LoginRequest(BaseModel):

    email : str
    password : str

    @field_validator("email")
    def validate_email(cls, value):
        if "@" not in value:
            raise ValueError("Invalid email")
        return value
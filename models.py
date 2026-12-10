
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=10, max_length=15)
    village: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    user_type: str = Field(default="artisan", max_length=50)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

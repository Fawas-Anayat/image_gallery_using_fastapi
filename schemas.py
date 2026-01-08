from pydantic import BaseModel ,EmailStr
from typing import Optional


class CreateUser(BaseModel):
    username:str
    email:EmailStr
    password:str

class User_schema(BaseModel):
    username:str
    email:EmailStr
    password:str



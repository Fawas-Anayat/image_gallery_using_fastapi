from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from typing import Optional
from database import get_db , SessionLocal
from schemas import CreateUser , User_schema
from fastapi import Depends , HTTPException , UploadFile , File
from sqlalchemy.orm import Session
from models import User
from datetime import timedelta , datetime
from jose import jwt
import secrets  
from pathlib import Path

SECRAT_KEY="asdjkxrgsenfgedfxb"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=20

pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login")


def get_password_hash(plain_password:str):
    return pwd_context.hash(plain_password)

def put_in_db(data:CreateUser,db:Session):
    
    hashed_password=get_password_hash(data.password)

    q=db.query(User).filter(User.username == data.username).first()
    r=db.query(User).filter(User.email == data.email).first()
    if q is not None:
        raise HTTPException(status_code=400,detail="user with this username already present")
    
    elif r is not None:
        raise HTTPException(status_code=400,detail="user with this email is already registered")


    new_user=User(username=data.username,email=data.email,hashed_password=hashed_password)

    db.add(new_user)

    db.commit()
    db.refresh(new_user)
    
    return {"new user ":new_user.username}

def get_user_from_db(userI:User_schema,db:Session):
    plain_password=userI.password
    user=db.query(User).filter(User.username == userI.username).first()
    if not user:
        return False
    if verify_password(plain_password,user.hashed_password):
        return user



def  verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)


def create_access_token(data:dict,expires_delta:Optional[timedelta]=None):
    to_encode=data.copy()
    if expires_delta:
        expire=datetime.utcnow() + expires_delta
    else:
        expire=datetime.utcnow() + timedelta(minutes=20)

    to_encode.update({"exp":expire})
    encoded_jwt=jwt.encode(to_encode , SECRAT_KEY , algorithm=ALGORITHM)

    return encoded_jwt

def check_extension(filename:str , allowed_ext:list):
    extension=filename.split('.')[-1].lower()
    return extension in allowed_ext

# any non-empty dictionary is treated as true in any of the if statement


def upload_file_double_check(file:UploadFile = File(...)):
    allowed_types=["image/jpg","image/jpeg","image/png"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400 ,detail="invalid file type"
        )
    
    allowed_extensions=["png","jpeg","jpg"]

    fle=file.filename
    if not check_extension(filename=fle , allowed_ext=allowed_extensions):
        raise HTTPException(
            status_code=400 , detail="invalid file extension"
        )
    
    return True


def generate_unique_filename(original_filename:str):
    extension=original_filename.split(".")[-1].lower()

    timestamp= datetime.now().strftime("%Y%m%d_%H%M%S")
    random_string=secrets.token_hex(6)

    return F"{timestamp}_{random_string}.{extension}"

    

    
    
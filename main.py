from fastapi import FastAPI , Depends , HTTPException
from sqlalchemy.orm import Session
from schemas import CreateUser ,User_schema
from auth import get_password_hash , put_in_db ,get_user_from_db , create_access_token
from database import get_db , engine
from models import Base 
from datetime import timedelta , datetime

Base.metadata.create_all(bind=engine)

app=FastAPI()

@app.get("/health")
async def health():
    return {"health":"OK","is everything fine":True}


@app.post("/signup")
async def signup(user_signup:CreateUser,db:Session=Depends(get_db)):
    return put_in_db(user_signup,db)
   
@app.post("/login")
async def login(user_login:User_schema,db:Session=Depends(get_db)):
    user=get_user_from_db(user_login,db)
    if not user:
        raise HTTPException(status_code=402 , detail="invalid username or password")
    
    access_token_expires=timedelta(minutes=20)
    access_token=create_access_token(
        {"sub":user.username}, expires_delta=access_token_expires
    )
    return {
        "access token":access_token,
        "token type":"bearer"
    }
    
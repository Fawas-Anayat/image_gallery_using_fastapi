from fastapi import FastAPI , Depends , HTTPException , UploadFile ,File
from sqlalchemy.orm import Session
from schemas import CreateUser ,User_schema
from auth import get_password_hash , put_in_db ,get_user_from_db , create_access_token , upload_file_double_check , generate_unique_filename
from database import get_db , engine
from models import Base ,Image
from datetime import timedelta , datetime
from pathlib import Path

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
    

@app.post("/upload")
async def upload_image(file_in:UploadFile=File(...),db:Session=Depends(get_db), user_id:int=1):
    chunk_szie=1024*1024
    MAX_SIZE=5 * 1024 * 1024

    total_read=0
    chunks=[]


    user_folder=Path("Uploads") / str (user_id)   # create a separate folder for the incoming images data
    user_folder.mkdir(parents=True, exist_ok=True)

    unique_filename=generate_unique_filename(file_in.filename)
    file_path=user_folder / unique_filename



    if upload_file_double_check(file_in):
        with open(file_path , "wb") as f:
            while True:
                chunk=await file_in.read(chunk_szie)

                if not chunk:
                    break
                
                total_read += len(chunk)

                if total_read > MAX_SIZE:
                    raise HTTPException(status_code=400 , detail="file too large from the maximum file size")
                chunks.append(chunk)

                f.write(chunk)
        return {"originak file name":file_in,
                "saved as":unique_filename,
                "path":str(file_path)}




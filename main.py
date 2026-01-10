from fastapi import FastAPI , Depends , HTTPException , UploadFile ,File
from sqlalchemy.orm import Session
from schemas import CreateUser ,User_schema
from auth import get_password_hash , put_in_db ,get_user_from_db , create_access_token , upload_file_double_check , generate_unique_filename
from database import get_db , engine
from models import Base ,Image
from datetime import timedelta , datetime
from pathlib import Path
from fastapi.responses import FileResponse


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
    MAX_SIZE=5 * 1024 * 1024


    user_folder=Path("Uploads") / str (user_id)   # create a separate folder for the incoming images data
    user_folder.mkdir(parents=True, exist_ok=True)

    unique_filename=generate_unique_filename(file_in.filename)
    file_path=user_folder / unique_filename

    content=await file_in.read()

    size_in_mb=len(content) / (1024 * 1024)

    if size_in_mb > MAX_SIZE :
        raise HTTPException (status_code=400 ,detail="file size is larger than maximum limit")
    


    if upload_file_double_check(file_in):
        with open(file_path , "wb") as f:
            f.write(content)

    db_file=Image(
        user_id=user_id,
        Original_file_name=file_in.filename,
        Saved_file_name=unique_filename,
        file_path=str(file_path),
        file_size_mb=size_in_mb,
        Upload_date=datetime.utcnow()
    )

    db.add(db_file)
    db.commit()
    db.refresh(db_file)

    return {"message":"uploaded successful","id":db_file.id}

@app.get("/my_all_images")
async def get_my_all_images(user_id:int=1,db:Session=Depends(get_db)):
    images = db.query(Image).filter(Image.user_id == user_id).all()
    
    if not images:
        raise HTTPException(status_code=404 , detail="no images found with this credentials")
    
    for x in images:
        path=Path(x.file_path)
        if not path.exists():
            raise HTTPException(status_code=404 , detail="file not found on the server")
    
    result=[]

    for img in images:
        result.append({
            "id":img.id,
            "original_filename": img.Original_file_name,
            "saved_filename": img.Saved_file_name,
            "file_path": img.file_path,
            "file_size_mb":img.file_size_mb,
            "upload_date": img.Upload_date.strftime("%Y-%m-%d %H:%M:%S")

        })
    return {
        "total":len(result),
        "images":result
    }

@app.get("/images/{image_id}")
async def get_image(image_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    image = db.query(Image).filter(Image.id == image_id, Image.user_id == user_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    path = Path(image.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=str(image.file_path), filename=image.Original_file_name)


    # result=[]

    # for img in images:
    #     result.append({
    #         "id": img.id,
    #         "original_file_name": img.Original_file_name,
    #         "saved_file_name": img.Saved_file_name,
    #         "file_path": img.file_path,
    #         "file_size_mb": img.file_size_mb,
    #         "upload_date": img.Upload_date.strftime("%Y-%m-%d %H:%M:%S")})
    # return result




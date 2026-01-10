from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from schemas import CreateUser, User_schema
from auth import get_password_hash, put_in_db, get_user_from_db, create_access_token, upload_file_double_check, generate_unique_filename
from database import get_db, engine
from models import Base, Image
from datetime import timedelta, datetime
from pathlib import Path
from fastapi.responses import FileResponse
import os

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"health": "OK", "is everything fine": True}


@app.post("/signup")
async def signup(user_signup: CreateUser, db: Session = Depends(get_db)):
    return put_in_db(user_signup, db)


@app.post("/login")
async def login(user_login: User_schema, db: Session = Depends(get_db)):
    user = get_user_from_db(user_login, db)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    access_token_expires = timedelta(minutes=20)
    access_token = create_access_token(
        {"sub": user.username}, 
        expires_delta=access_token_expires
    )
    
    return {
        "access token": access_token,
        "token type": "bearer"
    }


@app.post("/upload")
async def upload_image(file_in: UploadFile = File(...), db: Session = Depends(get_db), user_id: int = 1):
    MAX_SIZE = 5 * 1024 * 1024

    user_folder = Path("Uploads") / str(user_id)
    user_folder.mkdir(parents=True, exist_ok=True)

    unique_filename = generate_unique_filename(file_in.filename)
    file_path = user_folder / unique_filename

    content = await file_in.read()
    size_in_mb = len(content) / (1024 * 1024)

    if size_in_mb > MAX_SIZE:
        raise HTTPException(status_code=400, detail="File size too large")

    if upload_file_double_check(file_in):
        with open(file_path, "wb") as f:
            f.write(content)

    db_file = Image(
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
    
    return {"message": "Upload successful", "id": db_file.id}


@app.get("/my_all_images")
async def get_my_all_images(user_id: int = 1, db: Session = Depends(get_db)):
    """Get list of all images for a user"""
    
    images = db.query(Image).filter(Image.user_id == user_id).order_by(Image.Upload_date.desc()).all()
    
    # Return empty list instead of 404
    if not images:
        return {"total": 0, "images": []}
    
    result = []
    for img in images:
        file_path = img.file_path.replace('\\', '/')
        
        try:
            file_size = round(float(img.file_size_mb), 2)
        except (ValueError, TypeError):
            file_size = 0.0
        
        result.append({
            "id": img.id,
            "original_filename": img.Original_file_name,
            "saved_filename": img.Saved_file_name,
            "file_path": file_path,
            "file_size_mb": file_size,  
            "upload_date": img.Upload_date.strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return {
        "total": len(result),
        "images": result
    }


@app.get("/images/{image_id}")
async def get_image(image_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    """Get a specific image file by ID"""
    
    print(f"Fetching image_id={image_id}, user_id={user_id}")
    
    # Find image in database
    image = db.query(Image).filter(
        Image.id == image_id,
        Image.user_id == user_id
    ).first()
    
    if not image:
        print(f"Image not found in database")
        raise HTTPException(status_code=404, detail="Image not found in database")
    
    print(f"Found in DB: {image.file_path}")
    
    # Handle both forward and backward slashes
    file_path = image.file_path.replace('\\', os.sep).replace('/', os.sep)
    path = Path(file_path)
    
    print(f"Looking for file at: {path.absolute()}")
    
    if not path.exists():
        print(f"File not found on disk: {path.absolute()}")
        # List what's actually in the directory
        parent_dir = path.parent
        if parent_dir.exists():
            print(f"Files in {parent_dir}:")
            for f in parent_dir.iterdir():
                print(f"  - {f.name}")
        raise HTTPException(status_code=404, detail=f"File not found: {path}")
    
    print(f"File exists! Sending...")
    
    # Return the image file
    return FileResponse(
        path=str(path),
        filename=image.Original_file_name,
        media_type="image/jpeg"
    )


@app.delete("/images/{image_id}")
async def delete_image(image_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    """Delete an image"""
    
    image = db.query(Image).filter(
        Image.id == image_id,
        Image.user_id == user_id
    ).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Delete file from disk
    file_path = image.file_path.replace('\\', os.sep).replace('/', os.sep)
    path = Path(file_path)
    
    try:
        if path.exists():
            path.unlink()
            print(f"Deleted file: {path}")
    except Exception as e:
        print(f"Error deleting file: {e}")
    
    # Delete from database
    db.delete(image)
    db.commit()
    
    return {"message": "Image deleted successfully"}
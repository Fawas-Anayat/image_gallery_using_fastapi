from sqlalchemy.orm import declarative_base , sessionmaker
from sqlalchemy import create_engine

db_url="sqlite:///./app.db"

Base=declarative_base()

engine=create_engine(db_url)

SessionLocal=sessionmaker(bind=engine)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
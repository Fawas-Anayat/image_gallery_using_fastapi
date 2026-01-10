from sqlalchemy.orm import relationship , Mapped , mapped_column
from sqlalchemy import ForeignKey , String , Integer ,LargeBinary
from database import Base 
from datetime import datetime , timedelta

class User(Base):

    __tablename__="users"

    id:Mapped[int]=mapped_column(primary_key=True)
    username:Mapped[str]=mapped_column(nullable=False)
    email:Mapped[str]=mapped_column(nullable=False,unique=True)
    hashed_password:Mapped[str]=mapped_column(nullable=False)
    created_at:Mapped[datetime]=mapped_column(default=(datetime.utcnow()))

    images=relationship("Image",back_populates="users")
                                        
class Image(Base):

    __tablename__="images"

    id:Mapped[int]=mapped_column(primary_key=True,nullable=False)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"),nullable=False)
    Originial_file_name:Mapped[str]=mapped_column(nullable=False)
    Saved_file_name:Mapped[str]=mapped_column(nullable=False)
    file_path:Mapped[str]=mapped_column(nullable=False)
    file_size_mb:Mapped[str]=mapped_column(nullable=False)
    file_type:Mapped[str]=mapped_column(nullable=False)
    Upload_date:Mapped[datetime]=mapped_column(nullable=False)


    users=relationship("User",back_populates="images")

class PasswordResetToken(Base):
    
    __tablename__="password_reset_tokens"

    id:Mapped[int]=mapped_column(primary_key=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"),nullable=False)
    created_at:Mapped[datetime]=mapped_column(default=datetime.utcnow())
    expires_at:Mapped[datetime]=mapped_column(nullable=False)

    
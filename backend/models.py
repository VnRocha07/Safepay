from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    cnpj = Column(String, unique=True, index=True)
    
    # Relacionamento One-to-One: As senhas ficam isoladas
    credential = relationship("UserCredential", back_populates="user", uselist=False, cascade="all, delete-orphan")

class UserCredential(Base):
    __tablename__ = "user_credentials"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    password_hash = Column(String)
    
    # Back-reference
    user = relationship("User", back_populates="credential")

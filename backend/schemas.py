from pydantic import BaseModel

class UserBase(BaseModel):
    nome: str
    email: str
    cnpj: str

class UserCreate(UserBase):
    senha: str

class UserResponse(UserBase):
    id: int
    
    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: str
    password: str

class UserUpdate(BaseModel):
    current_email: str
    new_email: str = None
    new_password: str = None

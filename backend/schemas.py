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

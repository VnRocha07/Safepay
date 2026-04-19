from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.responses import StreamingResponse
from backend.schemas import LoginRequest, UserCreate, UserUpdate
from sqlalchemy.orm import Session
from backend import models
from backend.database import engine, get_db
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
import io
import pandas as pd
import bcrypt
from backend.ml_service import process_excel

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Safepay Backend V2")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/register", status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        email_normalized = user.email.lower().strip()
        # Puxa conta do banco se existir (lógica para contornar contas parcialmente quebradas)
        existing = db.query(models.User).filter((models.User.email == email_normalized) | (models.User.cnpj == user.cnpj)).first()
        if existing:
            if existing.credential:
                raise HTTPException(status_code=400, detail="E-mail ou CNPJ ja registrado.")
            else:
                db.delete(existing)
                db.commit()
                
        # Hash de forma nativa e protegida contra limitação de strings utf-8
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(user.senha.encode('utf-8'), salt).decode('utf-8')
        
        db_user = models.User(nome=user.nome, email=email_normalized, cnpj=user.cnpj)
        db.add(db_user)
        db.flush() # Descarrega pro Postgres pra ele criar o id dele agora
        
        db_cred = models.UserCredential(user_id=db_user.id, password_hash=hashed_password)
        db.add(db_cred)
        # So commita quando as DUAS TABELAS estiverem criadas com exito, mantendo integridade
        db.commit() 
        
        return {"status": "success", "message": "Conta criada com sucesso!"}
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    email_normalized = request.email.lower().strip()
    db_user = db.query(models.User).filter(models.User.email == email_normalized).first()
    
    error_msg = "E-mail ou senha incorretos."
    
    if not db_user:
        raise HTTPException(status_code=401, detail=error_msg)
        
    if not db_user.credential:
        raise HTTPException(status_code=401, detail=error_msg)
         
    hashed = db_user.credential.password_hash
    if not bcrypt.checkpw(request.password.encode('utf-8'), hashed.encode('utf-8')):
        raise HTTPException(status_code=401, detail=error_msg)
        
    return {"status": "success", "message": f"Bem vindo {db_user.nome}!", "token": "fake-token", "email": db_user.email}

@app.get("/profile")
def get_profile(email: str, db: Session = Depends(get_db)):
    email_normalized = email.lower().strip()
    db_user = db.query(models.User).filter(models.User.email == email_normalized).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")
    return {
        "nome": db_user.nome,
        "email": db_user.email,
        "cnpj": db_user.cnpj
    }

@app.put("/profile")
def update_profile(update: UserUpdate, db: Session = Depends(get_db)):
    current_normalized = update.current_email.lower().strip()
    db_user = db.query(models.User).filter(models.User.email == current_normalized).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")
    
    # Atualizar email se fornecido e diferente
    if update.new_email and update.new_email.lower().strip() != db_user.email:
        new_normalized = update.new_email.lower().strip()
        exists = db.query(models.User).filter(models.User.email == new_normalized).first()
        if exists:
            raise HTTPException(status_code=400, detail="Este e-mail ja esta em uso.")
        db_user.email = new_normalized
    
    # Atualizar senha se fornecida
    if update.new_password:
        if not db_user.credential:
            raise HTTPException(status_code=500, detail="Credencial nao encontrada.")
        salt = bcrypt.gensalt()
        db_user.credential.password_hash = bcrypt.hashpw(update.new_password.encode('utf-8'), salt).decode('utf-8')
    
    db.commit()
    return {"status": "success", "message": "Perfil atualizado!", "email": db_user.email}

@app.post("/processamento")
async def importar_arquivo(file: UploadFile = File(...)):
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Apenas xlsx e suportado.")
        
    try:
        contents = await file.read()
        file_io = io.BytesIO(contents)
        
        df_processed = process_excel(file_io)
        data_json = df_processed.to_dict(orient="records")
        return {"status": "success", "data": data_json}
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

from fastapi import Request

@app.post("/exportar")
async def exportar_arquivo(request: Request):
    try:
        data = await request.json()
        df = pd.DataFrame(data)
        file_io = io.BytesIO()
        with pd.ExcelWriter(file_io, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="Resultados")
        file_io.seek(0)
        
        return StreamingResponse(
            file_io,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=relatorio_anomalias.xlsx"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

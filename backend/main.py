from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.responses import StreamingResponse
from backend.schemas import LoginRequest, UserCreate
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
        # Puxa conta do banco se existir (lógica para contornar contas parcialmente quebradas)
        existing = db.query(models.User).filter((models.User.email == user.email) | (models.User.cnpj == user.cnpj)).first()
        if existing:
            if existing.credential:
                raise HTTPException(status_code=400, detail="E-mail ou CNPJ ja registrado.")
            else:
                db.delete(existing)
                db.commit()
                
        # Hash de forma nativa e protegida contra limitação de strings utf-8
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(user.senha.encode('utf-8'), salt).decode('utf-8')
        
        db_user = models.User(nome=user.nome, email=user.email, cnpj=user.cnpj)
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
    db_user = db.query(models.User).filter(models.User.email == request.email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Usuario nao existe")
        
    if not db_user.credential:
         raise HTTPException(status_code=401, detail="Falha severa na conta! Sem credencial salva.")
         
    hashed = db_user.credential.password_hash
    if not bcrypt.checkpw(request.password.encode('utf-8'), hashed.encode('utf-8')):
        raise HTTPException(status_code=401, detail="Senha incorreta.")
        
    return {"status": "success", "message": f"Bem vindo {db_user.nome}!", "token": "fake-token"}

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

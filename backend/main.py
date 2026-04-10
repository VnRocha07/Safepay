from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from backend.schemas import LoginRequest, LoginResponse
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
import io
import pandas as pd
from backend.ml_service import process_excel

app = FastAPI(title="Safepay Backend MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    if request.email == "admin@gmail.com" and request.password == "1234":
        return LoginResponse(status="success", message="Validado", token="fake-token")
    raise HTTPException(status_code=401, detail="Credenciais invalidas")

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

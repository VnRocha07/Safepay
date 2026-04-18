import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# A URL bate com as credenciais que configuramos de forma isolada no modelo .env
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependencia basica (generator) para injecao da sessao no FastAPI por request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

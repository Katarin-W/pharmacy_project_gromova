from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel
from datetime import date
from typing import Optional
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/pharmacy_db_gromova")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class MedicineModel(Base):
    __tablename__ = "medicines"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    purpose = Column(String, nullable=True) # Теперь необязательное
    expiry_date = Column(Date)

Base.metadata.create_all(bind=engine)

# Схемы
class MedicineCreate(BaseModel):
    name: str
    description: str
    purpose: Optional[str] = None # Делаем необязательным
    expiry_date: date

class MedicineResponse(MedicineCreate):
    id: int
    class Config:
        from_attributes = True

app = FastAPI(title="Аптечка API", description="Мини-проект: Моя аптечка")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Добавить
@app.post("/medicines/", response_model=MedicineResponse)
def create_medicine(medicine: MedicineCreate, db: Session = Depends(get_db)):
    db_medicine = MedicineModel(**medicine.model_dump())
    db.add(db_medicine)
    db.commit()
    db.refresh(db_medicine)
    return db_medicine

# Получить все
@app.get("/medicines/", response_model=list[MedicineResponse])
def get_medicines(db: Session = Depends(get_db)):
    return db.query(MedicineModel).order_by(MedicineModel.expiry_date.asc()).all()

# РЕДАКТИРОВАТЬ (Новый метод!)
@app.put("/medicines/{med_id}", response_model=MedicineResponse)
def update_medicine(med_id: int, medicine: MedicineCreate, db: Session = Depends(get_db)):
    db_med = db.query(MedicineModel).filter(MedicineModel.id == med_id).first()
    if not db_med:
        raise HTTPException(status_code=404, detail="Не найдено")
    
    db_med.name = medicine.name
    db_med.description = medicine.description
    db_med.expiry_date = medicine.expiry_date
    # purpose мы не обновляем, так как убираем его из интерфейса
    
    db.commit()
    db.refresh(db_med)
    return db_med

# Удалить
@app.delete("/medicines/{med_id}")
def delete_medicine(med_id: int, db: Session = Depends(get_db)):
    med = db.query(MedicineModel).filter(MedicineModel.id == med_id).first()
    if not med:
        raise HTTPException(status_code=404, detail="Не найдено")
    db.delete(med)
    db.commit()
    return {"ok": True}
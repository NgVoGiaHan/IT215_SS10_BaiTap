from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, Field

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ShipmentModel(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), default="PREPARING")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ShipmentCreate(BaseModel):
    tracking_number: str = Field(..., min_length=1)

app = FastAPI()

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(payload: ShipmentCreate, db: Session = Depends(get_db)):
    existing_shipment = db.query(ShipmentModel).filter(ShipmentModel.tracking_number == payload.tracking_number).first()
    
    if existing_shipment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "status": "error",
                "code": 400,
                "message": "Mã vận đơn này đã tồn tại trên hệ thống",
                "field": "tracking_number",
                "timestamp": "2026-07-08T00:00:00",
                "path": "/shipments"
            }
        )
    
    try:
        new_shipment = ShipmentModel(tracking_number=payload.tracking_number)
        db.add(new_shipment)
        db.commit()
        db.refresh(new_shipment)
        
        return {
            "status": "success",
            "code": 201,
            "message": "Tạo mã vận đơn thành công!",
            "field": None,
            "timestamp": "2026-07-08T00:00:00",
            "path": "/shipments",
            "data": {
                "id": new_shipment.id,
                "tracking_number": new_shipment.tracking_number,
                "status": new_shipment.status
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "code": 500,
                "message": f"Lỗi hệ thống khi tạo vận đơn: {str(e)}",
                "field": "database",
                "timestamp": "2026-07-08T00:00:00",
                "path": "/shipments"
            }
        )
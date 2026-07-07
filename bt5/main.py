from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db" 
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class CustomerModel(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))

class MembershipModel(Base):
    __tablename__ = "memberships"
    id = Column(Integer, primary_key=True, index=True)
    card_number = Column(String(50), unique=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))

Base.metadata.create_all(bind=engine)

class MembershipCreate(BaseModel):
    card_number: str
    customer_id: int

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI()

@app.post("/memberships", status_code=status.HTTP_201_CREATED)
def create_membership(data: MembershipCreate, db: Session = Depends(get_db)):
    customer = db.query(CustomerModel).filter(CustomerModel.id == data.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "status": "error",
                "code": 404,
                "message": "Khách hàng không tồn tại trên hệ thống",
                "field": "customer_id",
                "timestamp": "2026-07-08T00:00:00",
                "path": "/memberships"
            }
        )
    
    existing_card = db.query(MembershipModel).filter(MembershipModel.card_number == data.card_number).first()
    if existing_card:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "status": "error",
                "code": 400,
                "message": "Mã số thẻ thành viên này đã được sử dụng",
                "field": "card_number",
                "timestamp": "2026-07-08T00:00:00",
                "path": "/memberships"
            }
        )
    
    new_membership = MembershipModel(card_number=data.card_number, customer_id=data.customer_id)
    try:
        db.add(new_membership)
        db.commit()
        db.refresh(new_membership)
        return {
            "status": "success",
            "code": 201,
            "message": "Đăng ký thẻ thành viên thành công!",
            "field": None,
            "timestamp": "2026-07-08T00:00:00",
            "path": "/memberships",
            "data": {
                "id": new_membership.id,
                "card_number": new_membership.card_number,
                "customer_id": new_membership.customer_id
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "code": 500,
                "message": f"Lỗi hệ thống: {str(e)}",
                "field": "database",
                "timestamp": "2026-07-08T00:00:00",
                "path": "/memberships"
            }
        )
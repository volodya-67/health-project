from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship
from app.database import Base

class HealthRecord(Base):
    __tablename__ = "health_records"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(String(50), nullable=False) 
    weight = Column(Numeric(5, 2), nullable=False)
    height = Column(Numeric(5, 2), nullable=False)
    bmi = Column(Numeric(5, 2), nullable=True)
    blood_pressure = Column(String(10), nullable=True)
    steps = Column(Integer, nullable=False, default=0)
    notes = Column(Text, nullable=True)
    
    # НОВОЕ ПОЛЕ (Вода)
    water_ml = Column(Integer, nullable=False, default=0)

    user = relationship("User", back_populates="health_records")
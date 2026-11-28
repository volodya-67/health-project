from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class HealthRecord(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False)
    weight = Column(Numeric(5, 2), nullable=False)  # кг
    height = Column(Numeric(5, 2), nullable=False)  # см
    bmi = Column(Numeric(5, 2), nullable=True)      # рассчитывается автоматически
    blood_pressure = Column(String(10), nullable=True)  # например "120/80"
    steps = Column(Integer, nullable=False, default=0)
    notes = Column(Text, nullable=True)

    # Связи
    user = relationship("User", back_populates="health_records")
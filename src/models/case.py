from sqlalchemy import Column, String, Float, Integer, DateTime, func
from src.core.database import Base

class Case(Base):
    __tablename__ = "cases"

    case_id = Column(String, primary_key=True, index=True)
    nickname = Column(String, nullable=False)
    gender = Column(String, nullable=False)
    birth_time_raw = Column(String, nullable=False)
    birth_place = Column(String, nullable=True)
    longitude = Column(Float, nullable=True)
    birth_time_solar = Column(String, nullable=False)
    
    case_source = Column(String, default="real")
    consent_status = Column(Integer, default=1)
    is_anonymized = Column(Integer, default=1)
    birth_time_confidence = Column(String, default="high")
    
    is_paid = Column(Integer, default=0)
    fee_amount = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default=func.now())

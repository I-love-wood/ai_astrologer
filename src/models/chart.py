from sqlalchemy import Column, String, ForeignKey
from src.core.database import Base

class Chart(Base):
    __tablename__ = "charts"

    chart_id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id", ondelete="CASCADE"), unique=True)
    bazi_year = Column(String, nullable=False)
    bazi_month = Column(String, nullable=False)
    bazi_day = Column(String, nullable=False)
    bazi_hour = Column(String, nullable=False)
    day_master_strength = Column(String, nullable=True)
    useful_deity = Column(String, nullable=True)
    raw_chart_json = Column(String, nullable=False)

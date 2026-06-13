from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, func
from src.core.database import Base

class AIReport(Base):
    __tablename__ = "ai_reports"

    report_id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id", ondelete="CASCADE"))
    model_name = Column(String, nullable=False)
    prompt_version = Column(String, nullable=False)
    raw_analysis = Column(String, nullable=False)
    tokens_used = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

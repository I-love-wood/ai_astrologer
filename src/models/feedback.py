from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, func
from src.core.database import Base

class Feedback(Base):
    __tablename__ = "feedbacks"

    feedback_id = Column(String, primary_key=True, index=True)
    report_id = Column(String, ForeignKey("ai_reports.report_id", ondelete="CASCADE"), unique=True)
    
    rating_character = Column(Integer, nullable=True)
    rating_career = Column(Integer, nullable=True)
    rating_wealth = Column(Integer, nullable=True)
    rating_love = Column(Integer, nullable=True)
    rating_health = Column(Integer, nullable=True)
    user_comment = Column(String, nullable=True)
    feedback_quality = Column(String, default="medium")
    created_at = Column(DateTime, server_default=func.now())

class Correction(Base):
    __tablename__ = "corrections"

    correction_id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id", ondelete="CASCADE"))
    report_id = Column(String, ForeignKey("ai_reports.report_id", ondelete="CASCADE"))
    practitioner_notes = Column(String, nullable=True)
    corrected_rating_character = Column(String, nullable=True)
    corrected_rating_career = Column(String, nullable=True)
    corrected_rating_wealth = Column(String, nullable=True)
    corrected_rating_love = Column(String, nullable=True)
    accuracy_evaluation = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class Insight(Base):
    __tablename__ = "insights"

    insight_id = Column(String, primary_key=True, index=True)
    tags = Column(String, nullable=True)
    pattern_description = Column(String, nullable=False)
    llm_deviation_notes = Column(String, nullable=False)
    rules_for_prompt = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

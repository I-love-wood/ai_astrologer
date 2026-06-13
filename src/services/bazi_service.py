# -*- coding: utf-8 -*-
import uuid
import json
from datetime import datetime
from sqlalchemy.orm import Session
from src.models.case import Case
from src.models.chart import Chart
from src.models.report import AIReport
from src.models.feedback import Feedback, Correction, Insight
from src.bazi.engine import calculate_bazi

def create_case_and_chart(
    db: Session,
    nickname: str,
    gender: str,
    birth_time_raw: datetime,
    birth_place: str,
    longitude: float,
    case_source: str = "real",
    birth_time_confidence: str = "high"
) -> tuple:
    """
    运行精密排盘，创建并保存 Case 与 Chart 到数据库
    """
    # 1. 运行排盘计算
    bazi_data = calculate_bazi(birth_time_raw, gender, longitude)
    
    case_id = f"case_{uuid.uuid4().hex[:8]}"
    
    # 2. 创建 Case 实体
    db_case = Case(
        case_id=case_id,
        nickname=nickname,
        gender=gender,
        birth_time_raw=birth_time_raw.strftime("%Y-%m-%d %H:%M"),
        birth_place=birth_place,
        longitude=longitude,
        birth_time_solar=bazi_data["birth_datetime_solar"],
        case_source=case_source,
        consent_status=1,
        is_anonymized=1,
        birth_time_confidence=birth_time_confidence,
        is_paid=0,
        fee_amount=0.0
    )
    
    # 3. 创建 Chart 实体
    chart_id = f"chart_{case_id}"
    bz = bazi_data["bazi"]
    db_chart = Chart(
        chart_id=chart_id,
        case_id=case_id,
        bazi_year=bz["year"],
        bazi_month=bz["month"],
        bazi_day=bz["day"],
        bazi_hour=bz["hour"],
        day_master_strength=bz["day_master"],  # 对应 seeds 中 day_master
        useful_deity=None,  # 喜用神由 LLM 分析给出，排盘时为 None
        raw_chart_json=json.dumps(bazi_data, ensure_ascii=False)
    )
    
    db.add(db_case)
    db.add(db_chart)
    db.commit()
    db.refresh(db_case)
    db.refresh(db_chart)
    
    return db_case, db_chart, bazi_data

def save_ai_report(
    db: Session,
    case_id: str,
    model_name: str,
    prompt_version: str,
    raw_analysis: str,
    tokens_used: int
) -> AIReport:
    """
    保存生成的 AI 分析报告到数据库
    """
    # 建立对应的 report_id
    suffix = case_id[5:] if case_id.startswith("case_") else uuid.uuid4().hex[:8]
    report_id = f"report_{suffix}"
    
    # 清理已有的同 case_id 报告，保障一对一关系或唯一性
    existing_report = db.query(AIReport).filter(AIReport.case_id == case_id).first()
    if existing_report:
        db.delete(existing_report)
        db.commit()

    db_report = AIReport(
        report_id=report_id,
        case_id=case_id,
        model_name=model_name,
        prompt_version=prompt_version,
        raw_analysis=raw_analysis,
        tokens_used=tokens_used
    )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report

def save_feedback_and_correction(
    db: Session,
    case_id: str,
    report_id: str,
    rating_character: int,
    rating_career: int,
    rating_wealth: int,
    rating_love: int,
    rating_health: int,
    user_comment: str,
    feedback_quality: str,
    practitioner_notes: str,
    insight_desc: str = None
) -> tuple:
    """
    保存用户反馈分值与文字细节，及命理师纠偏备注和经验建议
    """
    # 清理已有的同 report_id 反馈与修正，以防唯一约束报错
    existing_fb = db.query(Feedback).filter(Feedback.report_id == report_id).first()
    if existing_fb:
        db.delete(existing_fb)
        
    existing_cor = db.query(Correction).filter(Correction.report_id == report_id).first()
    if existing_cor:
        db.delete(existing_cor)
        
    suffix = case_id[5:] if case_id.startswith("case_") else uuid.uuid4().hex[:8]
    
    feedback_id = f"fb_{suffix}"
    db_feedback = Feedback(
        feedback_id=feedback_id,
        report_id=report_id,
        rating_character=rating_character,
        rating_career=rating_career,
        rating_wealth=rating_wealth,
        rating_love=rating_love,
        rating_health=rating_health,
        user_comment=user_comment,
        feedback_quality=feedback_quality
    )
    
    correction_id = f"cor_{suffix}"
    db_correction = Correction(
        correction_id=correction_id,
        case_id=case_id,
        report_id=report_id,
        practitioner_notes=practitioner_notes,
        corrected_rating_character=None,
        corrected_rating_career=None,
        corrected_rating_wealth=None,
        corrected_rating_love=None,
        accuracy_evaluation=None
    )
    
    db.add(db_feedback)
    db.add(db_correction)
    
    db_insight = None
    if insight_desc and insight_desc.strip():
        # 如果提供了修正建议，存入 insights
        insight_id = f"ins_{suffix}"
        
        # 清理已有的同 ID insight
        existing_ins = db.query(Insight).filter(Insight.insight_id == insight_id).first()
        if existing_ins:
            db.delete(existing_ins)
            
        db_insight = Insight(
            insight_id=insight_id,
            tags="八字修正",
            pattern_description=insight_desc,
            llm_deviation_notes="LLM在实战案例中对特定干支组合的教条误判",
            rules_for_prompt=insight_desc
        )
        db.add(db_insight)
        
    db.commit()
    db.refresh(db_feedback)
    db.refresh(db_correction)
    if db_insight:
        db.refresh(db_insight)
        
    return db_feedback, db_correction, db_insight

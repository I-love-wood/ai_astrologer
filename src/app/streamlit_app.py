# -*- coding: utf-8 -*-
import sys
import os

# 将项目根目录添加到 sys.path 中，解决 Streamlit 独立运行时的寻址问题
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd
import json
import sqlite3
from datetime import datetime

# 引入核心组件与服务层
from src.core.database import SessionLocal
from src.services.bazi_service import create_case_and_chart, save_ai_report, save_feedback_and_correction
from src.llm.report_generator import generate_report

# 设置页面配置
st.set_page_config(
    page_title="天奇AI命理师管理后台",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'astrologer.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

st.title("🔮 天奇AI命理师 - 案例与复盘管理台 (P0)")
st.markdown("---")

# 侧边栏：操作面板
st.sidebar.header("⚙️ 运营控制面板")
menu = st.sidebar.radio("功能模块", ["案例库总览", "新增排盘与分析", "添加反馈与修正", "导出案例库"])

if menu == "案例库总览":
    st.subheader("📁 历史案例与用户反馈库")
    
    if not os.path.exists(DB_PATH):
        st.warning("SQLite 数据库文件未检测到，请先执行 `python scripts/db_helper.py init` 进行初始化。")
    else:
        conn = get_connection()
        # 查询打平的数据
        df = pd.read_sql_query("""
            SELECT 
                c.case_id, c.nickname, c.gender, c.birth_time_raw, c.case_source,
                ch.bazi_year || ' ' || ch.bazi_month || ' ' || ch.bazi_day || ' ' || ch.bazi_hour AS bazi,
                f.rating_character, f.rating_career, f.rating_wealth, f.rating_love, f.rating_health,
                f.user_comment
            FROM cases c
            LEFT JOIN charts ch ON c.case_id = ch.case_id
            LEFT JOIN ai_reports r ON c.case_id = r.case_id
            LEFT JOIN feedbacks f ON r.report_id = f.report_id
            ORDER BY c.created_at DESC
        """, conn)
        conn.close()
        
        st.dataframe(df, use_container_width=True)

elif menu == "新增排盘与分析":
    st.subheader("📝 新建测试案例并生成 AI 分析")
    
    col1, col2 = st.columns(2)
    with col1:
        nickname = st.text_input("用户昵称/代号", value="测试缘主")
        gender = st.selectbox("性别", ["乾造", "坤造"])
        birth_date = st.date_input("出生日期", datetime(1995, 10, 1))
        birth_time = st.time_input("出生时间", datetime(1995, 10, 1, 12, 0).time())
        birth_place = st.text_input("出生城市", value="四川成都")
        longitude = st.number_input("出生经度", value=104.06, format="%.2f")
        case_source = st.selectbox("案例来源", ["real", "mock", "public", "paid_client"])
        
    with col2:
        st.info("💡 系统将自动进行以下处理：\n1. 依据经度与均时差换算真太阳时。\n2. 在后端通过规则库推算干支、藏干十神与五行占比。\n3. 拼装结构化上下文载入大模型进行命理分析。")
        prompt_version = st.selectbox("选择 AI 分析提示词版本", ["prompts/bazi_analysis_v1.md"])
        model_name = st.selectbox("大模型配置", ["deepseek-chat", "gpt-4o"])
        
        if st.button("🚀 运行排盘并生成报告"):
            birth_datetime = datetime.combine(birth_date, birth_time)
            db = SessionLocal()
            try:
                # 1. 运行排盘 & 写入 cases & charts
                with st.spinner("正在精密计算八字与真太阳时..."):
                    db_case, db_chart, bazi_data = create_case_and_chart(
                        db=db,
                        nickname=nickname,
                        gender=gender,
                        birth_time_raw=birth_datetime,
                        birth_place=birth_place,
                        longitude=longitude,
                        case_source=case_source
                    )
                    
                bz = bazi_data["bazi"]
                st.success(f"【干支生成】 {bz['year_pillar']}年 {bz['month_pillar']}月 {bz['day_pillar']}日 {bz['hour_pillar']}时 (真太阳时已校对: {bazi_data['birth_datetime_solar']})")
                
                # 展示排盘卡片
                with st.expander("📊 查看精密排盘计算 JSON 详情"):
                    st.json(bazi_data)
                    
                # 2. 运行 LLM 分析报告并写入 ai_reports
                with st.spinner("正在使用大模型生成深度命理报告 (可能会有网络延迟)..."):
                    report_res = generate_report(
                        bazi_data=bazi_data,
                        model_name=model_name,
                        prompt_path=prompt_version,
                        nickname=nickname,
                        birth_place=birth_place
                    )
                    
                    # 保存报告
                    db_report = save_ai_report(
                        db=db,
                        case_id=db_case.case_id,
                        model_name=report_res["model_name"],
                        prompt_version=report_res["prompt_version"],
                        raw_analysis=report_res["report_content"],
                        tokens_used=report_res["tokens_used"]
                    )
                    
                st.success(f"AI 报告生成成功！报告ID: {db_report.report_id}，消耗 Token: {db_report.tokens_used}")
                
                st.markdown("### AI 原始分析报告")
                st.markdown(db_report.raw_analysis)
                
            except Exception as e:
                st.error(f"计算或生成失败: {str(e)}")
            finally:
                db.close()

elif menu == "添加反馈与修正":
    st.subheader("💬 录入用户真实反馈与命理师修正")
    
    if not os.path.exists(DB_PATH):
        st.warning("数据库未初始化。")
    else:
        conn = get_connection()
        cases = pd.read_sql_query("SELECT case_id, nickname FROM cases", conn)
        conn.close()
        
        if cases.empty:
            st.info("案例库为空，请先在菜单中新增案例或加载种子数据。")
        else:
            case_options = {f"{row['case_id']} - {row['nickname']}": row['case_id'] for _, row in cases.iterrows()}
            selected_case_label = st.selectbox("选择要反馈的案例", list(case_options.keys()))
            selected_case_id = case_options[selected_case_label]
            
            st.write(f"正在为案例 ID: **{selected_case_id}** 添加数据...")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### 1. 用户反馈打分 (1-5星)")
                char_r = st.slider("性格诊断准确度", 1, 5, 4)
                career_r = st.slider("事业方向准确度", 1, 5, 4)
                wealth_r = st.slider("财运预测准确度", 1, 5, 4)
                love_r = st.slider("感情预测准确度", 1, 5, 4)
                health_r = st.slider("健康预警准确度", 1, 5, 4)
                user_comment = st.text_area("用户文字反馈细节", placeholder="用户反馈准或不准的地方...")
                fb_quality = st.selectbox("反馈质量", ["high", "medium", "low"])
                
            with col2:
                st.markdown("#### 2. 天奇人工修正记录")
                practitioner_notes = st.text_area("命理师专业分析纠偏备注", placeholder="输入真实的干支组合修正心得...")
                insight_desc = st.text_area("提炼通用提示词修正建议", placeholder="以后遇到类似八字，LLM应该注意什么...")
                
            if st.button("💾 保存反馈与复盘记录"):
                db = SessionLocal()
                try:
                    from src.models.report import AIReport
                    report = db.query(AIReport).filter(AIReport.case_id == selected_case_id).first()
                    if not report:
                        st.error("该案例尚未生成 AI 分析报告，请先为其生成报告再录入反馈。")
                    else:
                        db_feedback, db_correction, db_insight = save_feedback_and_correction(
                            db=db,
                            case_id=selected_case_id,
                            report_id=report.report_id,
                            rating_character=char_r,
                            rating_career=career_r,
                            rating_wealth=wealth_r,
                            rating_love=love_r,
                            rating_health=health_r,
                            user_comment=user_comment,
                            feedback_quality=fb_quality,
                            practitioner_notes=practitioner_notes,
                            insight_desc=insight_desc
                        )
                        st.success("反馈与人工修正已成功存入 SQLite 数据库！")
                except Exception as e:
                    st.error(f"保存失败: {str(e)}")
                finally:
                    db.close()

elif menu == "导出案例库":
    st.subheader("📥 导出案例库 (与 Google Sheets 桥接)")
    st.markdown("您可以一键将 SQLite 内的所有关联表打平并导出为 CSV 文件。您可以将此文件直接导入 Google Sheets 以丰富您的云端命理案例库。")
    
    if st.button("📂 导出案例库为 CSV"):
        os.system("python scripts/db_helper.py export data/cases_export.csv")
        st.success("成功导出至 `data/cases_export.csv`！")
        
        # 显示下载按钮
        if os.path.exists("data/cases_export.csv"):
            with open("data/cases_export.csv", "rb") as f:
                st.download_button(
                    label="📥 点击直接下载 CSV 文件",
                    data=f,
                    file_name="cases_export.csv",
                    mime="text/csv"
                )

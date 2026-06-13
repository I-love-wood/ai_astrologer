# -*- coding: utf-8 -*-
import sys
import os
from datetime import datetime

# 将项目 src 加入 path 使得导入正常
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.database import SessionLocal
from src.services.bazi_service import create_case_and_chart, save_ai_report
from src.llm.report_generator import generate_report

def main():
    print("========== 开始测试精密排盘与大模型分析模块 ==========")
    nickname = "天奇测试"
    gender = "乾造"
    birth_time_raw = datetime(1995, 10, 1, 12, 0)  # 1995-10-01 12:00
    birth_place = "四川成都"
    longitude = 104.06
    
    db = SessionLocal()
    try:
        # 1. 运行排盘
        print(f"\n1. 正在计算真太阳时与八字排盘...")
        db_case, db_chart, bazi_data = create_case_and_chart(
            db=db,
            nickname=nickname,
            gender=gender,
            birth_time_raw=birth_time_raw,
            birth_place=birth_place,
            longitude=longitude,
            case_source="real"
        )
        print(f"   [成功] Case ID: {db_case.case_id}")
        print(f"   [成功] 真太阳时: {bazi_data['birth_datetime_solar']}")
        bz = bazi_data["bazi"]
        print(f"   [成功] 八字干支: {bz['year_pillar']} {bz['month_pillar']} {bz['day_pillar']} {bz['hour_pillar']}")
        print(f"   [成功] 日主天干: {bz['day_master']}")
        print(f"   [成功] 核心神煞: {', '.join(bz['shen_sha'])}")
        print(f"   [成功] 五行比例: {bazi_data['five_elements_percent']}")
        
        # 2. 运行 LLM 报告生成
        print(f"\n2. 正在调用 DeepSeek API 生成命理报告 (可能需要数秒)...")
        report_res = generate_report(
            bazi_data=bazi_data,
            model_name="deepseek-chat",
            prompt_path="prompts/bazi_analysis_v1.md",
            nickname=nickname,
            birth_place=birth_place
        )
        
        # 3. 报告入库
        print(f"\n3. 正在保存 AI 报告至数据库...")
        db_report = save_ai_report(
            db=db,
            case_id=db_case.case_id,
            model_name=report_res["model_name"],
            prompt_version=report_res["prompt_version"],
            raw_analysis=report_res["report_content"],
            tokens_used=report_res["tokens_used"]
        )
        print(f"   [成功] Report ID: {db_report.report_id}")
        print(f"   [成功] 使用 Model: {db_report.model_name}")
        print(f"   [成功] Prompt 版本: {db_report.prompt_version}")
        print(f"   [成功] 消耗 Tokens: {db_report.tokens_used}")
        
        print("\n4. AI 报告内容预览:")
        print("-" * 50)
        # 打印前 500 个字符
        print(db_report.raw_analysis[:800] + "\n...(此处省略后续内容)...")
        print("-" * 50)
        print("\n========== 测试全部通过！数据已成功持久化到 SQLite 库中！ ==========")
        
    except Exception as e:
        print(f"\n[错误] 测试过程中发生异常: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    main()

import sqlite3
import json
import csv
import os
import sys

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'astrologer.db')
SEED_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'seed_cases.json')

def get_connection():
    """获取 SQLite 数据库连接并开启外键约束"""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """初始化数据库表结构"""
    print(f"正在初始化数据库: {DB_FILE} ...")
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. cases 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cases (
        case_id TEXT PRIMARY KEY,
        nickname TEXT NOT NULL,
        gender TEXT CHECK(gender IN ('乾造', '坤造')),
        birth_time_raw TEXT NOT NULL,
        birth_place TEXT,
        longitude REAL,
        birth_time_solar TEXT NOT NULL,
        case_source TEXT CHECK(case_source IN ('mock', 'real', 'public', 'paid_client')) DEFAULT 'real',
        consent_status INTEGER DEFAULT 1,
        is_anonymized INTEGER DEFAULT 1,
        birth_time_confidence TEXT CHECK(birth_time_confidence IN ('high', 'medium', 'low')) DEFAULT 'high',
        is_paid INTEGER DEFAULT 0,
        fee_amount REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # 2. charts 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS charts (
        chart_id TEXT PRIMARY KEY,
        case_id TEXT UNIQUE,
        bazi_year TEXT NOT NULL,
        bazi_month TEXT NOT NULL,
        bazi_day TEXT NOT NULL,
        bazi_hour TEXT NOT NULL,
        day_master_strength TEXT,
        useful_deity TEXT,
        raw_chart_json TEXT NOT NULL,
        FOREIGN KEY(case_id) REFERENCES cases(case_id) ON DELETE CASCADE
    );
    """)
    
    # 3. ai_reports 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_reports (
        report_id TEXT PRIMARY KEY,
        case_id TEXT,
        model_name TEXT NOT NULL,
        prompt_version TEXT NOT NULL,
        raw_analysis TEXT NOT NULL,
        tokens_used INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(case_id) REFERENCES cases(case_id) ON DELETE CASCADE
    );
    """)
    
    # 4. feedbacks 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedbacks (
        feedback_id TEXT PRIMARY KEY,
        report_id TEXT UNIQUE,
        rating_character INTEGER CHECK(rating_character BETWEEN 1 AND 5),
        rating_career INTEGER CHECK(rating_career BETWEEN 1 AND 5),
        rating_wealth INTEGER CHECK(rating_wealth BETWEEN 1 AND 5),
        rating_love INTEGER CHECK(rating_love BETWEEN 1 AND 5),
        rating_health INTEGER CHECK(rating_health BETWEEN 1 AND 5),
        user_comment TEXT,
        feedback_quality TEXT CHECK(feedback_quality IN ('high', 'medium', 'low')) DEFAULT 'medium',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(report_id) REFERENCES ai_reports(report_id) ON DELETE CASCADE
    );
    """)
    
    # 5. corrections 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS corrections (
        correction_id TEXT PRIMARY KEY,
        case_id TEXT,
        report_id TEXT,
        practitioner_notes TEXT,
        corrected_rating_character TEXT,
        corrected_rating_career TEXT,
        corrected_rating_wealth TEXT,
        corrected_rating_love TEXT,
        accuracy_evaluation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(case_id) REFERENCES cases(case_id) ON DELETE CASCADE,
        FOREIGN KEY(report_id) REFERENCES ai_reports(report_id) ON DELETE CASCADE
    );
    """)
    
    # 6. insights 表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS insights (
        insight_id TEXT PRIMARY KEY,
        tags TEXT,
        pattern_description TEXT NOT NULL,
        llm_deviation_notes TEXT NOT NULL,
        rules_for_prompt TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    conn.commit()
    conn.close()
    print("数据库初始化完成！")

def load_seed_cases():
    """从 seed_cases.json 导入初始案例与评测数据"""
    if not os.path.exists(SEED_FILE):
        print(f"找不到种子案例数据文件: {SEED_FILE}")
        return
        
    print("正在载入种子案例数据...")
    with open(SEED_FILE, 'r', encoding='utf-8') as f:
        cases_list = json.load(f)
        
    conn = get_connection()
    cursor = conn.cursor()
    
    for c in cases_list:
        case_id = c['case_id']
        # 写入 cases
        cursor.execute("""
        INSERT OR REPLACE INTO cases (case_id, nickname, gender, birth_time_raw, birth_place, longitude, birth_time_solar, case_source, consent_status, is_anonymized, birth_time_confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (case_id, c['nickname'], c['gender'], c['birth_time_raw'], c['birth_place'], c['longitude'], c['birth_time_solar'], c.get('case_source', 'real'), c.get('consent_status', 1), c.get('is_anonymized', 1), c.get('birth_time_confidence', 'high')))
        
        # 写入 charts
        chart_id = f"chart_{case_id}"
        bz = c['bazi']
        cursor.execute("""
        INSERT OR REPLACE INTO charts (chart_id, case_id, bazi_year, bazi_month, bazi_day, bazi_hour, day_master_strength, raw_chart_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (chart_id, case_id, bz['year'], bz['month'], bz['day'], bz['hour'], bz.get('day_master'), json.dumps(bz)))
        
        # 写入 ai_reports (模拟原始输出)
        report_id = f"report_{case_id}"
        cursor.execute("""
        INSERT OR REPLACE INTO ai_reports (report_id, case_id, model_name, prompt_version, raw_analysis)
        VALUES (?, ?, ?, ?, ?)
        """, (report_id, case_id, "mock-gpt-4", "prompts/bazi_analysis_v1.md#init", c['ai_report_mock']))
        
        # 写入 feedbacks
        fb = c['user_feedback']
        fb_id = f"fb_{case_id}"
        cursor.execute("""
        INSERT OR REPLACE INTO feedbacks (feedback_id, report_id, rating_character, rating_career, rating_wealth, rating_love, rating_health, user_comment, feedback_quality)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (fb_id, report_id, fb['rating_character'], fb['rating_career'], fb['rating_wealth'], fb['rating_love'], fb['rating_health'], fb['user_comment'], fb.get('feedback_quality', 'medium')))
        
        # 写入 corrections
        cor_id = f"cor_{case_id}"
        cursor.execute("""
        INSERT OR REPLACE INTO corrections (correction_id, case_id, report_id, practitioner_notes)
        VALUES (?, ?, ?, ?)
        """, (cor_id, case_id, report_id, c['practitioner_correction']))
        
        # 写入 insights
        ins_id = f"ins_{case_id}"
        cursor.execute("""
        INSERT OR REPLACE INTO insights (insight_id, tags, pattern_description, llm_deviation_notes, rules_for_prompt)
        VALUES (?, ?, ?, ?, ?)
        """, (ins_id, c.get('tags', '八字特征'), c['insight'], "LLM在实战案例中对特定干支组合的教条误判", c['insight']))
        
    conn.commit()
    conn.close()
    print(f"成功导入 {len(cases_list)} 个种子案例到数据库！")

def export_to_csv(csv_path):
    """一键打平导出为 CSV，方便直接导入 Google Sheets 进行协同分析"""
    print(f"正在导出案例库到 {csv_path} ...")
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
    SELECT 
        c.case_id, 
        c.nickname, 
        c.gender, 
        c.birth_time_raw, 
        c.birth_time_solar,
        c.case_source,
        c.consent_status,
        c.is_anonymized,
        c.birth_time_confidence,
        ch.bazi_year || '-' || ch.bazi_month || '-' || ch.bazi_day || '-' || ch.bazi_hour AS bazi_str,
        r.prompt_version,
        r.model_name,
        r.raw_analysis,
        f.rating_character,
        f.rating_career,
        f.rating_wealth,
        f.rating_love,
        f.rating_health,
        f.user_comment,
        f.feedback_quality,
        co.practitioner_notes,
        i.rules_for_prompt
    FROM cases c
    LEFT JOIN charts ch ON c.case_id = ch.case_id
    LEFT JOIN ai_reports r ON c.case_id = r.case_id
    LEFT JOIN feedbacks f ON r.report_id = f.report_id
    LEFT JOIN corrections co ON c.case_id = co.case_id
    LEFT JOIN insights i ON i.insight_id = 'ins_' || c.case_id;
    """
    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    headers = [
        'case_id', 'nickname', 'gender', 'birth_time_raw', 'birth_time_solar', 
        'case_source', 'consent_status', 'is_anonymized', 'birth_time_confidence',
        'bazi_full', 'prompt_version', 'model_name', 'raw_analysis',
        'rating_character', 'rating_career', 'rating_wealth', 'rating_love', 'rating_health',
        'user_comment', 'feedback_quality', 'practitioner_notes', 'actionable_insight'
    ]
    
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
        
    conn.close()
    print("CSV 导出成功！可直接在 Excel/Google Sheets 中打开或上传。")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("请提供操作指令: init (初始化), load (导入种子), export [file.csv] (导出CSV)")
        sys.exit(1)
        
    cmd = sys.argv[1]
    if cmd == 'init':
        init_db()
    elif cmd == 'load':
        load_seed_cases()
    elif cmd == 'export':
        csv_file = sys.argv[2] if len(sys.argv) > 2 else 'cases_export.csv'
        export_to_csv(csv_file)
    else:
        print(f"未知指令: {cmd}")

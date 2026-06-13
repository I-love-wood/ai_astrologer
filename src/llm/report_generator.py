# -*- coding: utf-8 -*-
import os
import subprocess
from datetime import datetime
from lunar_python import Lunar
from src.llm.client import LLMClient

def get_git_commit_hash() -> str:
    """
    获取 Git 的短 Commit Hash，用于版本追踪与审计
    """
    try:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
            cwd=project_root
        )
        return res.stdout.strip()
    except Exception:
        return "unknown"

def load_prompt_template(prompt_path: str = "prompts/bazi_analysis_v1.md") -> str:
    """
    自提示词文件载入系统提示词 (System Prompt)
    """
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    full_path = os.path.join(project_root, prompt_path)
    if not os.path.exists(full_path):
        # 兜底寻找
        full_path = os.path.join(os.getcwd(), prompt_path)
    
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

def format_bazi_to_context(bazi_data: dict, nickname: str = "缘主", birth_place: str = "未知") -> str:
    """
    将精密排盘引擎输出的八字 JSON 串，转换成结构化、可读性高的 Markdown 命盘上下文文本。
    对齐 prompts/bazi_analysis_v1.md 的输入上下文格式。
    """
    bz = bazi_data["bazi"]
    
    # 1. 四柱干支
    four_pillars = f"年柱 {bz['year_pillar']}，月柱 {bz['month_pillar']}，日柱 {bz['day_pillar']}，时柱 {bz['hour_pillar']}"
    
    # 2. 地支藏干与十神
    hidden_info = []
    # 年柱
    year_h = ", ".join(f"{g}({s})" for g, s in zip(bz["hidden_stems"]["year"], bz["deities_detailed"]["year_zhi"]))
    hidden_info.append(f"年柱藏干十神: {year_h}")
    # 月柱
    month_h = ", ".join(f"{g}({s})" for g, s in zip(bz["hidden_stems"]["month"], bz["deities_detailed"]["month_zhi"]))
    hidden_info.append(f"月柱藏干十神: {month_h}")
    # 日柱
    day_h = ", ".join(f"{g}({s})" for g, s in zip(bz["hidden_stems"]["day"], bz["deities_detailed"]["day_zhi"]))
    hidden_info.append(f"日柱藏干十神: {day_h}")
    # 时柱
    hour_h = ", ".join(f"{g}({s})" for g, s in zip(bz["hidden_stems"]["hour"], bz["deities_detailed"]["time_zhi"]))
    hidden_info.append(f"时柱藏干十神: {hour_h}")
    
    deities_str = "; ".join(hidden_info)
    
    # 3. 大运交接
    current_year = datetime.now().year
    current_dy_str = "未起运"
    start_age = bazi_data["da_yun"]["start_age"]
    for dy in bazi_data["da_yun"]["list"]:
        if dy["start_year"] <= current_year <= dy["end_year"]:
            current_dy_str = f"{dy['gan_zhi']}"
            break
    da_yun_str = f"{current_dy_str}运，起运年龄 {start_age} 岁"
    
    # 4. 近五年流年
    liunian_list = []
    for i in range(5):
        yr = current_year + i
        gz = Lunar.fromYmd(yr, 6, 1).getYearInGanZhi()
        liunian_list.append(f"{yr}年({gz})")
    liunian_str = "、".join(liunian_list)
    
    # 5. 五行比例
    pct = bazi_data["five_elements_percent"]
    five_elements_str = f"金 {pct['gold']}%，木 {pct['wood']}%，水 {pct['water']}%，火 {pct['fire']}%，土 {pct['earth']}%"
    
    # 6. 核心神煞
    shen_sha_str = "、".join(bz["shen_sha"]) if bz["shen_sha"] else "无"
    
    # 拼装模板
    context = f"""【命主基本信息】
- 性别：{bazi_data["gender"]}
- 真实出生公历时间：{bazi_data["birth_datetime_raw"]}
- 换算后真太阳时：{bazi_data["birth_datetime_solar"]}
- 出生地：{birth_place} (经度: {bazi_data["longitude"]}°E)

【排盘数据】
- 四柱干支：{four_pillars}
- 日元属性：{bz["day_master"]}
- 地支藏干与十神：{deities_str}
- 大运交接：{da_yun_str}
- 近五年流年干支：{liunian_str}
- 核心神煞：{shen_sha_str}
- 五行比例：{five_elements_str}
"""
    return context

def generate_report(bazi_data: dict, model_name: str = "deepseek-chat", prompt_path: str = "prompts/bazi_analysis_v1.md", nickname: str = "缘主", birth_place: str = "未知") -> dict:
    """
    读取提示词模板，组合上下文，调用 LLMClient 生成完整的命理深度分析报告。
    返回结构:
        {
            "report_content": 生成的Markdown报告,
            "prompt_version": 带Git版本Hash的路径标识,
            "tokens_used": 消耗Token总数,
            "model_name": 使用的模型名称
        }
    """
    # 1. 载入 System Prompt 提示词
    system_prompt = load_prompt_template(prompt_path)
    
    # 2. 格式化排盘 JSON 到命盘上下文作为 User Content
    user_content = format_bazi_to_context(bazi_data, nickname, birth_place)
    
    # 3. 实例化客户端并生成
    # 自动识别 provider
    provider = "deepseek" if "deepseek" in model_name.lower() else "openai"
    client = LLMClient(provider=provider)
    
    # 4. 发起调用
    report_content = client.generate(
        system_prompt=system_prompt,
        user_content=user_content,
        model_name=model_name
    )
    
    # 5. 捕获 Token 使用数与 Prompt 版本
    tokens_used = client.last_tokens_used
    git_hash = get_git_commit_hash()
    prompt_version = f"{prompt_path}#{git_hash}"
    
    return {
        "report_content": report_content,
        "prompt_version": prompt_version,
        "tokens_used": tokens_used,
        "model_name": model_name
    }

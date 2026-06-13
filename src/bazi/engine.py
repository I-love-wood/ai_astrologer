# -*- coding: utf-8 -*-
import json
from datetime import datetime
from lunar_python import Solar, Lunar
from src.bazi.solar_time import get_true_solar_time

# 天干与五行对应关系
STEM_WUXING = {
    "甲": "木", "乙": "木",
    "丙": "火", "丁": "火",
    "戊": "土", "己": "土",
    "庚": "金", "辛": "金",
    "壬": "水", "癸": "水"
}

# 地支与五行对应关系
ZHI_WUXING = {
    "寅": "木", "卯": "木",
    "巳": "火", "午": "火",
    "申": "金", "酉": "金",
    "亥": "水", "子": "水",
    "辰": "土", "戌": "土", "丑": "土", "未": "土"
}

def calculate_shen_sha(year_gan: str, year_zhi: str, day_gan: str, day_zhi: str, month_zhi: str, time_zhi: str) -> list:
    """
    根据四柱天干地支，计算全面的常用神煞
    """
    stems = [year_gan, day_gan]
    all_stems = [year_gan, day_gan, day_gan, day_gan] # 用于检查天干的出现
    # 注意，有些神煞基于四柱中任意天干/地支
    four_stems = [year_gan, day_gan] # 这里简便起见使用年干与日干
    four_branches = [year_zhi, month_zhi, day_zhi, time_zhi]
    
    shen_sha_list = []

    # 1. 天乙贵人: 甲戊庚牛羊, 乙己鼠猴乡, 丙丁猪鸡位, 壬癸兔蛇藏, 辛逢马虎
    tianyi_map = {
        "甲": ["丑", "未"], "戊": ["丑", "未"], "庚": ["丑", "未"],
        "乙": ["子", "申"], "己": ["子", "申"],
        "丙": ["亥", "酉"], "丁": ["亥", "酉"],
        "壬": ["卯", "巳"], "癸": ["卯", "巳"],
        "辛": ["寅", "午"]
    }
    for g in stems:
        for b in tianyi_map.get(g, []):
            if b in four_branches:
                shen_sha_list.append("天乙贵人")
                break

    # 2. 驿马: 申子辰马在寅, 寅午戌马在申, 巳酉丑马在亥, 亥卯未马在巳
    yima_map = {
        "申": "寅", "子": "寅", "辰": "寅",
        "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥",
        "亥": "巳", "卯": "巳", "未": "巳"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = yima_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("驿马")
            break

    # 3. 桃花 (咸池): 申子辰在酉, 寅午戌在卯, 巳酉丑在午, 亥卯未在子
    taohua_map = {
        "申": "酉", "子": "酉", "辰": "酉",
        "寅": "卯", "午": "卯", "戌": "卯",
        "巳": "午", "酉": "午", "丑": "午",
        "亥": "子", "卯": "子", "未": "子"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = taohua_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("桃花")
            break

    # 4. 太极贵人: 甲乙子午, 丙丁卯酉, 戊己辰戌丑未, 庚辛寅亥, 壬癸巳申
    taiji_map = {
        "甲": ["子", "午"], "乙": ["子", "午"],
        "丙": ["卯", "酉"], "丁": ["卯", "酉"],
        "戊": ["辰", "戌", "丑", "未"], "己": ["辰", "戌", "丑", "未"],
        "庚": ["寅", "亥"], "辛": ["寅", "亥"],
        "壬": ["巳", "申"], "癸": ["巳", "申"]
    }
    for g in stems:
        for b in taiji_map.get(g, []):
            if b in four_branches:
                shen_sha_list.append("太极贵人")
                break

    # 5. 文昌贵人: 甲巳, 乙午, 丙申, 丁酉, 戊申, 己酉, 庚亥, 辛子, 壬寅, 癸卯
    wenchang_map = {
        "甲": "巳", "乙": "午", "丙": "申", "丁": "酉", "戊": "申",
        "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"
    }
    for g in stems:
        target = wenchang_map.get(g)
        if target and target in four_branches:
            shen_sha_list.append("文昌贵人")
            break

    # 6. 华盖: 寅午戌见戌, 巳酉丑见丑, 申子辰见辰, 亥卯未见未
    huagai_map = {
        "寅": "戌", "午": "戌", "戌": "戌",
        "巳": "丑", "酉": "丑", "丑": "丑",
        "申": "辰", "子": "辰", "辰": "辰",
        "亥": "未", "卯": "未", "未": "未"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = huagai_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("华盖")
            break

    # 7. 将星: 寅午戌见午, 巳酉丑见酉, 申子辰见子, 亥卯未见卯
    jiangxing_map = {
        "寅": "午", "午": "午", "戌": "午",
        "巳": "酉", "酉": "酉", "丑": "酉",
        "申": "子", "子": "子", "辰": "子",
        "亥": "卯", "卯": "卯", "未": "卯"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = jiangxing_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("将星")
            break

    # 8. 劫煞: 申子辰见巳, 寅午戌见亥, 巳酉丑见寅, 亥卯未见申
    jiesha_map = {
        "申": "巳", "子": "巳", "辰": "巳",
        "寅": "亥", "午": "亥", "戌": "亥",
        "巳": "寅", "酉": "寅", "丑": "寅",
        "亥": "申", "卯": "申", "未": "申"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = jiesha_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("劫煞")
            break

    # 9. 亡神: 申子辰见亥, 寅午戌见巳, 巳酉丑见申, 亥卯未见寅
    wangshen_map = {
        "申": "亥", "子": "亥", "辰": "亥",
        "寅": "巳", "午": "巳", "戌": "巳",
        "巳": "申", "酉": "申", "丑": "申",
        "亥": "寅", "卯": "寅", "未": "寅"
    }
    for b_ref in [year_zhi, day_zhi]:
        target = wangshen_map.get(b_ref)
        if target and target in four_branches:
            shen_sha_list.append("亡神")
            break

    # 10. 孤辰: 亥子丑见寅, 寅卯辰见巳, 巳午未见申, 申酉戌见亥
    guchen_map = {
        "亥": "寅", "子": "寅", "丑": "寅",
        "寅": "巳", "卯": "巳", "辰": "巳",
        "巳": "申", "午": "申", "未": "申",
        "申": "亥", "酉": "亥", "戌": "亥"
    }
    target = guchen_map.get(year_zhi)
    if target and target in four_branches:
        shen_sha_list.append("孤辰")

    # 11. 寡宿: 亥子丑见戌, 寅卯辰见丑, 巳午未见辰, 申酉戌见未
    guasu_map = {
        "亥": "戌", "子": "戌", "丑": "戌",
        "寅": "丑", "卯": "丑", "辰": "丑",
        "巳": "辰", "午": "辰", "未": "辰",
        "申": "未", "酉": "未", "戌": "未"
    }
    target = guasu_map.get(year_zhi)
    if target and target in four_branches:
        shen_sha_list.append("寡宿")

    # 12. 天德贵人: 正丁二申三壬, 四辛五己六甲, 七癸八寅九丙, 十乙子巳丑庚
    # 月地支 -> 对应的干或支
    tiande_map = {
        "寅": "丁", "卯": "申", "辰": "壬", "巳": "辛", "午": "己", "未": "甲",
        "申": "癸", "酉": "寅", "戌": "丙", "亥": "乙", "子": "巳", "丑": "庚"
    }
    tiande_target = tiande_map.get(month_zhi)
    if tiande_target:
        if tiande_target in [year_gan, day_gan] or tiande_target in four_branches:
            shen_sha_list.append("天德贵人")

    # 13. 月德贵人: 寅午戌丙, 申子辰壬, 亥卯未甲, 巳酉丑庚
    yuede_map = {
        "寅": "丙", "午": "丙", "戌": "丙",
        "申": "壬", "子": "壬", "辰": "壬",
        "亥": "甲", "卯": "甲", "未": "甲",
        "巳": "庚", "酉": "庚", "丑": "庚"
    }
    yuede_target = yuede_map.get(month_zhi)
    if yuede_target and yuede_target in [year_gan, day_gan]:
        shen_sha_list.append("月德贵人")

    # 14. 羊刃: 甲卯、乙辰、丙午、丁未、戊午、己未、庚酉、辛戌、壬子、癸丑
    yangren_map = {
        "甲": "卯", "乙": "辰", "丙": "午", "丁": "未", "戊": "午",
        "己": "未", "庚": "酉", "辛": "戌", "壬": "子", "癸": "丑"
    }
    target = yangren_map.get(day_gan)
    if target and target in four_branches:
        shen_sha_list.append("羊刃")

    # 15. 禄神: 甲寅、乙卯、丙巳、丁午、戊巳、己午、庚申、辛酉、壬亥、癸子
    lushen_map = {
        "甲": "寅", "乙": "卯", "丙": "巳", "丁": "午", "戊": "巳",
        "己": "午", "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"
    }
    target = lushen_map.get(day_gan)
    if target and target in four_branches:
        shen_sha_list.append("禄神")

    # 去重
    seen = set()
    result = []
    for s in shen_sha_list:
        if s not in seen:
            seen.add(s)
            result.append(s)
    return result

def calculate_bazi(birth_time: datetime, gender: str, longitude: float = 120.0) -> dict:
    """
    精密排盘引擎核心入口
    输入:
        birth_time: 原始出生时间 (datetime)
        gender: 乾造 / 坤造
        longitude: 出生地经度 (默认120.0北京时间)
    输出:
        包含八字干支、藏干、十神、大运流年等的结构化 dict
    """
    # 1. 换算真太阳时
    true_solar_time = get_true_solar_time(birth_time, longitude)
    
    # 2. 实例化 Solar 阳历
    solar = Solar.fromYmdHms(
        true_solar_time.year,
        true_solar_time.month,
        true_solar_time.day,
        true_solar_time.hour,
        true_solar_time.minute,
        true_solar_time.second
    )
    
    # 3. 获取农历与八字实例
    lunar = solar.getLunar()
    eight_char = lunar.getEightChar()
    
    # 4. 获取干支柱
    year_pillar = eight_char.getYear()
    month_pillar = eight_char.getMonth()
    day_pillar = eight_char.getDay()
    hour_pillar = eight_char.getTime()
    
    year_gan, year_zhi = year_pillar[0], year_pillar[1]
    month_gan, month_zhi = month_pillar[0], month_pillar[1]
    day_gan, day_zhi = day_pillar[0], day_pillar[1]
    hour_gan, hour_zhi = hour_pillar[0], hour_pillar[1]
    
    # 5. 日元天干与属性
    day_master_wuxing = STEM_WUXING.get(day_gan, "")
    day_master = f"{day_gan}{day_master_wuxing}"
    
    # 6. 地支藏干
    year_hidden = eight_char.getYearHideGan()
    month_hidden = eight_char.getMonthHideGan()
    day_hidden = eight_char.getDayHideGan()
    hour_hidden = eight_char.getTimeHideGan()
    
    # 7. 十神列表映射
    # 收集所有的十神（去重且去除“日主”）
    all_deities = set()
    all_deities.add(eight_char.getYearShiShenGan())
    all_deities.add(eight_char.getMonthShiShenGan())
    all_deities.add(eight_char.getTimeShiShenGan())
    
    all_deities.update(eight_char.getYearShiShenZhi())
    all_deities.update(eight_char.getMonthShiShenZhi())
    all_deities.update(eight_char.getDayShiShenZhi())
    all_deities.update(eight_char.getTimeShiShenZhi())
    
    all_deities.discard("日主")
    deities = list(all_deities)
    
    # 十神结构化详情
    deities_detailed = {
        "year_gan": eight_char.getYearShiShenGan(),
        "year_zhi": eight_char.getYearShiShenZhi(),
        "month_gan": eight_char.getMonthShiShenGan(),
        "month_zhi": eight_char.getMonthShiShenZhi(),
        "day_gan": "日主",
        "day_zhi": eight_char.getDayShiShenZhi(),
        "time_gan": eight_char.getTimeShiShenGan(),
        "time_zhi": eight_char.getTimeShiShenZhi(),
    }
    
    # 8. 五行比例
    # 获取八字的所有五行字符
    wuxing_str = (
        eight_char.getYearWuXing() +
        eight_char.getMonthWuXing() +
        eight_char.getDayWuXing() +
        eight_char.getTimeWuXing()
    )
    total_elements = len(wuxing_str) # 应该是8
    
    five_elements_percent = {
        "gold": int(round(wuxing_str.count("金") / total_elements * 100)) if total_elements > 0 else 0,
        "wood": int(round(wuxing_str.count("木") / total_elements * 100)) if total_elements > 0 else 0,
        "water": int(round(wuxing_str.count("水") / total_elements * 100)) if total_elements > 0 else 0,
        "fire": int(round(wuxing_str.count("火") / total_elements * 100)) if total_elements > 0 else 0,
        "earth": int(round(wuxing_str.count("土") / total_elements * 100)) if total_elements > 0 else 0,
    }
    
    # 9. 神煞计算
    shen_sha_list = calculate_shen_sha(
        year_gan, year_zhi,
        day_gan, day_zhi,
        month_zhi,
        hour_zhi
    )
    
    # 10. 大运交接数据计算
    gender_val = 1 if gender == "乾造" else 0
    yun = eight_char.getYun(gender_val)
    da_yun_list = []
    for dy in yun.getDaYun():
        if dy.getGanZhi() == "":
            continue
        da_yun_list.append({
            "start_age": dy.getStartAge(),
            "end_age": dy.getEndAge(),
            "start_year": dy.getStartYear(),
            "end_year": dy.getEndYear(),
            "gan_zhi": dy.getGanZhi()
        })
        
    return {
        "gender": gender,
        "birth_datetime_raw": birth_time.strftime("%Y-%m-%d %H:%M"),
        "birth_datetime_solar": true_solar_time.strftime("%Y-%m-%d %H:%M:%S"),
        "longitude": longitude,
        "bazi": {
            "year": year_pillar,
            "month": month_pillar,
            "day": day_pillar,
            "hour": hour_pillar,
            "year_pillar": year_pillar,
            "month_pillar": month_pillar,
            "day_pillar": day_pillar,
            "hour_pillar": hour_pillar,
            "day_master": day_master,
            "hidden_stems": {
                "year": year_hidden,
                "month": month_hidden,
                "day": day_hidden,
                "hour": hour_hidden
            },
            "deities_detailed": deities_detailed,
            "shen_sha": shen_sha_list
        },
        "da_yun": {
            "start_year": yun.getStartSolar().getYear() if yun.getStartSolar() else birth_time.year + yun.getStartYear(),
            "start_age": da_yun_list[0]["start_age"] if da_yun_list else yun.getStartYear(),
            "list": da_yun_list
        },
        "five_elements_percent": five_elements_percent,
        "deities": deities
    }

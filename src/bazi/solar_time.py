# -*- coding: utf-8 -*-
import math
from datetime import datetime, timedelta

def get_true_solar_time(standard_time: datetime, longitude: float) -> datetime:
    """
    计算真太阳时
    公式: 真太阳时 = 北京时间 + 4分钟 * (出生地经度 - 120) + 均时差(E)
    """
    # 经度时差 (分钟数)
    longitude_offset_minutes = 4.0 * (longitude - 120.0)
    
    # 均时差 (Equation of Time) 近似计算
    # N 为该年中的第几天 (1-366)
    N = standard_time.timetuple().tm_yday
    # B = 2 * pi * (N - 81) / 365 (弧度)
    B = 2.0 * math.pi * (N - 81) / 365.0
    # 均时差 E (分钟)
    # E = 9.87 * sin(2B) - 7.53 * cos(B) - 1.5 * sin(B)
    equation_of_time_minutes = 9.87 * math.sin(2.0 * B) - 7.53 * math.cos(B) - 1.5 * math.sin(B)
    
    total_offset_seconds = int((longitude_offset_minutes + equation_of_time_minutes) * 60)
    
    true_solar_time = standard_time + timedelta(seconds=total_offset_seconds)
    return true_solar_time

"""单位转换工具函数"""

import math


def cm_to_inches(cm: float) -> float:
    """厘米转英寸"""
    return cm / 2.54


def inches_to_cm(inches: float) -> float:
    """英寸转厘米"""
    return inches * 2.54


def kg_to_lbs(kg: float) -> float:
    """千克转磅"""
    return kg * 2.20462


def lbs_to_kg(lbs: float) -> float:
    """磅转千克"""
    return lbs / 2.20462


def safe_log10(value: float) -> float:
    """安全的 log10，对非正值返回 NaN"""
    if value <= 0:
        return float('nan')
    return math.log10(value)

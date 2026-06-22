"""单位格式化工具 — UI 标签页共享（避免重复 _is_imperial / 单位转换逻辑）"""

from db.database import get_profile
from engine.units import kg_to_lbs, lbs_to_kg, cm_to_inches, inches_to_cm


def is_imperial() -> bool:
    """当前用户的单位偏好是否为英制"""
    p = get_profile()
    return p.get('unit_pref', 'metric') == 'imperial' if p else False


def unit_weight() -> str:
    """返回当前体重单位标签"""
    return 'lbs' if is_imperial() else 'kg'


def unit_len() -> str:
    """返回当前长度单位标签"""
    return 'in' if is_imperial() else 'cm'


def fmt_weight(kg: float, detailed: bool = False) -> str:
    """
    格式化体重显示

    Args:
        kg: 体重（千克）
        detailed: True 时附带括号中的原始值（如 "154.3 lbs (70.0 kg)"）
    """
    if is_imperial():
        lbs = kg_to_lbs(kg)
        return f'{lbs:.1f} lbs ({kg:.1f} kg)' if detailed else f'{lbs:.1f}'
    return f'{kg:.1f} kg' if detailed else f'{kg:.1f}'


def fmt_length(cm: float, detailed: bool = False) -> str:
    """
    格式化长度/围度显示

    Args:
        cm: 长度（厘米）
        detailed: True 时附带括号中的原始值
    """
    if is_imperial():
        inches = cm_to_inches(cm)
        return f'{inches:.1f} in ({cm:.1f} cm)' if detailed else f'{inches:.1f}'
    return f'{cm:.1f} cm' if detailed else f'{cm:.1f}'


def from_display_weight(val: float) -> float:
    """将用户输入的体重值转换为千克（如果是英制则从磅转换）"""
    return lbs_to_kg(val) if is_imperial() else val


def from_display_length(val: float) -> float:
    """将用户输入的长度值转换为厘米（如果是英制则从英寸转换）"""
    return inches_to_cm(val) if is_imperial() else val

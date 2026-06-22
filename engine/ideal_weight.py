"""理想体重计算 - 多种公式（数据驱动）"""

import math
from .units import cm_to_inches
from .gender import try_normalize_gender


# 理想体重公式参数表: (base_male, slope_male, base_female, slope_female)
_IDEAL_WEIGHT_FORMULAS = {
    'Robinson': (52.0, 1.9, 49.0, 1.7),
    'Miller':   (56.2, 1.41, 53.1, 1.36),
    'Hamwi':    (48.0, 2.7, 45.5, 2.2),
    'Devine':   (50.0, 2.3, 45.5, 2.3),
}


def _ideal_weight_for_gender(height_cm, base, slope):
    """通用理想体重计算（按公式参数）"""
    height_in = cm_to_inches(height_cm)
    return round(base + slope * max(0, height_in - 60), 1)


def ideal_weight(gender: str, height_cm: float, formula: str = 'Robinson') -> float:
    """
    使用指定公式计算理想体重

    Args:
        gender: 性别，'男' 或 '女'（支持 'male'/'female' 别名）
        height_cm: 身高（厘米）
        formula: 公式名称 - 'Robinson', 'Miller', 'Hamwi', 'Devine'

    Returns:
        理想体重（千克），无效输入返回 NaN
    """
    params = _IDEAL_WEIGHT_FORMULAS.get(formula)
    if params is None:
        return float('nan')

    g = try_normalize_gender(gender)
    if g == '男':
        return _ideal_weight_for_gender(height_cm, params[0], params[1])
    elif g == '女':
        return _ideal_weight_for_gender(height_cm, params[2], params[3])
    return float('nan')


# 向后兼容：保留命名函数
def ideal_weight_robinson(gender: str, height_cm: float) -> float:
    """Robinson 公式 (1983)"""
    return ideal_weight(gender, height_cm, 'Robinson')


def ideal_weight_miller(gender: str, height_cm: float) -> float:
    """Miller 公式 (1983)"""
    return ideal_weight(gender, height_cm, 'Miller')


def ideal_weight_hamwi(gender: str, height_cm: float) -> float:
    """Hamwi 公式 (1964)"""
    return ideal_weight(gender, height_cm, 'Hamwi')


def ideal_weight_devine(gender: str, height_cm: float) -> float:
    """Devine 公式 (1974)"""
    return ideal_weight(gender, height_cm, 'Devine')


def ideal_weight_range(gender: str, height_cm: float) -> dict:
    """
    综合多种公式给出理想体重范围

    使用 Robinson 公式作为中心值，结合 Miller/Hamwi/Devine
    的最小值和最大值构成范围。

    Returns:
        dict: {
            'min': 最小推荐体重(kg),
            'max': 最大推荐体重(kg),
            'mid': 中心值 - Robinson公式结果(kg),
            'formulas': {'Robinson': ..., 'Miller': ..., 'Hamwi': ..., 'Devine': ...}
        }
    """
    robinson = ideal_weight_robinson(gender, height_cm)
    miller = ideal_weight_miller(gender, height_cm)
    hamwi = ideal_weight_hamwi(gender, height_cm)
    devine = ideal_weight_devine(gender, height_cm)

    weights = [w for w in [robinson, miller, hamwi, devine] if not math.isnan(w)]
    if not weights:
        return {'min': float('nan'), 'max': float('nan'), 'mid': float('nan'), 'formulas': {}}

    return {
        'min': round(min(weights), 1),
        'max': round(max(weights), 1),
        'mid': round(robinson, 1) if not math.isnan(robinson) else round(sum(weights) / len(weights), 1),
        'formulas': {
            'Robinson': robinson,
            'Miller': miller,
            'Hamwi': hamwi,
            'Devine': devine,
        },
    }

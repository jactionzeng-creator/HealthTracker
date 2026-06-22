"""美国海军方法体脂率计算"""

import math
from .units import safe_log10
from .gender import try_normalize_gender


def body_fat_navy(
    gender: str,
    height_cm: float,
    waist_cm: float,
    neck_cm: float | None = None,
    hip_cm: float | None = None,
    age_years: int | None = None,
) -> float | None:
    """
    使用美国海军方法计算体脂率 (Body Fat Percentage)

    公式需要颈围数据（男女都需要）。
    女性还需要臀围和年龄。
    如果缺少必要数据，返回 None。

    Args:
        gender: 性别，'男' 或 '女'
        height_cm: 身高（厘米）
        waist_cm: 腰围（厘米）- 肚脐水平位置
        neck_cm: 颈围（厘米）- 喉结下方位置。None 表示相位1（数据不足）
        hip_cm: 臀围（厘米）- 女性臀部最宽处。仅女性需要
        age_years: 年龄（岁）。仅女性公式需要

    Returns:
        体脂率百分比，或 None（数据不足）

    Reference:
        Hodgdon JA, Beckett MB. "Prediction of percent body fat for U.S. Navy
        men and women from body circumferences and height." Naval Health
        Research Center, 1984.
    """
    g = try_normalize_gender(gender)

    if g == '男':
        # 男性需要颈围才能使用海军公式
        if neck_cm is None or neck_cm <= 0:
            return None
        if waist_cm <= 0 or height_cm <= 0:
            return None

        abdomen = waist_cm  # 腰围在肚脐水平
        neck = neck_cm

        # 身体密度公式
        log_abdomen_minus_neck = safe_log10(abdomen - neck)
        log_height = safe_log10(height_cm)

        if math.isnan(log_abdomen_minus_neck) or math.isnan(log_height):
            return None

        body_density = (
            1.01774
            - 0.19077 * log_abdomen_minus_neck
            + 0.15456 * log_height
        )

    elif g == '女':
        # 女性需要颈围、臀围和年龄
        if neck_cm is None or neck_cm <= 0:
            return None
        if hip_cm is None or hip_cm <= 0:
            return None
        if age_years is None or age_years <= 0:
            return None
        if waist_cm <= 0 or height_cm <= 0:
            return None

        waist = waist_cm
        hip = hip_cm
        neck = neck_cm
        age = age_years

        sum_circumferences = waist + hip - neck

        body_density = (
            1.0994921
            - 0.0009929 * sum_circumferences
            + 0.0000023 * (sum_circumferences ** 2)
            - 0.0001392 * age
        )

    else:
        return None

    # Siri 公式：从身体密度转换为体脂率
    if body_density <= 0:
        return None

    body_fat = (495.0 / body_density) - 450.0

    # 合理性检查
    if body_fat < 2.0 or body_fat > 60.0:
        return None

    return round(body_fat, 2)


def fat_mass(weight_kg: float, body_fat_pct: float) -> float | None:
    """计算脂肪质量 (kg)"""
    if weight_kg <= 0 or body_fat_pct is None or body_fat_pct < 0:
        return None
    return round(weight_kg * body_fat_pct / 100.0, 2)


def lean_body_mass(weight_kg: float, body_fat_pct: float) -> float | None:
    """计算瘦体重 (kg)"""
    fm = fat_mass(weight_kg, body_fat_pct)
    if fm is None:
        return None
    return round(weight_kg - fm, 2)

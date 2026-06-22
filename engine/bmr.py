"""BMR (基础代谢率) 计算 - Mifflin-St Jeor 公式"""

from .gender import try_normalize_gender


def bmr(gender: str, weight_kg: float, height_cm: float, age_years: int) -> float:
    """
    使用 Mifflin-St Jeor 公式计算基础代谢率 (BMR)

    该公式被认为是目前最准确的基础代谢率估算公式之一。

    Args:
        gender: 性别，'男' 或 '女' ('male' / 'female' 也支持)
        weight_kg: 体重（千克）
        height_cm: 身高（厘米）
        age_years: 年龄（岁）

    Returns:
        每日基础代谢率（千卡/天），若输入无效返回 NaN

    Reference:
        Mifflin MD, St Jeor ST, et al. "A new predictive equation for resting
        energy expenditure in healthy individuals." Am J Clin Nutr, 1990.
    """
    if weight_kg <= 0 or height_cm <= 0 or age_years <= 0:
        return float('nan')

    g = try_normalize_gender(gender)
    if g == '男':
        return 10.0 * weight_kg + 6.25 * height_cm - 5.0 * age_years + 5.0
    elif g == '女':
        return 10.0 * weight_kg + 6.25 * height_cm - 5.0 * age_years - 161.0
    else:
        return float('nan')

"""BMI 计算与分类"""


def bmi(weight_kg: float, height_cm: float) -> float:
    """
    计算 BMI (Body Mass Index)

    Args:
        weight_kg: 体重（千克）
        height_cm: 身高（厘米）

    Returns:
        BMI 值，若输入无效返回 NaN
    """
    if height_cm <= 0 or weight_kg <= 0:
        return float('nan')
    height_m = height_cm / 100.0
    return weight_kg / (height_m * height_m)


def _build_category(low, high, label, label_en, color):
    """构建分类条目（预计算 range 字符串）"""
    return {
        'low': low, 'high': high,
        'label': label, 'label_en': label_en, 'color': color,
        'range': f'{low} - {high}' if high != float('inf') else f'≥ {low}',
    }


# 亚洲-太平洋地区 BMI 分类标准（预构建）
ASIAN_BMI_CATEGORIES = [
    _build_category(0, 18.5, '偏瘦', 'Underweight', '#3498db'),
    _build_category(18.5, 23.0, '正常', 'Normal', '#2ecc71'),
    _build_category(23.0, 25.0, '超重', 'Overweight', '#f39c12'),
    _build_category(25.0, 30.0, '肥胖I级', 'Obese Class I', '#e67e22'),
    _build_category(30.0, float('inf'), '肥胖II级', 'Obese Class II', '#e74c3c'),
]

# WHO 通用 BMI 分类标准（预构建）
WHO_BMI_CATEGORIES = [
    _build_category(0, 18.5, '偏瘦', 'Underweight', '#3498db'),
    _build_category(18.5, 25.0, '正常', 'Normal', '#2ecc71'),
    _build_category(25.0, 30.0, '超重', 'Overweight', '#f39c12'),
    _build_category(30.0, 35.0, '肥胖I级', 'Obese Class I', '#e67e22'),
    _build_category(35.0, 40.0, '肥胖II级', 'Obese Class II', '#e74c3c'),
    _build_category(40.0, float('inf'), '肥胖III级', 'Obese Class III', '#c0392b'),
]

_UNKNOWN_CATEGORY = {
    'low': 0, 'high': 0,
    'label': '未知', 'label_en': 'Unknown',
    'color': '#95a5a6', 'range': '',
}


def bmi_category(bmi_value: float, asian: bool = True) -> dict:
    """
    返回 BMI 分类信息

    Args:
        bmi_value: BMI 数值
        asian: 是否使用亚洲标准（默认 True，适用于中国用户）

    Returns:
        dict: {'label': 中文标签, 'label_en': 英文标签, 'color': 颜色代码, 'range': 范围}
    """
    categories = ASIAN_BMI_CATEGORIES if asian else WHO_BMI_CATEGORIES
    for cat in categories:
        if cat['low'] <= bmi_value < cat['high']:
            return cat
    return _UNKNOWN_CATEGORY

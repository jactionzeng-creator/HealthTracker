"""体脂率分类标准"""

from .gender import try_normalize_gender

# 美国运动委员会 (ACE) 体脂率分类
# 参考: American Council on Exercise
ACE_BODY_FAT_CATEGORIES = {
    '男': [
        (0, 2, '必需脂肪', 'Essential Fat', '#e74c3c'),
        (2, 6, '运动员', 'Athletes', '#2ecc71'),
        (6, 14, '健身', 'Fitness', '#27ae60'),
        (14, 18, '可接受', 'Acceptable', '#f39c12'),
        (18, 25, '偏高', 'Above Average', '#e67e22'),
        (25, float('inf'), '肥胖', 'Obese', '#e74c3c'),
    ],
    '女': [
        (0, 10, '必需脂肪', 'Essential Fat', '#e74c3c'),
        (10, 14, '运动员', 'Athletes', '#2ecc71'),
        (14, 21, '健身', 'Fitness', '#27ae60'),
        (21, 25, '可接受', 'Acceptable', '#f39c12'),
        (25, 32, '偏高', 'Above Average', '#e67e22'),
        (32, float('inf'), '肥胖', 'Obese', '#e74c3c'),
    ],
}


def body_fat_category(gender: str, body_fat_pct: float | None) -> dict | None:
    """
    返回体脂率分类

    Args:
        gender: 性别，'男' 或 '女'
        body_fat_pct: 体脂率百分比，或 None

    Returns:
        dict 或 None
    """
    if body_fat_pct is None:
        return None

    g = try_normalize_gender(gender)
    if g not in ('男', '女'):
        return None

    categories = ACE_BODY_FAT_CATEGORIES[g]
    for low, high, label, label_en, color in categories:
        if low <= body_fat_pct < high:
            return {
                'label': label,
                'label_en': label_en,
                'color': color,
                'range': f'{low}% - {high}%' if high != float('inf') else f'≥ {low}%',
            }

    return None

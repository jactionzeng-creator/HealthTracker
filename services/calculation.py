"""计算编排服务 - 连接计算引擎和数据库"""

from datetime import date
from engine.gender import try_normalize_gender
from engine.bmi import bmi, bmi_category
from engine.bmr import bmr
from engine.body_fat import body_fat_navy, fat_mass, lean_body_mass
from engine.ideal_weight import ideal_weight_range
from engine.classification import body_fat_category


def calculate_age(birth_date_str: str) -> int:
    """从出生日期字符串计算年龄"""
    birth = date.fromisoformat(birth_date_str)
    today = date.today()
    age = today.year - birth.year
    if today.month < birth.month or (today.month == birth.month and today.day < birth.day):
        age -= 1
    return age


def calculate_all(
    gender: str,
    height_cm: float,
    weight_kg: float,
    waist_cm: float,
    age_or_birth: int | str,
    neck_cm: float | None = None,
    hip_cm: float | None = None,
) -> dict:
    """
    执行全部身体成分计算

    Args:
        gender: 性别 ('男'/'女' 或 'male'/'female')
        height_cm: 身高(cm)
        weight_kg: 体重(kg)
        waist_cm: 腰围(cm)
        age_or_birth: 年龄(int) 或 出生日期(str ISO格式)
        neck_cm: 颈围(cm)，可选
        hip_cm: 臀围(cm)，可选（仅女性需要）

    Returns:
        dict: 完整的计算结果
    """
    # 标准化性别（一次，不再让引擎层重复标准化）
    gender_cn = try_normalize_gender(gender)
    if gender_cn is None:
        gender_cn = gender  # fallback，让引擎函数自行处理

    # 处理年龄
    if isinstance(age_or_birth, str):
        age_years = calculate_age(age_or_birth)
    else:
        age_years = age_or_birth

    # BMI
    bmi_value = bmi(weight_kg, height_cm)
    bmi_cat = bmi_category(bmi_value, asian=True)

    # BMR
    bmr_value = bmr(gender_cn, weight_kg, height_cm, age_years)

    # 理想体重
    ideal_wt = ideal_weight_range(gender_cn, height_cm)

    # 体脂率（需要颈围 + 可能臀围/年龄）
    bf_pct = body_fat_navy(gender_cn, height_cm, waist_cm, neck_cm, hip_cm, age_years)

    # 体脂率分类
    bf_cat = body_fat_category(gender_cn, bf_pct)

    # 脂肪质量和瘦体重
    fm = fat_mass(weight_kg, bf_pct) if bf_pct is not None else None
    lbm = lean_body_mass(weight_kg, bf_pct) if bf_pct is not None else None

    # 判断阶段
    phase = 2 if (bf_pct is not None) else 1

    return {
        'gender': gender_cn,
        'age_years': age_years,
        'height_cm': height_cm,
        'weight_kg': weight_kg,
        'waist_cm': waist_cm,
        'neck_cm': neck_cm,
        'hip_cm': hip_cm,
        'bmi': round(bmi_value, 2),
        'bmi_category': bmi_cat,
        'bmr': round(bmr_value, 1),
        'ideal_weight': ideal_wt,
        'body_fat_pct': bf_pct,
        'body_fat_category': bf_cat,
        'fat_mass_kg': fm,
        'lean_body_mass_kg': lbm,
        'phase': phase,
    }


def format_results(results: dict) -> str:
    """将计算结果格式化为可读文本（用于结果显示）"""
    lines = []
    lines.append('=' * 40)
    lines.append('           身体成分分析报告')
    lines.append('=' * 40)
    lines.append(f"  性别: {results['gender']}")
    lines.append(f"  年龄: {results['age_years']} 岁")
    lines.append(f"  身高: {results['height_cm']} cm")
    lines.append(f"  体重: {results['weight_kg']} kg")
    lines.append(f"  腰围: {results['waist_cm']} cm")
    if results.get('neck_cm'):
        lines.append(f"  颈围: {results['neck_cm']} cm")
    if results.get('hip_cm'):
        lines.append(f"  臀围: {results['hip_cm']} cm")
    lines.append('-' * 40)

    # BMI
    bmi_val = results['bmi']
    bmi_label = results['bmi_category']['label']
    lines.append(f"  BMI: {bmi_val} — {bmi_label}")

    # BMR
    lines.append(f"  基础代谢率 (BMR): {results['bmr']} 千卡/天")

    # 理想体重
    iw = results['ideal_weight']
    lines.append(f"  理想体重范围: {iw['min']} ~ {iw['max']} kg (推荐约 {iw['mid']} kg)")

    # 体脂率
    bfp = results['body_fat_pct']
    if bfp is not None:
        bfc = results['body_fat_category']
        lines.append(f"  体脂率: {bfp}% — {bfc['label'] if bfc else '未知'}")
        lines.append(f"  脂肪质量: {results['fat_mass_kg']} kg")
        lines.append(f"  瘦体重: {results['lean_body_mass_kg']} kg")
        lines.append(f"  (使用美国海军方法，阶段{results['phase']})")
    else:
        lines.append(f"  体脂率: 需要更多数据（颈围/臀围）")
        lines.append(f"  (阶段1 — 补充颈围数据可解锁完整体脂率)")

    lines.append('=' * 40)
    return '\n'.join(lines)

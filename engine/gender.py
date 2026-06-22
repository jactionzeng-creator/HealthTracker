"""性别标准化工具 — 唯一的性别输入规范化入口"""


def normalize_gender(gender: str) -> str:
    """
    标准化性别输入为 '男' 或 '女'

    Args:
        gender: 性别字符串 ('男'/'女'/'male'/'female'/'m'/'f')

    Returns:
        '男' 或 '女'

    Raises:
        ValueError: 无效性别输入
    """
    g = gender.strip().lower() if isinstance(gender, str) else ''
    if g in ('男', 'male', 'm'):
        return '男'
    elif g in ('女', 'female', 'f'):
        return '女'
    raise ValueError(f"无效性别: '{gender}'，请使用 '男'/'女' 或 'male'/'female'")


def try_normalize_gender(gender: str) -> str | None:
    """
    尝试标准化性别，无效输入返回 None（不抛异常）

    用于引擎层函数，它们需要返回 NaN/None 而不是 raise。
    """
    try:
        return normalize_gender(gender)
    except ValueError:
        return None

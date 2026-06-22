"""CSV 导出服务"""

import csv
from datetime import datetime
from tkinter import filedialog


def export_to_csv(measurements: list[dict], filepath: str | None = None) -> str:
    """
    将测量记录导出为 CSV 文件

    Args:
        measurements: 测量记录列表
        filepath: 目标文件路径。若为 None，弹出保存对话框。

    Returns:
        实际保存的文件路径
    """
    if not measurements:
        raise ValueError("没有数据可导出")

    if filepath is None:
        # 弹出保存对话框
        default_name = f"health_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = filedialog.asksaveasfilename(
            title="导出测量数据",
            defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")],
            initialfile=default_name,
        )
        if not filepath:
            return ''  # 用户取消

    # 定义列（中文表头）
    fieldnames = [
        '日期', '体重(kg)', '腰围(cm)', '颈围(cm)', '臀围(cm)',
        'BMI', 'BMR(千卡/天)', '体脂率(%)', '阶段', '备注',
    ]
    field_keys = [
        'measured_at', 'weight_kg', 'waist_cm', 'neck_cm', 'hip_cm',
        'bmi', 'bmr', 'body_fat_pct', 'phase', 'notes',
    ]

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        for m in measurements:
            row = [m.get(key, '') for key in field_keys]
            writer.writerow(row)

    return filepath

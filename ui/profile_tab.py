"""个人资料标签页（优化版）"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from db.database import get_profile, save_profile
from services.calculation import calculate_age


class ProfileTab:
    """个人资料设置"""

    def __init__(self, parent, on_save=None):
        self.parent = parent
        self.on_save = on_save
        self.frame = ttk.Frame(parent, padding='12')
        self.frame.configure(style='TFrame')

        self.gender_var = tk.StringVar(value='男')
        self.birth_y = tk.StringVar(value='1990')
        self.birth_m = tk.StringVar(value='6')
        self.birth_d = tk.StringVar(value='15')
        self.height_var = tk.StringVar(value='170')
        self.unit_var = tk.StringVar(value='metric')

        self._build()

    def _build(self):
        # 标题
        ttk.Label(self.frame, text='个人资料', style='Title.TLabel').pack(anchor=tk.W, pady=(0, 10))

        # Card 容器
        card = ttk.LabelFrame(self.frame, text='基本信息', padding='12', style='Card.TLabelframe')
        card.pack(fill=tk.X, pady=(0, 8))

        # 第一行：性别 + 单位
        r1 = ttk.Frame(card, style='Card.TFrame')
        r1.pack(fill=tk.X, pady=3)
        ttk.Label(r1, text='性别', width=8, style='Card.TLabel',
                   anchor=tk.W).pack(side=tk.LEFT)
        ttk.Radiobutton(r1, text='男', variable=self.gender_var, value='男').pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(r1, text='女', variable=self.gender_var, value='女').pack(side=tk.LEFT, padx=(0, 30))

        ttk.Label(r1, text='单位', width=6, style='Card.TLabel',
                   anchor=tk.W).pack(side=tk.LEFT)
        ttk.Radiobutton(r1, text='公制 (cm/kg)', variable=self.unit_var, value='metric').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Radiobutton(r1, text='英制 (in/lbs)', variable=self.unit_var, value='imperial').pack(side=tk.LEFT)

        # 分隔
        ttk.Separator(card, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        # 第二行：出生日期 + 身高
        r2 = ttk.Frame(card, style='Card.TFrame')
        r2.pack(fill=tk.X, pady=3)
        ttk.Label(r2, text='出生日期', width=8, style='Card.TLabel',
                   anchor=tk.W).pack(side=tk.LEFT)

        ttk.Spinbox(r2, from_=1930, to=2020, textvariable=self.birth_y, width=5).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Label(r2, text='年', style='Card.TLabel').pack(side=tk.LEFT, padx=(0, 6))
        ttk.Spinbox(r2, from_=1, to=12, textvariable=self.birth_m, width=3).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Label(r2, text='月', style='Card.TLabel').pack(side=tk.LEFT, padx=(0, 6))
        ttk.Spinbox(r2, from_=1, to=31, textvariable=self.birth_d, width=3).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Label(r2, text='日', style='Card.TLabel').pack(side=tk.LEFT)

        self.age_lbl = ttk.Label(r2, text='', foreground='#7f8c8d', style='Card.TLabel')
        self.age_lbl.pack(side=tk.LEFT, padx=(18, 0))

        for v in [self.birth_y, self.birth_m, self.birth_d]:
            v.trace_add('write', lambda *_: self._update_age())

        # 第三行：身高
        r3 = ttk.Frame(card, style='Card.TFrame')
        r3.pack(fill=tk.X, pady=3)
        ttk.Label(r3, text='身高', width=8, style='Card.TLabel',
                   anchor=tk.W).pack(side=tk.LEFT)
        ttk.Entry(r3, textvariable=self.height_var, width=8).pack(side=tk.LEFT)
        self.height_unit_lbl = ttk.Label(r3, text='cm', foreground='#7f8c8d', style='Card.TLabel')
        self.height_unit_lbl.pack(side=tk.LEFT, padx=(5, 0))

        # 绑定单位切换
        self.unit_var.trace_add('write', lambda *_: self._on_unit_change())

        # 按钮 + 状态
        bottom = ttk.Frame(self.frame, style='TFrame')
        bottom.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(bottom, text='保存资料', command=self._save, style='Primary.TButton').pack(side=tk.LEFT)
        self.status_lbl = ttk.Label(bottom, text='', foreground='#7f8c8d', style='TLabel')
        self.status_lbl.pack(side=tk.LEFT, padx=(15, 0))

    def _on_unit_change(self):
        """单位切换时更新身高标签"""
        pref = self.unit_var.get()
        self.height_unit_lbl.config(text='cm' if pref == 'metric' else 'in')

    def _get_birth_date(self) -> date | None:
        """解析出生日期（单次解析供 get_age/get_birth_str 共享）"""
        try:
            y, m, d = int(self.birth_y.get()), int(self.birth_m.get()), int(self.birth_d.get())
            return date(y, m, d)
        except (ValueError, OverflowError):
            return None

    def _update_age(self):
        birth = self._get_birth_date()
        if birth:
            age = calculate_age(birth.isoformat())
            self.age_lbl.config(text=f'(年龄: {age} 岁)')
        else:
            self.age_lbl.config(text='')

    def get_age(self) -> int:
        birth = self._get_birth_date()
        if birth:
            return calculate_age(birth.isoformat())
        return 30

    def get_birth_str(self) -> str:
        birth = self._get_birth_date()
        if birth:
            return birth.isoformat()
        return '1990-01-01'

    def get_profile(self) -> dict | None:
        return get_profile()

    def get_unit_pref(self) -> str:
        return self.unit_var.get()

    def load_profile(self):
        p = get_profile()
        if p:
            self.gender_var.set(p['gender'])
            try:
                dob = date.fromisoformat(p['date_of_birth'])
                self.birth_y.set(str(dob.year))
                self.birth_m.set(str(dob.month))
                self.birth_d.set(str(dob.day))
            except (ValueError, TypeError):
                pass
            self.height_var.set(str(int(p['height_cm'])))
            self.unit_var.set(p.get('unit_pref', 'metric'))
            self._update_age()
            self._on_unit_change()
            self.status_lbl.config(text='已加载', foreground='#27ae60')
        else:
            self.status_lbl.config(text='请填写并保存', foreground='#e67e22')

    def _save(self):
        try:
            height = float(self.height_var.get())
            if height <= 0 or height > 300:
                raise ValueError
        except ValueError:
            messagebox.showerror('输入错误', '身高必须在 1-300 之间')
            return

        gender = self.gender_var.get()
        dob = self.get_birth_str()
        unit_pref = self.unit_var.get()

        try:
            save_profile(gender, dob, height, unit_pref)
            self.status_lbl.config(text='已保存', foreground='#27ae60')
            if self.on_save:
                self.on_save()
            messagebox.showinfo('成功', '个人资料已保存！')
        except Exception as e:
            messagebox.showerror('保存失败', str(e))

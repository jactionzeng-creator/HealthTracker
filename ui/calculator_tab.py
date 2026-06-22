"""计算器标签页（优化版）"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from db.database import get_profile, insert_measurement
from services.calculation import calculate_all
from ui.unit_utils import (
    is_imperial, unit_weight, unit_len,
    fmt_weight, fmt_length, from_display_weight, from_display_length,
)


class CalculatorTab:
    """身体成分计算器"""

    def __init__(self, parent, on_data_changed=None):
        self.parent = parent
        self.on_data_changed = on_data_changed
        self.frame = ttk.Frame(parent, padding='12')

        self.weight_var = tk.StringVar(value='70')
        self.waist_var = tk.StringVar(value='80')
        self.neck_var = tk.StringVar(value='38')
        self.hip_var = tk.StringVar(value='95')
        self.notes_var = tk.StringVar()
        self.phase_var = tk.IntVar(value=1)
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))

        self.last_results = None

        # 缓存单位标签控件
        self._unit_labels = {}

        self._build()

    # ─── 单位辅助（委托给共享模块）───

    @staticmethod
    def _is_imperial() -> bool:
        return is_imperial()

    @staticmethod
    def _get_weight_kg_s(val_str: str) -> float:
        w = float(val_str)
        return from_display_weight(w)

    def _get_weight_kg(self) -> float:
        return from_display_weight(float(self.weight_var.get()))

    def _get_cm(self, name: str) -> float | None:
        """读取长度输入，自动从英制转换"""
        val_str = getattr(self, f'{name}_var').get()
        if not val_str:
            return None
        return from_display_length(float(val_str))

    @staticmethod
    def _fmt_weight(kg: float) -> str:
        return fmt_weight(kg, detailed=True)

    @staticmethod
    def _fmt_length(cm: float) -> str:
        return fmt_length(cm, detailed=True)

    @staticmethod
    def _unit_weight() -> str:
        return unit_weight()

    @staticmethod
    def _unit_len() -> str:
        return unit_len()

    # ─── UI 构建 ───

    def _build(self):
        ttk.Label(self.frame, text='身体成分计算器', style='Title.TLabel').pack(anchor=tk.W, pady=(0, 8))

        # ── 顶部：阶段 + 日期 ──
        top = ttk.Frame(self.frame, style='TFrame')
        top.pack(fill=tk.X, pady=(0, 8))

        phase_frame = ttk.LabelFrame(top, text='计算模式', padding='6', style='Card.TLabelframe')
        phase_frame.pack(side=tk.LEFT)
        ttk.Radiobutton(phase_frame, text='阶段1 基础', variable=self.phase_var, value=1,
                         command=self._on_phase).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Radiobutton(phase_frame, text='阶段2 美国海军', variable=self.phase_var, value=2,
                         command=self._on_phase).pack(side=tk.LEFT)

        date_frame = ttk.Frame(top, style='TFrame')
        date_frame.pack(side=tk.RIGHT)
        ttk.Label(date_frame, text='日期', style='TLabel').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Entry(date_frame, textvariable=self.date_var, width=12).pack(side=tk.LEFT)
        ttk.Label(date_frame, text='YYYY-MM-DD', style='Hint.TLabel').pack(side=tk.LEFT, padx=(4, 0))

        # ── 输入卡片 ──
        input_card = ttk.LabelFrame(self.frame, text='测量数据', padding='10', style='Card.TLabelframe')
        input_card.pack(fill=tk.X, pady=(0, 8))

        grid = ttk.Frame(input_card, style='Card.TFrame')
        grid.pack(fill=tk.X)

        # 体重
        ttk.Label(grid, text='体重', width=7, style='Card.TLabel',
                   anchor=tk.W).grid(row=0, column=0, padx=(0, 8), pady=2, sticky=tk.W)
        ttk.Entry(grid, textvariable=self.weight_var, width=8).grid(row=0, column=1, padx=(0, 4), pady=2)
        self._unit_labels['weight'] = ttk.Label(grid, text='kg', style='Card.TLabel',
                                                  foreground='#7f8c8d', width=4)
        self._unit_labels['weight'].grid(row=0, column=2, pady=2, sticky=tk.W)

        # 腰围
        ttk.Label(grid, text='腰围', width=7, style='Card.TLabel',
                   anchor=tk.W).grid(row=0, column=3, padx=(20, 8), pady=2, sticky=tk.W)
        ttk.Entry(grid, textvariable=self.waist_var, width=8).grid(row=0, column=4, padx=(0, 4), pady=2)
        self._unit_labels['waist'] = ttk.Label(grid, text='cm', style='Card.TLabel',
                                                foreground='#7f8c8d', width=4)
        self._unit_labels['waist'].grid(row=0, column=5, pady=2, sticky=tk.W)
        ttk.Label(grid, text='肚脐水平', style='Hint.TLabel').grid(row=0, column=6, padx=(4, 0), pady=2)

        # 颈围（阶段2）
        ttk.Label(grid, text='颈围', width=7, style='Card.TLabel',
                   anchor=tk.W).grid(row=1, column=0, padx=(0, 8), pady=2, sticky=tk.W)
        self.neck_entry = ttk.Entry(grid, textvariable=self.neck_var, width=8)
        self.neck_entry.grid(row=1, column=1, padx=(0, 4), pady=2)
        self._unit_labels['neck'] = ttk.Label(grid, text='cm', style='Card.TLabel',
                                               foreground='#7f8c8d', width=4)
        self._unit_labels['neck'].grid(row=1, column=2, pady=2, sticky=tk.W)
        self.neck_hint = ttk.Label(grid, text='喉结下方', style='Hint.TLabel')
        self.neck_hint.grid(row=1, column=6, padx=(4, 0), pady=2)

        # 臀围（阶段2，仅女性）
        ttk.Label(grid, text='臀围', width=7, style='Card.TLabel',
                   anchor=tk.W).grid(row=1, column=3, padx=(20, 8), pady=2, sticky=tk.W)
        self.hip_entry = ttk.Entry(grid, textvariable=self.hip_var, width=8)
        self.hip_entry.grid(row=1, column=4, padx=(0, 4), pady=2)
        self._unit_labels['hip'] = ttk.Label(grid, text='cm', style='Card.TLabel',
                                              foreground='#7f8c8d', width=4)
        self._unit_labels['hip'].grid(row=1, column=5, pady=2, sticky=tk.W)
        self.hip_hint = ttk.Label(grid, text='最宽处(女)', style='Hint.TLabel')
        self.hip_hint.grid(row=1, column=6, padx=(4, 0), pady=2)

        # 备注
        ttk.Label(grid, text='备注', width=7, style='Card.TLabel',
                   anchor=tk.W).grid(row=2, column=0, padx=(0, 8), pady=(6, 0), sticky=tk.W)
        ttk.Entry(grid, textvariable=self.notes_var, width=35).grid(row=2, column=1, columnspan=5,
                                                                      padx=(0, 4), pady=(6, 0), sticky=tk.W)

        # ── 按钮 ──
        btn_row = ttk.Frame(self.frame, style='TFrame')
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text='计算', command=self._calculate, style='Primary.TButton').pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text='保存到数据库', command=self._save).pack(side=tk.LEFT)

        # ── 结果卡片 ──
        result_card = ttk.LabelFrame(self.frame, text='计算结果', padding='10', style='Card.TLabelframe')
        result_card.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(result_card, width=60, height=18, font=('Consolas', 10),
                                    wrap=tk.WORD, state=tk.DISABLED, bg='#fafafa',
                                    relief=tk.FLAT, borderwidth=0)
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # 文本标签样式
        for tag, color, fw in [
            ('title', '#2c3e50', 'bold'),
            ('good', '#27ae60', 'bold'),
            ('warn', '#e67e22', 'bold'),
            ('danger', '#e74c3c', 'bold'),
            ('info', '#3498db', 'normal'),
            ('dim', '#95a5a6', 'normal'),
            ('nl', '#2c3e50', 'normal'),
            ('hdr', '#34495e', 'bold'),
        ]:
            self.result_text.tag_configure(tag, foreground=color,
                                            font=('Microsoft YaHei', 11 if fw == 'bold' else 10, fw))

        self._on_phase()
        self._update_units()
        self._show_placeholder()

    def _update_units(self):
        """更新所有单位标签"""
        wu = self._unit_weight()
        lu = self._unit_len()
        for key in self._unit_labels:
            self._unit_labels[key].config(text=lu if key != 'weight' else wu)

    def _on_phase(self):
        """阶段切换"""
        phase = self.phase_var.get()
        show = phase == 2
        state = 'normal' if show else 'disabled'

        for w in [self.neck_entry, self.neck_hint]:
            w.config(state=state) if hasattr(w, 'config') else None

        p = get_profile()
        is_female = p and p['gender'] == '女'
        hip_state = 'normal' if (show and is_female) else 'disabled'

        for w in [self.hip_entry, self.hip_hint]:
            w.config(state=hip_state) if hasattr(w, 'config') else None

    def _show_placeholder(self):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete('1.0', tk.END)
        self.result_text.insert(tk.END, '\n  输入数据后点击"计算"查看结果\n', 'dim')
        self.result_text.config(state=tk.DISABLED)

    def _get_inputs(self):
        try:
            weight = self._get_weight_kg()
            if weight <= 0 or weight > 500:
                raise ValueError(f'体重无效')
        except ValueError:
            raise ValueError(f'体重输入无效')

        try:
            waist = self._get_cm('waist')
            if waist <= 0 or waist > 300:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError('腰围输入无效 (1-300 cm)')

        neck = hip = None
        if self.phase_var.get() == 2:
            neck = self._get_cm('neck')
            if neck is None or neck <= 0 or neck > 100:
                raise ValueError('颈围输入无效 (1-100 cm)')
            p = get_profile()
            if p and p['gender'] == '女':
                hip = self._get_cm('hip')
                if hip is None or hip <= 0 or hip > 200:
                    raise ValueError('臀围输入无效 (1-200 cm)')

        return {'weight_kg': weight, 'waist_cm': waist, 'neck_cm': neck, 'hip_cm': hip}

    def _calculate(self):
        p = get_profile()
        if not p:
            messagebox.showwarning('缺少资料', '请先在"个人资料"页设置基本信息。')
            return

        try:
            inp = self._get_inputs()
        except ValueError as e:
            messagebox.showerror('输入错误', str(e))
            return

        self.last_results = calculate_all(
            gender=p['gender'], height_cm=p['height_cm'],
            weight_kg=inp['weight_kg'], waist_cm=inp['waist_cm'],
            age_or_birth=p['date_of_birth'],
            neck_cm=inp['neck_cm'], hip_cm=inp['hip_cm'],
        )
        self._show_results(self.last_results)

    def _show_results(self, r):
        t = self.result_text
        t.config(state=tk.NORMAL)
        t.delete('1.0', tk.END)

        # 标题行
        t.insert(tk.END, '  ◆ 身体成分分析报告\n', 'title')
        t.insert(tk.END, '  ' + '─' * 42 + '\n', 'dim')
        t.insert(tk.END, f'  性别: {r["gender"]}    '
                  f'年龄: {r["age_years"]} 岁    '
                  f'身高: {self._fmt_length(r["height_cm"])}\n', 'nl')
        t.insert(tk.END, f'  体重: {self._fmt_weight(r["weight_kg"])}    '
                  f'腰围: {self._fmt_length(r["waist_cm"])}\n', 'nl')
        if r.get('neck_cm'):
            t.insert(tk.END, f'  颈围: {self._fmt_length(r["neck_cm"])}', 'nl')
        if r.get('hip_cm'):
            t.insert(tk.END, f'    臀围: {self._fmt_length(r["hip_cm"])}', 'nl')
        if r.get('neck_cm'):
            t.insert(tk.END, '\n', 'nl')
        t.insert(tk.END, '  ' + '─' * 42 + '\n', 'dim')

        # BMI
        t.insert(tk.END, f'\n  ● BMI    {r["bmi"]:.1f}  ', 'hdr')
        t.insert(tk.END, f'{r["bmi_category"]["label"]}\n', self._color_tag(r['bmi_category']['color']))

        # BMR
        t.insert(tk.END, f'  ● 基础代谢率    {r["bmr"]:.0f} 千卡/天\n', 'nl')

        # 理想体重
        iw = r['ideal_weight']
        t.insert(tk.END, f'  ● 理想体重      {iw["min"]} ~ {iw["max"]} kg  (推荐 ~{iw["mid"]} kg)\n', 'nl')

        # 体脂率
        bfp = r['body_fat_pct']
        if bfp is not None:
            bfc = r['body_fat_category']
            t.insert(tk.END, f'\n  ● 体脂率    {bfp:.1f}%  ', 'hdr')
            t.insert(tk.END, f'{bfc["label"] if bfc else ""}\n', self._color_tag(bfc['color']) if bfc else 'nl')
            t.insert(tk.END, f'    脂肪质量: {r["fat_mass_kg"]} kg    瘦体重: {r["lean_body_mass_kg"]} kg\n', 'nl')
            t.insert(tk.END, f'    (美国海军方法 · 阶段{r["phase"]})\n', 'info')
        else:
            t.insert(tk.END, f'\n  ● 体脂率    需要更多数据\n', 'warn')
            t.insert(tk.END, f'    切换到阶段2并输入颈围以计算\n', 'dim')

        t.insert(tk.END, '\n  ' + '─' * 42 + '\n', 'dim')
        t.config(state=tk.DISABLED)

    def _color_tag(self, color):
        m = {'#2ecc71': 'good', '#27ae60': 'good', '#f39c12': 'warn',
             '#e67e22': 'warn', '#e74c3c': 'danger', '#c0392b': 'danger',
             '#3498db': 'info'}
        return m.get(color, 'nl')

    def _save(self):
        if not self.last_results:
            messagebox.showwarning('无数据', '请先点击"计算"。')
            return
        r = self.last_results
        try:
            rid = insert_measurement(
                measured_at=self.date_var.get(), weight_kg=r['weight_kg'],
                waist_cm=r['waist_cm'], bmi=r['bmi'], bmr=r['bmr'],
                phase=r['phase'], neck_cm=r.get('neck_cm'), hip_cm=r.get('hip_cm'),
                body_fat_pct=r.get('body_fat_pct'),
                notes=self.notes_var.get() or None,
            )
            messagebox.showinfo('保存成功', f'记录 #{rid} 已保存')
            if self.on_data_changed:
                self.on_data_changed()
        except Exception as e:
            messagebox.showerror('保存失败', str(e))

    def refresh_units(self):
        """外部调用：单位偏好变更后刷新显示"""
        self._update_units()
        if self.last_results:
            self._show_results(self.last_results)

"""趋势图表标签页（优化版）"""

import tkinter as tk
from tkinter import ttk

from db.database import get_trend_data
from ui.unit_utils import is_imperial
from engine.units import kg_to_lbs, cm_to_inches


class ChartsTab:
    """趋势图表"""

    def __init__(self, parent):
        self.parent = parent
        self.frame = ttk.Frame(parent, padding='12')
        self.mpl_ok = False
        self.Figure = None
        self.FigureCanvasTkAgg = None
        self._check_mpl()
        self.chart_metric = tk.StringVar(value='weight_kg')
        # matplotlib 组件缓存（避免每次刷新重建）
        self._fig = None
        self._ax = None
        self._canvas = None
        self._last_data_hash = None
        self._build()

    def _check_mpl(self):
        try:
            import matplotlib
            matplotlib.use('TkAgg')
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            self.Figure = Figure
            self.FigureCanvasTkAgg = FigureCanvasTkAgg
            self.mpl_ok = True
        except ImportError:
            pass

    def _build(self):
        ttk.Label(self.frame, text='趋势图表', style='Title.TLabel').pack(anchor=tk.W, pady=(0, 8))

        if not self.mpl_ok:
            self._build_fallback()
            return

        # 指标选择按钮
        btns = ttk.Frame(self.frame, style='TFrame')
        btns.pack(fill=tk.X, pady=(0, 8))

        opts = [('体重', 'weight_kg'), ('BMI', 'bmi'), ('BMR', 'bmr'),
                ('体脂率', 'body_fat_pct'), ('腰围', 'waist_cm')]
        for label, val in opts:
            ttk.Radiobutton(btns, text=label, variable=self.chart_metric,
                            value=val, command=self.refresh).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Button(btns, text='刷新', command=self.refresh).pack(side=tk.RIGHT)

        self.chart_frame = ttk.Frame(self.frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True)
        self.refresh()

    def _build_fallback(self):
        ttk.Label(self.frame, text='matplotlib 未安装。请运行: pip install matplotlib',
                   foreground='#e67e22', style='TLabel').pack(anchor=tk.W, pady=(0, 6))

        btns = ttk.Frame(self.frame, style='TFrame')
        btns.pack(fill=tk.X, pady=(0, 8))
        for label, val in [('体重', 'weight_kg'), ('BMI', 'bmi'), ('BMR', 'bmr'),
                            ('体脂率', 'body_fat_pct'), ('腰围', 'waist_cm')]:
            ttk.Radiobutton(btns, text=label, variable=self.chart_metric,
                            value=val, command=self._update_text).pack(side=tk.LEFT, padx=(0, 12))

        self.text_chart = tk.Text(self.frame, height=14, font=('Consolas', 9),
                                   state=tk.DISABLED, bg='#fafafa')
        self.text_chart.pack(fill=tk.BOTH, expand=True)
        self._update_text()

    def _update_text(self):
        if not hasattr(self, 'text_chart'):
            return
        t = self.text_chart
        t.config(state=tk.NORMAL)
        t.delete('1.0', tk.END)

        imp = is_imperial()
        metric = self.chart_metric.get()
        labels = {'weight_kg': '体重' + ('(lbs)' if imp else '(kg)'),
                   'bmi': 'BMI', 'bmr': 'BMR(千卡/天)',
                   'body_fat_pct': '体脂率(%)',
                   'waist_cm': '腰围' + ('(in)' if imp else '(cm)')}

        try:
            data = get_trend_data(metric, limit=25)
            if not data:
                t.insert(tk.END, f'暂无{labels.get(metric, metric)}数据\n')
            else:
                # 单位转换
                vals = []
                for d in data:
                    v = d['value']
                    if imp and metric == 'weight_kg':
                        v = kg_to_lbs(v)
                    elif imp and metric == 'waist_cm':
                        v = cm_to_inches(v)
                    vals.append(v)

                t.insert(tk.END, f'{labels.get(metric, metric)} 趋势 (最近{len(data)}条):\n')
                t.insert(tk.END, '─' * 50 + '\n')
                mx, mn = max(vals), min(vals)
                rng = mx - mn if mx != mn else 1
                for d, v in zip(data, vals):
                    bar = '█' * max(1, int((v - mn) / rng * 35))
                    t.insert(tk.END, f'{d["date"]}  {v:>8.1f}  {bar}\n')
        except Exception as e:
            t.insert(tk.END, f'加载失败: {e}\n')
        t.config(state=tk.DISABLED)

    def refresh(self):
        if not self.mpl_ok:
            self._update_text()
            return

        imp = is_imperial()
        metric = self.chart_metric.get()

        labels = {
            'weight_kg': f'体重 ({"lbs" if imp else "kg"})',
            'bmi': 'BMI',
            'bmr': 'BMR (千卡/天)',
            'body_fat_pct': '体脂率 (%)',
            'waist_cm': f'腰围 ({"in" if imp else "cm"})',
        }

        try:
            data = get_trend_data(metric, limit=100)
        except Exception as e:
            ttk.Label(self.chart_frame, text=f'加载失败: {e}').pack(expand=True)
            return

        if not data:
            ttk.Label(self.chart_frame, text='暂无数据。请在计算器中添加记录。',
                       foreground='#7f8c8d').pack(expand=True)
            return

        dates = [d['date'] for d in data]
        values = []
        for d in data:
            v = d['value']
            if imp and metric == 'weight_kg':
                v = kg_to_lbs(v)
            elif imp and metric == 'waist_cm':
                v = cm_to_inches(v)
            values.append(v)

        # 检查数据是否变化，避免不必要的重绘
        data_hash = hash((metric, imp, tuple(dates), tuple(values)))
        if data_hash == self._last_data_hash and self._ax is not None:
            return  # 数据未变，跳过重绘
        self._last_data_hash = data_hash

        # 重用 Figure/Canvas，仅清除并重绘（避免销毁重建的开销）
        if self._fig is None:
            self._fig = self.Figure(figsize=(8, 3.2), dpi=100)
            self._ax = self._fig.add_subplot(111)
            self._canvas = self.FigureCanvasTkAgg(self._fig, master=self.chart_frame)
            self._canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            self._ax.clear()

        self._ax.plot(dates, values, marker='o', linewidth=2, markersize=4, color='#3498db')
        self._ax.fill_between(range(len(dates)), values, alpha=0.08, color='#3498db')
        self._ax.set_title(labels.get(metric, metric), fontsize=11, fontweight='bold')
        self._ax.grid(True, alpha=0.25)
        self._ax.tick_params(axis='x', rotation=45, labelsize=8)
        self._ax.tick_params(axis='y', labelsize=8)
        self._fig.tight_layout()
        self._canvas.draw_idle()

        # 更新统计信息标签
        if hasattr(self, '_info_label'):
            self._info_label.destroy()
        mx, mn = max(values), min(values)
        avg = sum(values) / len(values)
        info = f'数据点: {len(data)} | 最小: {mn:.1f} | 最大: {mx:.1f} | 平均: {avg:.1f}'
        self._info_label = ttk.Label(self.chart_frame, text=info, foreground='#7f8c8d',
                                     font=('Microsoft YaHei', 8))
        self._info_label.pack(anchor=tk.W, pady=(4, 0))

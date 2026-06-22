"""历史记录标签页（优化版）"""

import tkinter as tk
from tkinter import ttk, messagebox

from db.database import get_all_measurements, get_measurement_by_id, delete_measurement
from services.export import export_to_csv
from ui.unit_utils import is_imperial, fmt_weight, fmt_length


class HistoryTab:
    """测量历史记录"""

    def __init__(self, parent, on_data_changed=None):
        self.parent = parent
        self.on_data_changed = on_data_changed
        self.frame = ttk.Frame(parent, padding='12')
        self._records = []  # 缓存记录用于详情查看（避免重复 DB 查询）
        self._build()

    def _build(self):
        # 顶部
        top = ttk.Frame(self.frame, style='TFrame')
        top.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(top, text='测量历史记录', style='Title.TLabel').pack(side=tk.LEFT)

        btns = ttk.Frame(top, style='TFrame')
        btns.pack(side=tk.RIGHT)
        ttk.Button(btns, text='导出 CSV', command=self._export).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text='删除选中', command=self._delete).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text='刷新', command=self.refresh).pack(side=tk.LEFT, padx=3)

        # 表格
        tree_fr = ttk.Frame(self.frame)
        tree_fr.pack(fill=tk.BOTH, expand=True)

        self.cols = ('id', 'date', 'weight', 'waist', 'neck', 'hip', 'bmi', 'bmr', 'bf', 'phase')
        self.tree = ttk.Treeview(tree_fr, columns=self.cols, show='headings', selectmode='browse')

        self._update_headers()

        widths = {'id': 35, 'date': 90, 'weight': 70, 'waist': 70, 'neck': 65,
                   'hip': 65, 'bmi': 58, 'bmr': 72, 'bf': 68, 'phase': 48}
        for col in self.cols:
            self.tree.column(col, width=widths.get(col, 70), anchor=tk.CENTER)

        sy = ttk.Scrollbar(tree_fr, orient=tk.VERTICAL, command=self.tree.yview)
        sx = ttk.Scrollbar(tree_fr, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        sy.grid(row=0, column=1, sticky='ns')
        sx.grid(row=1, column=0, sticky='ew')
        tree_fr.rowconfigure(0, weight=1)
        tree_fr.columnconfigure(0, weight=1)

        self.tree.bind('<Double-1>', self._on_dblclick)

        self.info_lbl = ttk.Label(self.frame, text='', foreground='#7f8c8d', style='TLabel')
        self.info_lbl.pack(anchor=tk.W, pady=(4, 0))

    def _update_headers(self):
        imp = is_imperial()
        wu = 'lbs' if imp else 'kg'
        lu = 'in' if imp else 'cm'
        labels = {
            'id': 'ID', 'date': '日期',
            'weight': f'体重({wu})', 'waist': f'腰围({lu})',
            'neck': f'颈围({lu})', 'hip': f'臀围({lu})',
            'bmi': 'BMI', 'bmr': 'BMR', 'bf': '体脂率(%)', 'phase': '阶段',
        }
        for col in self.cols:
            self.tree.heading(col, text=labels[col])

    def refresh(self):
        self._update_headers()
        for item in self.tree.get_children():
            self.tree.delete(item)

        imp = is_imperial()
        self._records = get_all_measurements(limit=500)

        for r in self._records:
            if imp:
                w = fmt_weight(r['weight_kg'])
                waist = fmt_length(r['waist_cm'])
                neck = fmt_length(r['neck_cm']) if r['neck_cm'] else '-'
                hip = fmt_length(r['hip_cm']) if r['hip_cm'] else '-'
            else:
                w = f"{r['weight_kg']:.1f}"
                waist = f"{r['waist_cm']:.1f}"
                neck = f"{r['neck_cm']:.1f}" if r['neck_cm'] else '-'
                hip = f"{r['hip_cm']:.1f}" if r['hip_cm'] else '-'

            vals = (r['id'], r['measured_at'], w, waist, neck, hip,
                    f"{r['bmi']:.1f}", f"{r['bmr']:.0f}",
                    f"{r['body_fat_pct']:.1f}%" if r['body_fat_pct'] else '-',
                    f"阶段{r['phase']}")
            self.tree.insert('', tk.END, values=vals)

        self.info_lbl.config(text=f'共 {len(self._records)} 条记录')

    def _on_dblclick(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        rid = self.tree.item(sel[0])['values'][0]
        self._show_detail(rid)

    def _show_detail(self, rid):
        # 优先从缓存中查找，避免重复数据库查询
        r = None
        for cached in self._records:
            if cached['id'] == rid:
                r = cached
                break
        if r is None:
            r = get_measurement_by_id(rid)
        if not r:
            return

        w = fmt_weight(r['weight_kg'], detailed=True)
        waist = fmt_length(r['waist_cm'], detailed=True)
        neck = fmt_length(r['neck_cm'], detailed=True) if r['neck_cm'] else '未录入'
        hip = fmt_length(r['hip_cm'], detailed=True) if r['hip_cm'] else '未录入'

        bf_line = f"体脂率: {r['body_fat_pct']:.1f}%" if r['body_fat_pct'] else '体脂率: 数据不足'
        detail = '\n'.join([
            f"日期: {r['measured_at']}",
            f"体重: {w}", f"腰围: {waist}",
            f"颈围: {neck}", f"臀围: {hip}",
            f"BMI: {r['bmi']:.1f}",
            f"BMR: {r['bmr']:.0f} 千卡/天",
            bf_line,
            f"阶段: {r['phase']}",
            f"备注: {r['notes'] if r['notes'] else '-'}",
        ])
        messagebox.showinfo(f'测量记录 #{rid}', detail)

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('未选择', '请先选择一条记录。')
            return
        rid = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno('确认删除', f'确定删除记录 #{rid}？'):
            if delete_measurement(rid):
                self.refresh()
                if self.on_data_changed:
                    self.on_data_changed()

    def _export(self):
        records = get_all_measurements(limit=10000)
        if not records:
            messagebox.showwarning('无数据', '没有记录可导出。')
            return
        try:
            fp = export_to_csv(records)
            if fp:
                messagebox.showinfo('导出成功', f'已导出到:\n{fp}')
        except Exception as e:
            messagebox.showerror('导出失败', str(e))

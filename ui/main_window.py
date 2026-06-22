"""主窗口 - tkinter Notebook 多标签页（优化版）"""

import tkinter as tk
from tkinter import ttk

from db.database import init_database, get_profile
from ui.profile_tab import ProfileTab
from ui.calculator_tab import CalculatorTab
from ui.history_tab import HistoryTab
from ui.charts_tab import ChartsTab


class MainWindow:
    """体质测量桌面应用主窗口"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title('体质测量与健康管理')
        self.root.geometry('880x680')
        self.root.minsize(780, 560)
        self.root.configure(bg='#f0f2f5')

        init_database()
        self._setup_style()

        # 主容器
        main_frame = ttk.Frame(self.root, padding='8')
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 顶部标题栏
        header = ttk.Frame(main_frame)
        header.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(header, text='体质测量与健康管理',
                  font=('Microsoft YaHei', 15, 'bold')).pack(side=tk.LEFT)
        self.unit_label = ttk.Label(header, text='', foreground='#7f8c8d',
                                     font=('Microsoft YaHei', 9))
        self.unit_label.pack(side=tk.RIGHT, padx=(0, 5))

        # Notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 标签页
        self.profile_tab = ProfileTab(self.notebook, on_save=self._on_profile_change)
        self.calculator_tab = CalculatorTab(self.notebook, on_data_changed=self._on_data_changed)
        self.history_tab = HistoryTab(self.notebook, on_data_changed=self._on_data_changed)
        self.charts_tab = ChartsTab(self.notebook)

        self.notebook.add(self.profile_tab.frame, text='  个人资料  ')
        self.notebook.add(self.calculator_tab.frame, text='  计算器  ')
        self.notebook.add(self.history_tab.frame, text='  历史记录  ')
        self.notebook.add(self.charts_tab.frame, text='  趋势图表  ')

        # 状态栏
        self.status_bar = ttk.Label(self.root, text='就绪',
                                     relief=tk.SUNKEN, anchor=tk.W, padding=(8, 3))
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        # 加载已保存的个人资料（如有）
        self.profile_tab.load_profile()
        self._on_profile_change()

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')

        # 全局字体
        ft = ('Microsoft YaHei', 9)
        ft_bold = ('Microsoft YaHei', 9, 'bold')
        self.root.option_add('*Font', ft)

        # Frame 背景
        style.configure('TFrame', background='#f0f2f5')
        style.configure('Card.TFrame', background='#ffffff', relief='solid', borderwidth=1)
        style.configure('Header.TFrame', background='#f0f2f5')

        # LabelFrame
        style.configure('Card.TLabelframe', background='#ffffff', relief='solid', borderwidth=1)
        style.configure('Card.TLabelframe.Label', background='#ffffff', font=ft_bold,
                         foreground='#2c3e50')

        # Labels
        style.configure('TLabel', background='#f0f2f5', font=ft)
        style.configure('Card.TLabel', background='#ffffff', font=ft)
        style.configure('Title.TLabel', font=('Microsoft YaHei', 13, 'bold'),
                         background='#f0f2f5', foreground='#2c3e50')
        style.configure('Section.TLabel', font=ft_bold, background='#ffffff',
                         foreground='#34495e')
        style.configure('Hint.TLabel', font=('Microsoft YaHei', 8), foreground='#95a5a6',
                         background='#f0f2f5')

        # Buttons
        style.configure('TButton', font=ft, padding=(10, 4))
        style.configure('Primary.TButton', font=ft_bold)
        style.map('Primary.TButton', background=[('active', '#2980b9')])

        # Entry
        style.configure('TEntry', padding=(6, 3), font=ft)

        # Notebook
        style.configure('TNotebook', background='#f0f2f5', borderwidth=0)
        style.configure('TNotebook.Tab', padding=(16, 6), font=('Microsoft YaHei', 10),
                         borderwidth=0)
        style.map('TNotebook.Tab', background=[('selected', '#ffffff')],
                   foreground=[('selected', '#2c3e50')],
                   expand=[('selected', [0, 0, 0, 0])])

        # Treeview
        style.configure('Treeview', font=ft, rowheight=26)
        style.configure('Treeview.Heading', font=ft_bold)

        # Result tags colors
        style.configure('Green.TLabel', foreground='#27ae60', font=('Microsoft YaHei', 10, 'bold'))
        style.configure('Orange.TLabel', foreground='#e67e22', font=('Microsoft YaHei', 10, 'bold'))
        style.configure('Red.TLabel', foreground='#e74c3c', font=('Microsoft YaHei', 10, 'bold'))
        style.configure('Blue.TLabel', foreground='#3498db', font=('Microsoft YaHei', 10, 'bold'))

    def get_unit_pref(self) -> str:
        """获取当前单位偏好"""
        p = get_profile()
        return p.get('unit_pref', 'metric') if p else 'metric'

    def _on_profile_change(self, *args):
        """档案变更时刷新状态和单位显示"""
        p = get_profile()
        pref = self.get_unit_pref()
        self.unit_label.config(
            text='公制 (cm/kg)' if pref == 'metric' else '英制 (in/lbs)'
        )
        if p:
            self.status_bar.config(
                text=f"用户: {p['gender']} | 身高: {p['height_cm']}cm | 测量就绪"
            )
        else:
            self.status_bar.config(text='请先设置个人资料')
        self.calculator_tab.refresh_units()
        self._on_data_changed()

    def _on_data_changed(self):
        self.history_tab.refresh()
        self.charts_tab.refresh()

    def run(self):
        self.root.mainloop()

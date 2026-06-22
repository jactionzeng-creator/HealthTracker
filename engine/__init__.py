"""体质测量计算引擎 - 纯函数，零依赖"""

from .gender import normalize_gender, try_normalize_gender
from .bmi import bmi, bmi_category
from .bmr import bmr
from .body_fat import body_fat_navy
from .ideal_weight import ideal_weight_range
from .classification import body_fat_category
from .units import cm_to_inches, inches_to_cm, kg_to_lbs, lbs_to_kg

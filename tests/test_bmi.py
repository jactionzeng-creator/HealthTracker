"""BMI 计算测试"""

import math
import unittest
from engine.bmi import bmi, bmi_category


class TestBMI(unittest.TestCase):

    def test_bmi_normal(self):
        """正常输入：70kg, 175cm → BMI = 22.86"""
        result = bmi(70.0, 175.0)
        self.assertAlmostEqual(result, 22.86, places=2)

    def test_bmi_underweight(self):
        """偏瘦：50kg, 175cm → BMI = 16.33"""
        result = bmi(50.0, 175.0)
        self.assertAlmostEqual(result, 16.33, places=2)

    def test_bmi_overweight_asian(self):
        """超重（亚洲标准）：75kg, 175cm → BMI = 24.49"""
        result = bmi(75.0, 175.0)
        self.assertAlmostEqual(result, 24.49, places=2)

    def test_bmi_obese(self):
        """肥胖：100kg, 175cm → BMI = 32.65"""
        result = bmi(100.0, 175.0)
        self.assertAlmostEqual(result, 32.65, places=2)

    def test_bmi_zero_height(self):
        """身高为0应返回 NaN"""
        result = bmi(70.0, 0)
        self.assertTrue(math.isnan(result))

    def test_bmi_negative_weight(self):
        """体重为负应返回 NaN"""
        result = bmi(-70.0, 175.0)
        self.assertTrue(math.isnan(result))

    def test_bmi_edge_case_very_short(self):
        """极矮身高：150cm"""
        result = bmi(45.0, 150.0)
        self.assertEqual(result, 20.0)

    def test_bmi_edge_case_very_tall(self):
        """极高身高：210cm"""
        result = bmi(90.0, 210.0)
        self.assertAlmostEqual(result, 20.41, places=2)

    # --- 亚洲标准分类测试 ---

    def test_category_underweight_asian(self):
        cat = bmi_category(17.0, asian=True)
        self.assertEqual(cat['label'], '偏瘦')

    def test_category_normal_asian(self):
        cat = bmi_category(20.0, asian=True)
        self.assertEqual(cat['label'], '正常')

    def test_category_overweight_asian_lower(self):
        """亚洲标准: 23.0 是超重起点"""
        cat = bmi_category(23.0, asian=True)
        self.assertEqual(cat['label'], '超重')

    def test_category_normal_asian_upper(self):
        """亚洲标准: 22.99 仍是正常"""
        cat = bmi_category(22.9, asian=True)
        self.assertEqual(cat['label'], '正常')

    def test_category_obese1_asian(self):
        """亚洲标准: 25.0 是肥胖I级起点"""
        cat = bmi_category(25.0, asian=True)
        self.assertEqual(cat['label'], '肥胖I级')

    def test_category_obese2_asian(self):
        """亚洲标准: 30.0 是肥胖II级起点"""
        cat = bmi_category(30.0, asian=True)
        self.assertEqual(cat['label'], '肥胖II级')

    # --- WHO 标准分类测试 ---

    def test_category_normal_who(self):
        """WHO标准: 24.0 仍是正常"""
        cat = bmi_category(24.0, asian=False)
        self.assertEqual(cat['label'], '正常')

    def test_category_overweight_who(self):
        """WHO标准: 25.0 是超重起点"""
        cat = bmi_category(25.0, asian=False)
        self.assertEqual(cat['label'], '超重')

    def test_category_obese3_who(self):
        """WHO标准: 40.0 是肥胖III级起点"""
        cat = bmi_category(40.0, asian=False)
        self.assertEqual(cat['label'], '肥胖III级')

    def test_category_returns_color(self):
        cat = bmi_category(22.0, asian=True)
        self.assertIn('color', cat)
        self.assertTrue(cat['color'].startswith('#'))


if __name__ == '__main__':
    unittest.main()

"""BMR 计算测试 - Mifflin-St Jeor 公式"""

import math
import unittest
from engine.bmr import bmr


class TestBMR(unittest.TestCase):

    def test_bmr_male_typical(self):
        """男性标准输入: 80kg, 180cm, 30岁 → 1780"""
        result = bmr('男', 80.0, 180.0, 30)
        expected = 10 * 80 + 6.25 * 180 - 5 * 30 + 5
        self.assertAlmostEqual(result, expected, places=1)
        self.assertEqual(result, 1780.0)

    def test_bmr_female_typical(self):
        """女性标准输入: 60kg, 165cm, 25岁 → 1345.25"""
        result = bmr('女', 60.0, 165.0, 25)
        # 10*60 + 6.25*165 - 5*25 - 161 = 600 + 1031.25 - 125 - 161 = 1345.25
        expected = 10 * 60 + 6.25 * 165 - 5 * 25 - 161
        self.assertAlmostEqual(result, expected, places=1)
        self.assertEqual(result, 1345.25)

    def test_bmr_male_english(self):
        """英文性别输入 'male'"""
        result = bmr('male', 80.0, 180.0, 30)
        self.assertEqual(result, 1780.0)

    def test_bmr_female_english(self):
        """英文性别输入 'female'"""
        result = bmr('female', 60.0, 165.0, 25)
        self.assertEqual(result, 1345.25)

    def test_bmr_male_single_letter(self):
        """单字母性别 'm'"""
        result = bmr('m', 80.0, 180.0, 30)
        self.assertEqual(result, 1780.0)

    def test_bmr_female_single_letter(self):
        """单字母性别 'f'"""
        result = bmr('f', 60.0, 165.0, 25)
        self.assertEqual(result, 1345.25)

    def test_bmr_lightweight(self):
        """轻体重：男性 45kg, 170cm, 22岁"""
        result = bmr('男', 45.0, 170.0, 22)
        expected = 10 * 45 + 6.25 * 170 - 5 * 22 + 5
        self.assertAlmostEqual(result, expected, places=1)

    def test_bmr_heavyweight(self):
        """大体重的BMR应大于轻体重"""
        light = bmr('男', 50.0, 175.0, 30)
        heavy = bmr('男', 120.0, 175.0, 30)
        self.assertGreater(heavy, light)

    def test_bmr_zero_weight(self):
        """体重为0应返回 NaN"""
        result = bmr('男', 0, 180.0, 30)
        self.assertTrue(math.isnan(result))

    def test_bmr_negative_height(self):
        """身高为负应返回 NaN"""
        result = bmr('男', 80.0, -180.0, 30)
        self.assertTrue(math.isnan(result))

    def test_bmr_zero_age(self):
        """年龄为0应返回 NaN"""
        result = bmr('男', 80.0, 180.0, 0)
        self.assertTrue(math.isnan(result))

    def test_bmr_invalid_gender(self):
        """无效性别应返回 NaN"""
        result = bmr('未知', 80.0, 180.0, 30)
        self.assertTrue(math.isnan(result))

    def test_bmr_young_vs_old(self):
        """年轻人BMR应高于老年人"""
        young = bmr('男', 80.0, 180.0, 20)
        old = bmr('男', 80.0, 180.0, 60)
        self.assertGreater(young, old)

    def test_bmr_male_vs_female(self):
        """同体型男性BMR应高于女性"""
        male_bmr = bmr('男', 70.0, 170.0, 30)
        female_bmr = bmr('女', 70.0, 170.0, 30)
        self.assertGreater(male_bmr, female_bmr)


if __name__ == '__main__':
    unittest.main()

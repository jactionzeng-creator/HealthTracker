"""理想体重计算测试"""

import math
import unittest
from engine.ideal_weight import (
    ideal_weight_robinson,
    ideal_weight_miller,
    ideal_weight_hamwi,
    ideal_weight_devine,
    ideal_weight_range,
)


class TestIdealWeight(unittest.TestCase):

    def test_robinson_male_180cm(self):
        """180cm男性: 52 + 1.9 * (70.87 - 60) = 52 + 20.65 = 72.7"""
        result = ideal_weight_robinson('男', 180.0)
        self.assertAlmostEqual(result, 72.7, places=0)

    def test_robinson_female_165cm(self):
        """165cm女性: 49 + 1.7 * (64.96 - 60) = 49 + 8.43 = 57.4"""
        result = ideal_weight_robinson('女', 165.0)
        self.assertAlmostEqual(result, 57.4, places=0)

    def test_robinson_short_male(self):
        """低于5英尺的男性仍返回52kg"""
        result = ideal_weight_robinson('男', 150.0)  # 59 inches
        self.assertEqual(result, 52.0)

    def test_robinson_short_female(self):
        """低于5英尺的女性仍返回49kg"""
        result = ideal_weight_robinson('女', 140.0)  # 55 inches
        self.assertEqual(result, 49.0)

    def test_miller_formula(self):
        """验证 Miller 公式不抛出异常"""
        result = ideal_weight_miller('男', 180.0)
        self.assertGreater(result, 0)
        self.assertIsInstance(result, float)

    def test_hamwi_formula(self):
        """验证 Hamwi 公式不抛出异常"""
        result = ideal_weight_hamwi('女', 165.0)
        self.assertGreater(result, 0)

    def test_devine_formula(self):
        """验证 Devine 公式不抛出异常"""
        result = ideal_weight_devine('男', 175.0)
        self.assertGreater(result, 0)

    def test_ideal_weight_range_structure(self):
        """验证 return 结构"""
        r = ideal_weight_range('男', 180.0)
        self.assertIn('min', r)
        self.assertIn('max', r)
        self.assertIn('mid', r)
        self.assertIn('formulas', r)
        self.assertLessEqual(r['min'], r['max'])
        self.assertGreaterEqual(r['max'], r['mid'])

    def test_ideal_weight_range_contains_all_formulas(self):
        r = ideal_weight_range('女', 165.0)
        formulas = r['formulas']
        self.assertIn('Robinson', formulas)
        self.assertIn('Miller', formulas)
        self.assertIn('Hamwi', formulas)
        self.assertIn('Devine', formulas)

    def test_invalid_gender(self):
        result = ideal_weight_robinson('未知', 180.0)
        self.assertTrue(math.isnan(result))

    def test_male_female_difference(self):
        """同身高男性理想体重应高于女性"""
        male = ideal_weight_robinson('男', 170.0)
        female = ideal_weight_robinson('女', 170.0)
        self.assertGreater(male, female)

    def test_taller_heavier(self):
        """高个子理想体重应高于矮个子"""
        short = ideal_weight_robinson('男', 160.0)
        tall = ideal_weight_robinson('男', 190.0)
        self.assertGreater(tall, short)


if __name__ == '__main__':
    unittest.main()

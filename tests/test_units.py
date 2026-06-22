"""单位转换测试"""

import math
import unittest
from engine.units import cm_to_inches, inches_to_cm, kg_to_lbs, lbs_to_kg, safe_log10


class TestUnits(unittest.TestCase):

    def test_cm_to_inches(self):
        self.assertAlmostEqual(cm_to_inches(2.54), 1.0)
        self.assertAlmostEqual(cm_to_inches(100), 39.3701, places=3)
        self.assertAlmostEqual(cm_to_inches(0), 0.0)

    def test_inches_to_cm(self):
        self.assertAlmostEqual(inches_to_cm(1.0), 2.54)
        self.assertAlmostEqual(inches_to_cm(39.3701), 100, places=1)
        self.assertAlmostEqual(inches_to_cm(0), 0.0)

    def test_round_trip_cm_inches(self):
        """往返转换应还原原始值"""
        original = 180.0
        converted = inches_to_cm(cm_to_inches(original))
        self.assertAlmostEqual(original, converted, places=6)

    def test_kg_to_lbs(self):
        self.assertAlmostEqual(kg_to_lbs(1.0), 2.20462, places=4)
        self.assertAlmostEqual(kg_to_lbs(70.0), 154.3234, places=2)
        self.assertAlmostEqual(kg_to_lbs(0), 0.0)

    def test_lbs_to_kg(self):
        self.assertAlmostEqual(lbs_to_kg(2.20462), 1.0, places=4)
        self.assertAlmostEqual(lbs_to_kg(154.3234), 70.0, places=1)
        self.assertAlmostEqual(lbs_to_kg(0), 0.0)

    def test_round_trip_kg_lbs(self):
        """往返转换应还原原始值"""
        original = 80.0
        converted = lbs_to_kg(kg_to_lbs(original))
        self.assertAlmostEqual(original, converted, places=4)

    def test_safe_log10_positive(self):
        self.assertAlmostEqual(safe_log10(100), 2.0)
        self.assertAlmostEqual(safe_log10(1), 0.0)

    def test_safe_log10_zero(self):
        self.assertTrue(math.isnan(safe_log10(0)))

    def test_safe_log10_negative(self):
        self.assertTrue(math.isnan(safe_log10(-10)))


if __name__ == '__main__':
    unittest.main()

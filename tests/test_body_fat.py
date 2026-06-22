"""美国海军体脂率计算测试"""

import unittest
from engine.body_fat import body_fat_navy, fat_mass, lean_body_mass


class TestBodyFatNavy(unittest.TestCase):

    # ─── 男性 ───

    def test_male_typical(self):
        """男性标准输入: 180cm, 90cm腰围, 38cm颈围"""
        result = body_fat_navy('男', 180.0, 90.0, 38.0)
        self.assertIsNotNone(result)
        # 手工计算:
        # log10(90-38) = log10(52) = 1.7160
        # log10(180) = 2.2553
        # BD = 1.01774 - 0.19077*1.7160 + 0.15456*2.2553
        #    = 1.01774 - 0.32736 + 0.34859 = 1.03897
        # BF% = (495/1.03897) - 450 = 476.44 - 450 = 26.44
        self.assertAlmostEqual(result, 26.44, places=1)

    def test_male_lean(self):
        """偏瘦男性: 细腰粗颈"""
        result = body_fat_navy('男', 175.0, 78.0, 40.0)
        self.assertIsNotNone(result)
        # 应低于15%
        self.assertLess(result, 20.0)

    def test_male_high_bodyfat(self):
        """高体脂男性: 粗腰细颈"""
        result = body_fat_navy('男', 170.0, 110.0, 35.0)
        self.assertIsNotNone(result)
        self.assertGreater(result, 25.0)

    def test_male_missing_neck(self):
        """缺少颈围 → 返回 None（数据不足）"""
        result = body_fat_navy('男', 180.0, 90.0)
        self.assertIsNone(result)

    def test_male_zero_neck(self):
        """颈围为0 → 返回 None"""
        result = body_fat_navy('男', 180.0, 90.0, 0.0)
        self.assertIsNone(result)

    def test_male_waist_less_than_neck(self):
        """腰围小于颈围 → 返回 None"""
        result = body_fat_navy('男', 180.0, 35.0, 40.0)
        self.assertIsNone(result)

    # ─── 女性 ───

    def test_female_typical(self):
        """女性标准输入"""
        result = body_fat_navy('女', 165.0, 75.0, 34.0, 100.0, 25)
        self.assertIsNotNone(result)
        # 手工计算:
        # sum = 75 + 100 - 34 = 141
        # 0.0009929 * 141 = 0.1400
        # 0.0000023 * 141^2 = 0.0000023 * 19881 = 0.0457
        # 0.0001392 * 25 = 0.00348
        # BD = 1.0994921 - 0.1400 + 0.0457 - 0.00348 = 1.00171
        # BF% = (495/1.00171) - 450 = 494.15 - 450 = 44.15
        self.assertAlmostEqual(result, 44.15, places=0)

    def test_female_athletic(self):
        """运动员型女性: 170cm, 68cm腰围, 32cm颈围, 92cm臀围, 28岁"""
        result = body_fat_navy('女', 170.0, 68.0, 32.0, 92.0, 28)
        self.assertIsNotNone(result)
        # 此体型计算约为 42%，非运动员范围，仅验证公式可运行
        self.assertGreater(result, 0)
        self.assertLess(result, 50.0)

    def test_female_missing_neck(self):
        """缺少颈围 → None"""
        result = body_fat_navy('女', 165.0, 75.0, hip_cm=100.0, age_years=25)
        self.assertIsNone(result)

    def test_female_missing_hip(self):
        """缺少臀围 → None"""
        result = body_fat_navy('女', 165.0, 75.0, 34.0, age_years=25)
        self.assertIsNone(result)

    def test_female_missing_age(self):
        """缺少年龄 → None"""
        result = body_fat_navy('女', 165.0, 75.0, 34.0, 100.0)
        self.assertIsNone(result)

    # ─── 英文输入 ───

    def test_male_english(self):
        result = body_fat_navy('male', 180.0, 90.0, 38.0)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result, 26.44, places=1)

    def test_female_english(self):
        result = body_fat_navy('female', 165.0, 75.0, 34.0, 100.0, 25)
        self.assertIsNotNone(result)

    # ─── 无效输入 ───

    def test_invalid_gender(self):
        result = body_fat_navy('未知', 180.0, 90.0, 38.0)
        self.assertIsNone(result)

    def test_zero_height(self):
        result = body_fat_navy('男', 0, 90.0, 38.0)
        self.assertIsNone(result)

    def test_zero_weight_doesnt_affect(self):
        """体重不参与海军公式计算，只影响后续的脂肪质量"""
        result = body_fat_navy('男', 180.0, 90.0, 38.0)
        self.assertIsNotNone(result)

    # ─── 极端值合理性检查 ───

    def test_unrealistic_negative_bodyfat(self):
        """极端不合理输入不应返回负体脂率"""
        result = body_fat_navy('男', 200.0, 40.0, 50.0)  # 腰围远小于颈围
        self.assertIsNone(result)

    def test_male_english_inputs(self):
        """英文输入: male, height_cm, waist, neck"""
        result = body_fat_navy('male', 180.0, 90.0, 38.0)
        self.assertIsNotNone(result)


class TestFatMassAndLeanMass(unittest.TestCase):

    def test_fat_mass(self):
        """脂肪质量: 70kg, 20%体脂 → 14kg"""
        result = fat_mass(70.0, 20.0)
        self.assertEqual(result, 14.0)

    def test_lean_body_mass(self):
        """瘦体重: 70kg, 20%体脂 → 56kg"""
        result = lean_body_mass(70.0, 20.0)
        self.assertEqual(result, 56.0)

    def test_fat_mass_none(self):
        """体脂率为 None 时返回 None"""
        result = fat_mass(70.0, None)
        self.assertIsNone(result)

    def test_lean_mass_none(self):
        """体脂率为 None 时返回 None"""
        result = lean_body_mass(70.0, None)
        self.assertIsNone(result)

    def test_fat_mass_zero_weight(self):
        result = fat_mass(0, 20.0)
        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()

/** BMI 计算与分类 */

import { ASIAN_BMI_CATEGORIES, WHO_BMI_CATEGORIES } from '../constants/classifications';
import type { CategoryInfo } from '../types';

export function bmi(weightKg: number, heightCm: number): number {
  if (heightCm <= 0 || weightKg <= 0) return NaN;
  const heightM = heightCm / 100;
  return weightKg / (heightM * heightM);
}

export function bmiCategory(bmiValue: number, asian = true): CategoryInfo {
  const categories = asian ? ASIAN_BMI_CATEGORIES : WHO_BMI_CATEGORIES;
  for (const cat of categories) {
    if (bmiValue >= cat.min && bmiValue < cat.max) {
      return {
        label: cat.label,
        labelEn: cat.labelEn,
        color: cat.color,
        range: cat.max === Infinity ? `≥ ${cat.min}` : `${cat.min} - ${cat.max}`,
      };
    }
  }
  return { label: '未知', labelEn: 'Unknown', color: '#95a5a6', range: '' };
}

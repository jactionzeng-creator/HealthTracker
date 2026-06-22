/** 体脂率分类 */

import { ACE_BODY_FAT_CATEGORIES_MALE, ACE_BODY_FAT_CATEGORIES_FEMALE } from '../constants/classifications';
import type { CategoryInfo } from '../types';

export function bodyFatCategory(gender: string, bodyFatPct: number | null): CategoryInfo | null {
  if (bodyFatPct == null) return null;

  const g = gender.toLowerCase();
  const categories =
    g === '男' || g === 'male' || g === 'm' ? ACE_BODY_FAT_CATEGORIES_MALE
    : g === '女' || g === 'female' || g === 'f' ? ACE_BODY_FAT_CATEGORIES_FEMALE
    : null;

  if (!categories) return null;

  for (const cat of categories) {
    if (bodyFatPct >= cat.min && bodyFatPct < cat.max) {
      return {
        label: cat.label,
        labelEn: cat.labelEn,
        color: cat.color,
        range: cat.max === Infinity ? `≥ ${cat.min}%` : `${cat.min}% - ${cat.max}%`,
      };
    }
  }
  return null;
}

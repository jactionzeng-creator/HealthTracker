/** 美国海军方法体脂率计算 */

import { safeLog10 } from './units';

export function bodyFatNavy(
  gender: string,
  heightCm: number,
  waistCm: number,
  neckCm?: number | null,
  hipCm?: number | null,
  ageYears?: number | null,
): number | null {
  const g = gender.toLowerCase();

  if (g === '男' || g === 'male' || g === 'm') {
    if (neckCm == null || neckCm <= 0) return null;
    if (waistCm <= 0 || heightCm <= 0) return null;

    const logAbdomenMinusNeck = safeLog10(waistCm - neckCm);
    const logHeight = safeLog10(heightCm);

    if (isNaN(logAbdomenMinusNeck) || isNaN(logHeight)) return null;

    const bodyDensity = 1.01774 - 0.19077 * logAbdomenMinusNeck + 0.15456 * logHeight;
    if (bodyDensity <= 0) return null;

    const bf = (495 / bodyDensity) - 450;
    if (bf < 2 || bf > 60) return null;
    return Math.round(bf * 100) / 100;
  }

  if (g === '女' || g === 'female' || g === 'f') {
    if (neckCm == null || neckCm <= 0) return null;
    if (hipCm == null || hipCm <= 0) return null;
    if (ageYears == null || ageYears <= 0) return null;
    if (waistCm <= 0 || heightCm <= 0) return null;

    const sum = waistCm + hipCm - neckCm;
    const bodyDensity =
      1.0994921 - 0.0009929 * sum + 0.0000023 * (sum ** 2) - 0.0001392 * ageYears;

    if (bodyDensity <= 0) return null;

    const bf = (495 / bodyDensity) - 450;
    if (bf < 2 || bf > 60) return null;
    return Math.round(bf * 100) / 100;
  }

  return null;
}

export function fatMass(weightKg: number, bodyFatPct: number | null): number | null {
  if (weightKg <= 0 || bodyFatPct == null || bodyFatPct < 0) return null;
  return Math.round(weightKg * bodyFatPct / 100 * 100) / 100;
}

export function leanBodyMass(weightKg: number, bodyFatPct: number | null): number | null {
  const fm = fatMass(weightKg, bodyFatPct);
  if (fm == null) return null;
  return Math.round((weightKg - fm) * 100) / 100;
}

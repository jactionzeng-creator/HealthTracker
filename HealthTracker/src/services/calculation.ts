/** 计算编排服务 */

import { bmi, bmiCategory } from '../engine/bmi';
import { bmr } from '../engine/bmr';
import { bodyFatNavy, fatMass, leanBodyMass } from '../engine/bodyFat';
import { idealWeightRange } from '../engine/idealWeight';
import { bodyFatCategory } from '../engine/classification';
import type { CalculationResults } from '../types';

export function calculateAge(birthDateStr: string): number {
  const birth = new Date(birthDateStr);
  const today = new Date();
  let age = today.getFullYear() - birth.getFullYear();
  const m = today.getMonth() - birth.getMonth();
  if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) {
    age--;
  }
  return age;
}

export function calculateAll(params: {
  gender: string;
  heightCm: number;
  weightKg: number;
  waistCm: number;
  ageOrBirth: number | string;
  neckCm?: number | null;
  hipCm?: number | null;
}): CalculationResults {
  const { gender, heightCm, weightKg, waistCm, neckCm, hipCm } = params;
  const ageYears = typeof params.ageOrBirth === 'string'
    ? calculateAge(params.ageOrBirth)
    : params.ageOrBirth;

  // 标准化性别
  const g = gender.toLowerCase();
  const genderCn = (g === '男' || g === 'male' || g === 'm') ? '男'
    : (g === '女' || g === 'female' || g === 'f') ? '女'
    : gender;

  const bmiValue = bmi(weightKg, heightCm);
  const bmiCat = bmiCategory(bmiValue, true);
  const bmrValue = bmr(genderCn, weightKg, heightCm, ageYears);
  const idealWt = idealWeightRange(genderCn, heightCm);
  const bfPct = bodyFatNavy(genderCn, heightCm, waistCm, neckCm, hipCm, ageYears);
  const bfCat = bodyFatCategory(genderCn, bfPct);
  const fm = fatMass(weightKg, bfPct);
  const lbm = leanBodyMass(weightKg, bfPct);
  const phase: 1 | 2 = bfPct != null ? 2 : 1;

  return {
    gender: genderCn,
    ageYears,
    heightCm,
    weightKg,
    waistCm,
    neckCm: neckCm ?? null,
    hipCm: hipCm ?? null,
    bmi: Math.round(bmiValue * 100) / 100,
    bmiCategory: bmiCat,
    bmr: Math.round(bmrValue * 10) / 10,
    idealWeight: idealWt,
    bodyFatPct: bfPct,
    bodyFatCategory: bfCat,
    fatMassKg: fm,
    leanBodyMassKg: lbm,
    phase,
  };
}

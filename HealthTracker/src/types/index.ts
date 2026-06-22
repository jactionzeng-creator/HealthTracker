// ─── 基础类型 ───

export type Gender = '男' | '女' | 'male' | 'female';

export type UnitPreference = 'metric' | 'imperial';

export interface UserProfile {
  id: number;
  gender: Gender;
  dateOfBirth: string; // ISO 8601
  heightCm: number;
  unitPref: UnitPreference;
  createdAt: string;
  updatedAt: string;
}

export interface MeasurementInput {
  weightKg: number;
  waistCm: number;
  neckCm?: number;
  hipCm?: number;
}

export interface CategoryInfo {
  label: string;
  labelEn: string;
  color: string;
  range: string;
}

export interface CalculationResults {
  gender: string;
  ageYears: number;
  heightCm: number;
  weightKg: number;
  waistCm: number;
  neckCm: number | null;
  hipCm: number | null;
  bmi: number;
  bmiCategory: CategoryInfo;
  bmr: number;
  idealWeight: {
    min: number;
    max: number;
    mid: number;
    formulas: Record<string, number>;
  };
  bodyFatPct: number | null;
  bodyFatCategory: CategoryInfo | null;
  fatMassKg: number | null;
  leanBodyMassKg: number | null;
  phase: 1 | 2;
}

export interface MeasurementRecord {
  id: number;
  measuredAt: string;
  weightKg: number;
  waistCm: number;
  neckCm: number | null;
  hipCm: number | null;
  bmi: number;
  bmr: number;
  bodyFatPct: number | null;
  phase: number;
  notes: string | null;
  createdAt: string;
}

export interface TrendPoint {
  date: string;
  value: number;
}

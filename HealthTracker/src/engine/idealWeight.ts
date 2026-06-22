/** 理想体重计算 — 多种公式 */

export function idealWeightRobinson(gender: string, heightCm: number): number {
  const heightIn = heightCm / 2.54;
  const g = gender.toLowerCase();

  if (g === '男' || g === 'male' || g === 'm') {
    return Math.round((52 + 1.9 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  if (g === '女' || g === 'female' || g === 'f') {
    return Math.round((49 + 1.7 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  return NaN;
}

export function idealWeightMiller(gender: string, heightCm: number): number {
  const heightIn = heightCm / 2.54;
  const g = gender.toLowerCase();
  if (g === '男' || g === 'male' || g === 'm') {
    return Math.round((56.2 + 1.41 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  if (g === '女' || g === 'female' || g === 'f') {
    return Math.round((53.1 + 1.36 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  return NaN;
}

export function idealWeightHamwi(gender: string, heightCm: number): number {
  const heightIn = heightCm / 2.54;
  const g = gender.toLowerCase();
  if (g === '男' || g === 'male' || g === 'm') {
    return Math.round((48 + 2.7 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  if (g === '女' || g === 'female' || g === 'f') {
    return Math.round((45.5 + 2.2 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  return NaN;
}

export function idealWeightDevine(gender: string, heightCm: number): number {
  const heightIn = heightCm / 2.54;
  const g = gender.toLowerCase();
  if (g === '男' || g === 'male' || g === 'm') {
    return Math.round((50 + 2.3 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  if (g === '女' || g === 'female' || g === 'f') {
    return Math.round((45.5 + 2.3 * Math.max(0, heightIn - 60)) * 10) / 10;
  }
  return NaN;
}

export function idealWeightRange(gender: string, heightCm: number): {
  min: number;
  max: number;
  mid: number;
  formulas: Record<string, number>;
} {
  const robinson = idealWeightRobinson(gender, heightCm);
  const miller = idealWeightMiller(gender, heightCm);
  const hamwi = idealWeightHamwi(gender, heightCm);
  const devine = idealWeightDevine(gender, heightCm);

  const weights = [robinson, miller, hamwi, devine].filter(w => !isNaN(w));
  if (weights.length === 0) {
    return { min: NaN, max: NaN, mid: NaN, formulas: {} };
  }

  return {
    min: Math.round(Math.min(...weights) * 10) / 10,
    max: Math.round(Math.max(...weights) * 10) / 10,
    mid: Math.round((isNaN(robinson) ? weights.reduce((a, b) => a + b, 0) / weights.length : robinson) * 10) / 10,
    formulas: { Robinson: robinson, Miller: miller, Hamwi: hamwi, Devine: devine },
  };
}

/** BMR (基础代谢率) — Mifflin-St Jeor 公式 */

export function bmr(gender: string, weightKg: number, heightCm: number, ageYears: number): number {
  if (weightKg <= 0 || heightCm <= 0 || ageYears <= 0) return NaN;

  const g = gender.toLowerCase();
  if (g === '男' || g === 'male' || g === 'm') {
    return 10 * weightKg + 6.25 * heightCm - 5 * ageYears + 5;
  }
  if (g === '女' || g === 'female' || g === 'f') {
    return 10 * weightKg + 6.25 * heightCm - 5 * ageYears - 161;
  }
  return NaN;
}

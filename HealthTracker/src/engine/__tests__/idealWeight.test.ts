import { describe, it, expect } from 'vitest';
import { idealWeightRobinson, idealWeightRange } from '../idealWeight';

describe('Ideal Weight', () => {
  it('Robinson male 180cm', () => {
    expect(idealWeightRobinson('男', 180)).toBeCloseTo(72.7, -0.5);
  });

  it('Robinson female 165cm', () => {
    expect(idealWeightRobinson('女', 165)).toBeCloseTo(57.4, -0.5);
  });

  it('short male stays at 52kg', () => {
    expect(idealWeightRobinson('男', 150)).toBe(52);
  });

  it('short female stays at 49kg', () => {
    expect(idealWeightRobinson('女', 140)).toBe(49);
  });

  it('range has min/max/mid/formulas', () => {
    const r = idealWeightRange('男', 180);
    expect(r.min).toBeGreaterThan(0);
    expect(r.max).toBeGreaterThanOrEqual(r.min);
    expect(r.mid).toBeGreaterThanOrEqual(r.min);
    expect(r.formulas).toHaveProperty('Robinson');
    expect(r.formulas).toHaveProperty('Miller');
    expect(r.formulas).toHaveProperty('Hamwi');
    expect(r.formulas).toHaveProperty('Devine');
  });

  it('taller > shorter', () => {
    expect(idealWeightRobinson('男', 190)).toBeGreaterThan(idealWeightRobinson('男', 160));
  });

  it('male > female same height', () => {
    expect(idealWeightRobinson('男', 170)).toBeGreaterThan(idealWeightRobinson('女', 170));
  });

  it('invalid gender => NaN', () => {
    expect(idealWeightRobinson('未知', 180)).toBeNaN();
  });
});

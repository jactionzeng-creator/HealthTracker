import { describe, it, expect } from 'vitest';
import { bmr } from '../bmr';

describe('BMR', () => {
  it('male typical: 80kg,180cm,30yo => 1780', () => {
    expect(bmr('男', 80, 180, 30)).toBe(1780);
  });

  it('female typical: 60kg,165cm,25yo => 1345.25', () => {
    expect(bmr('女', 60, 165, 25)).toBeCloseTo(1345.25, 1);
  });

  it('accepts English male', () => expect(bmr('male', 80, 180, 30)).toBe(1780));
  it('accepts English female', () => expect(bmr('female', 60, 165, 25)).toBeCloseTo(1345.25, 1));
  it('accepts "m"', () => expect(bmr('m', 80, 180, 30)).toBe(1780));
  it('accepts "f"', () => expect(bmr('f', 60, 165, 25)).toBeCloseTo(1345.25, 1));

  it('heavy > light', () => {
    expect(bmr('男', 120, 175, 30)).toBeGreaterThan(bmr('男', 50, 175, 30));
  });

  it('young > old', () => {
    expect(bmr('男', 80, 180, 20)).toBeGreaterThan(bmr('男', 80, 180, 60));
  });

  it('male > female same stats', () => {
    expect(bmr('男', 70, 170, 30)).toBeGreaterThan(bmr('女', 70, 170, 30));
  });

  it('zero weight => NaN', () => expect(bmr('男', 0, 180, 30)).toBeNaN());
  it('negative height => NaN', () => expect(bmr('男', 80, -180, 30)).toBeNaN());
  it('zero age => NaN', () => expect(bmr('男', 80, 180, 0)).toBeNaN());
  it('invalid gender => NaN', () => expect(bmr('未知', 80, 180, 30)).toBeNaN());
});

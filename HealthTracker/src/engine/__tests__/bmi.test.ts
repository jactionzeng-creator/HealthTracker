import { describe, it, expect } from 'vitest';
import { bmi, bmiCategory } from '../bmi';

describe('BMI', () => {
  it('normal', () => expect(bmi(70, 175)).toBeCloseTo(22.86, 1));
  it('underweight', () => expect(bmi(50, 175)).toBeCloseTo(16.33, 1));
  it('overweight', () => expect(bmi(75, 175)).toBeCloseTo(24.49, 1));
  it('obese', () => expect(bmi(100, 175)).toBeCloseTo(32.65, 1));
  it('zero height returns NaN', () => expect(bmi(70, 0)).toBeNaN());
  it('negative weight returns NaN', () => expect(bmi(-70, 175)).toBeNaN());
  it('edge: 150cm', () => expect(bmi(45, 150)).toBe(20));
  it('edge: 210cm', () => expect(bmi(90, 210)).toBeCloseTo(20.41, 1));

  // Asian categories
  it('underweight Asian', () => expect(bmiCategory(17, true).label).toBe('偏瘦'));
  it('normal Asian', () => expect(bmiCategory(20, true).label).toBe('正常'));
  it('overweight Asian at 23.0', () => expect(bmiCategory(23.0, true).label).toBe('超重'));
  it('normal Asian at 22.9', () => expect(bmiCategory(22.9, true).label).toBe('正常'));
  it('obese I Asian at 25.0', () => expect(bmiCategory(25.0, true).label).toBe('肥胖I级'));
  it('obese II Asian at 30.0', () => expect(bmiCategory(30.0, true).label).toBe('肥胖II级'));

  // WHO categories
  it('normal WHO at 24', () => expect(bmiCategory(24, false).label).toBe('正常'));
  it('overweight WHO at 25', () => expect(bmiCategory(25, false).label).toBe('超重'));
  it('obese III WHO at 40', () => expect(bmiCategory(40, false).label).toBe('肥胖III级'));

  it('returns color', () => {
    const cat = bmiCategory(22, true);
    expect(cat.color).toMatch(/^#/);
  });
});

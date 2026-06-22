import { describe, it, expect } from 'vitest';
import { cmToInches, inchesToCm, kgToLbs, lbsToKg, safeLog10 } from '../units';

describe('Units', () => {
  it('cmToInches', () => {
    expect(cmToInches(2.54)).toBeCloseTo(1.0);
    expect(cmToInches(100)).toBeCloseTo(39.37, 1);
    expect(cmToInches(0)).toBe(0);
  });

  it('inchesToCm', () => {
    expect(inchesToCm(1.0)).toBeCloseTo(2.54);
    expect(inchesToCm(0)).toBe(0);
  });

  it('round trip cm/inches', () => {
    expect(inchesToCm(cmToInches(180))).toBeCloseTo(180, 4);
  });

  it('kgToLbs', () => {
    expect(kgToLbs(70)).toBeCloseTo(154.32, 1);
    expect(kgToLbs(0)).toBe(0);
  });

  it('lbsToKg', () => {
    expect(lbsToKg(154.32)).toBeCloseTo(70, 0);
  });

  it('round trip kg/lbs', () => {
    expect(lbsToKg(kgToLbs(80))).toBeCloseTo(80, 2);
  });

  it('safeLog10', () => {
    expect(safeLog10(100)).toBeCloseTo(2);
    expect(safeLog10(1)).toBe(0);
    expect(safeLog10(0)).toBeNaN();
    expect(safeLog10(-10)).toBeNaN();
  });
});

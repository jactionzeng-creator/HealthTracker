import { describe, it, expect } from 'vitest';
import { bodyFatNavy, fatMass, leanBodyMass } from '../bodyFat';

describe('BodyFat Navy', () => {
  it('male typical: 180cm, 90cm waist, 38cm neck => ~26.4%', () => {
    const r = bodyFatNavy('男', 180, 90, 38);
    expect(r).not.toBeNull();
    expect(r!).toBeCloseTo(26.44, 0);
  });

  it('male lean: lower bf', () => {
    const r = bodyFatNavy('男', 175, 78, 40);
    expect(r).not.toBeNull();
    expect(r!).toBeLessThan(20);
  });

  it('male high bf', () => {
    const r = bodyFatNavy('男', 170, 110, 35);
    expect(r).not.toBeNull();
    expect(r!).toBeGreaterThan(25);
  });

  it('male missing neck => null', () => {
    expect(bodyFatNavy('男', 180, 90)).toBeNull();
  });

  it('male zero neck => null', () => {
    expect(bodyFatNavy('男', 180, 90, 0)).toBeNull();
  });

  it('male waist < neck => null', () => {
    expect(bodyFatNavy('男', 180, 35, 40)).toBeNull();
  });

  it('female typical', () => {
    const r = bodyFatNavy('女', 165, 75, 34, 100, 25);
    expect(r).not.toBeNull();
    expect(r!).toBeCloseTo(44.15, -0.5);
  });

  it('female missing neck => null', () => {
    expect(bodyFatNavy('女', 165, 75, undefined, 100, 25)).toBeNull();
  });

  it('female missing hip => null', () => {
    expect(bodyFatNavy('女', 165, 75, 34, undefined, 25)).toBeNull();
  });

  it('female missing age => null', () => {
    expect(bodyFatNavy('女', 165, 75, 34, 100)).toBeNull();
  });

  it('accepts English male', () => {
    const r = bodyFatNavy('male', 180, 90, 38);
    expect(r).not.toBeNull();
  });

  it('invalid gender => null', () => {
    expect(bodyFatNavy('未知', 180, 90, 38)).toBeNull();
  });

  it('zero height => null', () => {
    expect(bodyFatNavy('男', 0, 90, 38)).toBeNull();
  });
});

describe('FatMass & LeanMass', () => {
  it('fat mass: 70kg, 20% => 14kg', () => {
    expect(fatMass(70, 20)).toBe(14);
  });

  it('lean mass: 70kg, 20% => 56kg', () => {
    expect(leanBodyMass(70, 20)).toBe(56);
  });

  it('null body fat => null', () => {
    expect(fatMass(70, null)).toBeNull();
    expect(leanBodyMass(70, null)).toBeNull();
  });

  it('zero weight => null', () => {
    expect(fatMass(0, 20)).toBeNull();
  });
});

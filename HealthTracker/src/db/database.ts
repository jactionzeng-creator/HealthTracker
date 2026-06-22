/** 数据库层 — expo-sqlite SDK 54 */

import * as SQLite from 'expo-sqlite';
import type { UserProfile, MeasurementRecord } from '../types';

let _db: SQLite.SQLiteDatabase | null = null;

export async function getDb(): Promise<SQLite.SQLiteDatabase> {
  if (!_db) {
    _db = await SQLite.openDatabaseAsync('health.db');
    await _db.execAsync('PRAGMA foreign_keys = ON');
  }
  return _db;
}

export async function initDatabase(): Promise<void> {
  try {
    const db = await getDb();
    await db.execAsync(`
      CREATE TABLE IF NOT EXISTS user_profile (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        gender        TEXT NOT NULL,
        date_of_birth TEXT NOT NULL,
        height_cm     REAL NOT NULL,
        unit_pref     TEXT NOT NULL DEFAULT 'metric',
        created_at    TEXT NOT NULL DEFAULT (datetime('now','localtime')),
        updated_at    TEXT NOT NULL DEFAULT (datetime('now','localtime'))
      );
      CREATE TABLE IF NOT EXISTS measurements (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        measured_at   TEXT NOT NULL,
        weight_kg     REAL NOT NULL,
        waist_cm      REAL NOT NULL,
        neck_cm       REAL,
        hip_cm        REAL,
        bmi           REAL NOT NULL,
        bmr           REAL NOT NULL,
        body_fat_pct  REAL,
        phase         INTEGER NOT NULL DEFAULT 1,
        notes         TEXT,
        created_at    TEXT NOT NULL DEFAULT (datetime('now','localtime'))
      );
      CREATE INDEX IF NOT EXISTS idx_measured_at ON measurements(measured_at DESC);
    `);
    // migration
    try { await db.execAsync("ALTER TABLE user_profile ADD COLUMN unit_pref TEXT NOT NULL DEFAULT 'metric'"); } catch {}
  } catch (e) {
    console.error('initDatabase error:', e);
  }
}

// ─── Profile ───

export async function getProfile(): Promise<UserProfile | null> {
  try {
    const db = await getDb();
    const row: any = await db.getFirstAsync('SELECT * FROM user_profile ORDER BY id DESC LIMIT 1');
    return row || null;
  } catch (e) {
    console.error('getProfile error:', e);
    return null;
  }
}

export async function saveProfile(
  gender: string, dateOfBirth: string, heightCm: number, unitPref = 'metric'
): Promise<number> {
  const db = await getDb();
  const existing: any = await db.getFirstAsync('SELECT id FROM user_profile ORDER BY id DESC LIMIT 1');
  const now = new Date().toISOString().replace('T', ' ').slice(0, 19);

  if (existing?.id) {
    await db.runAsync(
      'UPDATE user_profile SET gender=?, date_of_birth=?, height_cm=?, unit_pref=?, updated_at=? WHERE id=?',
      [gender, dateOfBirth, heightCm, unitPref, now, existing.id]
    );
    return existing.id;
  }
  const result = await db.runAsync(
    'INSERT INTO user_profile (gender,date_of_birth,height_cm,unit_pref,created_at,updated_at) VALUES (?,?,?,?,?,?)',
    [gender, dateOfBirth, heightCm, unitPref, now, now]
  );
  return result.lastInsertRowId;
}

// ─── Measurements ───

export async function insertMeasurement(p: {
  measuredAt: string; weightKg: number; waistCm: number;
  bmi: number; bmr: number; phase?: number;
  neckCm?: number | null; hipCm?: number | null;
  bodyFatPct?: number | null; notes?: string | null;
}): Promise<number> {
  const db = await getDb();
  const now = new Date().toISOString().replace('T', ' ').slice(0, 19);
  const result = await db.runAsync(
    `INSERT INTO measurements (measured_at,weight_kg,waist_cm,neck_cm,hip_cm,bmi,bmr,body_fat_pct,phase,notes,created_at)
     VALUES (?,?,?,?,?,?,?,?,?,?,?)`,
    [p.measuredAt, p.weightKg, p.waistCm, p.neckCm ?? null, p.hipCm ?? null,
     p.bmi, p.bmr, p.bodyFatPct ?? null, p.phase ?? 1, p.notes ?? null, now]
  );
  return result.lastInsertRowId;
}

export async function getAllMeasurements(limit = 200, offset = 0): Promise<MeasurementRecord[]> {
  try {
    const db = await getDb();
    const rows: any[] = await db.getAllAsync(
      'SELECT * FROM measurements ORDER BY measured_at DESC LIMIT ? OFFSET ?',
      [limit, offset]
    );
    return rows.map((r: any) => ({ ...r }));
  } catch (e) {
    console.error('getAllMeasurements error:', e);
    return [];
  }
}

export async function getLatestMeasurement(): Promise<MeasurementRecord | null> {
  try {
    const db = await getDb();
    const row: any = await db.getFirstAsync('SELECT * FROM measurements ORDER BY measured_at DESC LIMIT 1');
    return row || null;
  } catch { return null; }
}

export async function getMeasurementById(id: number): Promise<MeasurementRecord | null> {
  try {
    const db = await getDb();
    const row: any = await db.getFirstAsync('SELECT * FROM measurements WHERE id=?', [id]);
    return row || null;
  } catch { return null; }
}

export async function deleteMeasurement(id: number): Promise<boolean> {
  try {
    const db = await getDb();
    const result = await db.runAsync('DELETE FROM measurements WHERE id=?', [id]);
    return result.changes > 0;
  } catch { return false; }
}

export async function getMeasurementCount(): Promise<number> {
  try {
    const db = await getDb();
    const row: any = await db.getFirstAsync('SELECT COUNT(*) as cnt FROM measurements');
    return row?.cnt ?? 0;
  } catch { return 0; }
}

export async function getTrendData(metric: string, limit = 50): Promise<{ date: string; value: number }[]> {
  const valid = ['weight_kg', 'bmi', 'bmr', 'body_fat_pct', 'waist_cm'];
  if (!valid.includes(metric)) return [];
  try {
    const db = await getDb();
    const rows: any[] = await db.getAllAsync(
      `SELECT measured_at, ${metric} as value FROM measurements ORDER BY measured_at ASC LIMIT ?`,
      [limit]
    );
    return rows.filter((r: any) => r.value != null).map((r: any) => ({ date: r.measured_at, value: r.value }));
  } catch { return []; }
}

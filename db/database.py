"""数据库层 - SQLite 数据库初始化与连接管理（优化版）"""

import sqlite3
import os
from datetime import datetime

# 复用引擎层的性别标准化（单一起源）
from engine.gender import normalize_gender


# 数据库文件路径
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
DB_PATH = os.path.join(DB_DIR, 'health.db')

# 模块级连接缓存（桌面应用单用户，安全复用）
_conn: sqlite3.Connection | None = None


def get_connection() -> sqlite3.Connection:
    """获取缓存的数据库连接（首次调用时创建）"""
    global _conn
    if _conn is None:
        os.makedirs(DB_DIR, exist_ok=True)
        _conn = sqlite3.connect(DB_PATH)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA foreign_keys = ON")
    return _conn


def close_connection():
    """关闭数据库连接（应用退出时调用）"""
    global _conn
    if _conn is not None:
        _conn.close()
        _conn = None


def _column_exists(table: str, column: str) -> bool:
    """检查表中是否存在指定列"""
    rows = get_connection().execute(
        f"PRAGMA table_info({table})"
    ).fetchall()
    return any(row['name'] == column for row in rows)


def init_database():
    """初始化数据库：创建表结构（如果不存在）"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS user_profile (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            gender          TEXT    NOT NULL,
            date_of_birth   TEXT    NOT NULL,
            height_cm       REAL    NOT NULL CHECK(height_cm > 0),
            unit_pref       TEXT    NOT NULL DEFAULT 'metric',
            created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
            updated_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS measurements (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            measured_at     TEXT    NOT NULL,
            weight_kg       REAL    NOT NULL CHECK(weight_kg > 0),
            waist_cm        REAL    NOT NULL CHECK(waist_cm > 0),
            neck_cm         REAL,
            hip_cm          REAL,
            bmi             REAL    NOT NULL,
            bmr             REAL    NOT NULL,
            body_fat_pct    REAL,
            phase           INTEGER NOT NULL DEFAULT 1 CHECK(phase IN (1, 2)),
            notes           TEXT,
            created_at      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        );

        CREATE INDEX IF NOT EXISTS idx_measurements_date
            ON measurements(measured_at DESC);
    ''')

    # 迁移：仅在列不存在时添加（避免每次启动抛异常）
    if not _column_exists('user_profile', 'unit_pref'):
        cursor.execute(
            "ALTER TABLE user_profile ADD COLUMN unit_pref TEXT NOT NULL DEFAULT 'metric'"
        )

    conn.commit()


def get_profile() -> dict | None:
    """获取用户档案（单例），返回 dict 或 None"""
    row = get_connection().execute(
        "SELECT * FROM user_profile ORDER BY id DESC LIMIT 1"
    ).fetchone()
    return dict(row) if row else None


def save_profile(gender: str, date_of_birth: str, height_cm: float, unit_pref: str = 'metric') -> int:
    """
    保存或更新用户档案（UPSERT — 单条 SQL）。
    如果已有档案则更新，否则创建新档案。
    返回档案 id。
    """
    gender = normalize_gender(gender)
    conn = get_connection()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    existing = conn.execute(
        "SELECT id FROM user_profile ORDER BY id DESC LIMIT 1"
    ).fetchone()

    if existing:
        conn.execute(
            """UPDATE user_profile
               SET gender = ?, date_of_birth = ?, height_cm = ?, unit_pref = ?, updated_at = ?
               WHERE id = ?""",
            (gender, date_of_birth, height_cm, unit_pref, now, existing['id'])
        )
        profile_id = existing['id']
    else:
        cursor = conn.execute(
            """INSERT INTO user_profile (gender, date_of_birth, height_cm, unit_pref, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (gender, date_of_birth, height_cm, unit_pref, now, now)
        )
        profile_id = cursor.lastrowid

    conn.commit()
    return profile_id


def insert_measurement(
    measured_at: str,
    weight_kg: float,
    waist_cm: float,
    bmi: float,
    bmr: float,
    phase: int = 1,
    neck_cm: float | None = None,
    hip_cm: float | None = None,
    body_fat_pct: float | None = None,
    notes: str | None = None,
) -> int:
    """插入一条测量记录，返回记录 id"""
    conn = get_connection()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor = conn.execute(
        """INSERT INTO measurements
           (measured_at, weight_kg, waist_cm, neck_cm, hip_cm,
            bmi, bmr, body_fat_pct, phase, notes, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (measured_at, weight_kg, waist_cm, neck_cm, hip_cm,
         bmi, bmr, body_fat_pct, phase, notes, now)
    )
    conn.commit()
    return cursor.lastrowid


def get_all_measurements(limit: int = 100, offset: int = 0) -> list[dict]:
    """获取所有测量记录（按日期倒序）"""
    rows = get_connection().execute(
        "SELECT * FROM measurements ORDER BY measured_at DESC LIMIT ? OFFSET ?",
        (limit, offset)
    ).fetchall()
    return [dict(row) for row in rows]


def get_measurements_in_range(start_date: str, end_date: str) -> list[dict]:
    """获取指定日期范围内的测量记录"""
    rows = get_connection().execute(
        "SELECT * FROM measurements WHERE measured_at BETWEEN ? AND ? ORDER BY measured_at ASC",
        (start_date, end_date)
    ).fetchall()
    return [dict(row) for row in rows]


def get_latest_measurement() -> dict | None:
    """获取最近一条测量记录"""
    row = get_connection().execute(
        "SELECT * FROM measurements ORDER BY measured_at DESC LIMIT 1"
    ).fetchone()
    return dict(row) if row else None


def get_measurement_by_id(record_id: int) -> dict | None:
    """根据 ID 获取单条测量记录"""
    row = get_connection().execute(
        "SELECT * FROM measurements WHERE id = ?", (record_id,)
    ).fetchone()
    return dict(row) if row else None


def delete_measurement(record_id: int) -> bool:
    """删除一条测量记录，返回是否成功"""
    conn = get_connection()
    cursor = conn.execute("DELETE FROM measurements WHERE id = ?", (record_id,))
    conn.commit()
    return cursor.rowcount > 0


def get_measurement_count() -> int:
    """获取测量记录总数"""
    row = get_connection().execute(
        "SELECT COUNT(*) as cnt FROM measurements"
    ).fetchone()
    return row['cnt']


# 趋势数据允许的指标 → 列名映射（避免 f-string 插值）
_TREND_COLUMNS = {
    'weight_kg': 'weight_kg',
    'bmi': 'bmi',
    'bmr': 'bmr',
    'body_fat_pct': 'body_fat_pct',
    'waist_cm': 'waist_cm',
}


def get_trend_data(metric: str, limit: int = 50) -> list[dict]:
    """
    获取趋势数据（用于图表）

    Args:
        metric: 指标名称 - 'weight_kg', 'bmi', 'bmr', 'body_fat_pct', 'waist_cm'
        limit: 最大记录数

    Returns:
        [{'date': '2024-01-15', 'value': 70.5}, ...]
    """
    col = _TREND_COLUMNS.get(metric)
    if col is None:
        raise ValueError(f"无效指标: {metric}，有效值: {set(_TREND_COLUMNS.keys())}")

    conn = get_connection()
    rows = conn.execute(
        f"SELECT measured_at, {col} FROM measurements ORDER BY measured_at ASC LIMIT ?",
        (limit,)
    ).fetchall()
    return [{'date': row['measured_at'], 'value': row[col]} for row in rows if row[col] is not None]

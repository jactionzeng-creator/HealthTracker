"""数据库查询辅助函数"""

from db.database import (
    get_connection,
    init_database,
    get_profile,
    save_profile,
    insert_measurement,
    get_all_measurements,
    get_measurements_in_range,
    get_latest_measurement,
    get_measurement_by_id,
    delete_measurement,
    get_measurement_count,
    get_trend_data,
)

__all__ = [
    'get_connection',
    'init_database',
    'get_profile',
    'save_profile',
    'insert_measurement',
    'get_all_measurements',
    'get_measurements_in_range',
    'get_latest_measurement',
    'get_measurement_by_id',
    'delete_measurement',
    'get_measurement_count',
    'get_trend_data',
]

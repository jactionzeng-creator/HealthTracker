"""Smoke test: verify imports, calculations, and database operations."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import bmi, bmr, body_fat_navy, ideal_weight_range, body_fat_category
from db.database import (
    init_database,
    save_profile,
    insert_measurement,
    get_all_measurements,
    get_latest_measurement,
    get_trend_data,
)
from services.calculation import calculate_all, format_results
from services.export import export_to_csv


def main() -> None:
    init_database()
    save_profile("male", "1995-06-15", 175.0)

    results = calculate_all("male", 175.0, 70.0, 80.0, "1995-06-15")
    print(
        f"Phase 1 results: BMI={results['bmi']}, "
        f"BMR={results['bmr']}, BF={results['body_fat_pct']}"
    )

    results2 = calculate_all(
        "male", 175.0, 70.0, 80.0, "1995-06-15", neck_cm=38.0
    )
    print(
        f"Phase 2 results: BMI={results2['bmi']}, "
        f"BMR={results2['bmr']}, BF={results2['body_fat_pct']}"
    )

    print(format_results(results2))

    insert_measurement("2024-06-15", 70.0, 80.0, 22.86, 1700.0, phase=1)
    print(f"Measurements: {len(get_all_measurements())}")
    print(f"Latest measurement: {get_latest_measurement() is not None}")
    print(f"Trend data: {len(get_trend_data('weight_kg'))} points")

    print()
    print("All imports and basic operations: OK")


if __name__ == "__main__":
    main()

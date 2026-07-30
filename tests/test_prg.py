# -*- coding: utf-8 -*-
"""Manual read-only database connection smoke test."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from common.config.settings import load_database_settings
from common.database.connection import get_database_health


def normalize_identifier(value: str) -> str:
    """Normalize a SQL identifier for a case-insensitive comparison."""

    return value.strip().casefold()


def check_database_connection() -> bool:
    """Connect to SQL Server and validate the expected target."""

    try:
        print("در حال بررسی اتصال به دیتابیس...")

        settings = load_database_settings()
        health = get_database_health(settings)

        expected_server = normalize_identifier(settings.server)
        actual_server = normalize_identifier(health.server_name)
        expected_database = normalize_identifier(settings.database)
        actual_database = normalize_identifier(health.database_name)

        if expected_server != actual_server:
            raise RuntimeError(
                "سرور متصل‌شده با DB_SERVER یکسان نیست. "
                f"Expected: {settings.server}, "
                f"Actual: {health.server_name}"
            )

        if expected_database != actual_database:
            raise RuntimeError(
                "دیتابیس متصل‌شده با DB_NAME یکسان نیست. "
                f"Expected: {settings.database}, "
                f"Actual: {health.database_name}"
            )

        if health.database_state != "ONLINE":
            raise RuntimeError(
                "وضعیت دیتابیس ONLINE نیست. "
                f"State: {health.database_state}"
            )

        if health.visible_table_count <= 0:
            raise RuntimeError(
                "هیچ جدول قابل مشاهده‌ای در دیتابیس پیدا نشد."
            )

        print("")
        print("اتصال با موفقیت انجام شد.")
        print("-" * 55)
        print(f"Server:          {health.server_name}")
        print(f"Database:        {health.database_name}")
        print(f"Login:           {health.login_name}")
        print(f"SQL Version:     {health.sql_version}")
        print(f"Database State:  {health.database_state}")
        print(f"Recovery Model:  {health.recovery_model}")
        print(f"Visible Tables:  {health.visible_table_count}")
        print("-" * 55)

        return True

    except Exception as error:
        print("")
        print("ارتباط با مشکل مواجه شد.")
        print("-" * 55)
        print(f"Error Type: {type(error).__name__}")
        print(f"Error:      {error}")
        print("-" * 55)

        return False


def main() -> int:
    """Return a process exit code suitable for automation."""

    return 0 if check_database_connection() else 1


if __name__ == "__main__":
    sys.exit(main())

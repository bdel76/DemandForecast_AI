# -*- coding: utf-8 -*-
"""Create SQL Server connections and run a read-only health check."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator

import pyodbc

from common.config.settings import (
    DatabaseSettings,
    load_database_settings,
)


@dataclass(frozen=True, slots=True)
class DatabaseHealth:
    """Read-only SQL Server health information."""

    server_name: str
    database_name: str
    login_name: str
    sql_version: str
    database_state: str
    recovery_model: str
    visible_table_count: int


def escape_odbc_value(value: str) -> str:
    """Escape a value embedded in an ODBC connection string."""

    return "{" + value.replace("}", "}}") + "}"


def validate_odbc_driver(driver: str) -> None:
    """Raise a clear error when the configured driver is unavailable."""

    installed_drivers = pyodbc.drivers()

    if driver in installed_drivers:
        return

    driver_list = "\n".join(
        f"  - {installed_driver}"
        for installed_driver in installed_drivers
    )

    raise RuntimeError(
        f"ODBC driver was not found: {driver}\n"
        f"Installed drivers:\n{driver_list}"
    )


def build_connection_string(settings: DatabaseSettings) -> str:
    """Build a safe SQL authentication connection string."""

    validate_odbc_driver(settings.driver)

    return ";".join(
        [
            f"DRIVER={escape_odbc_value(settings.driver)}",
            f"SERVER={escape_odbc_value(settings.server)}",
            f"DATABASE={escape_odbc_value(settings.database)}",
            f"UID={escape_odbc_value(settings.username)}",
            f"PWD={escape_odbc_value(settings.password)}",
            f"Encrypt={settings.encrypt}",
            (
                "TrustServerCertificate="
                f"{settings.trust_server_certificate}"
            ),
            "APP=DemandForecast_AI",
        ]
    )


@contextmanager
def open_database_connection(
    settings: DatabaseSettings | None = None,
) -> Iterator[pyodbc.Connection]:
    """Open and always close a SQL Server connection."""

    active_settings = settings or load_database_settings()
    connection = pyodbc.connect(
        build_connection_string(active_settings),
        timeout=active_settings.connection_timeout,
        autocommit=True,
    )

    try:
        yield connection
    finally:
        connection.close()


def get_database_health(
    settings: DatabaseSettings | None = None,
) -> DatabaseHealth:
    """Return read-only health information for the active database."""

    active_settings = settings or load_database_settings()

    with open_database_connection(active_settings) as connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    CAST(
                        SERVERPROPERTY('ServerName')
                        AS NVARCHAR(128)
                    ) AS ServerName,
                    DB_NAME() AS DatabaseName,
                    SUSER_SNAME() AS LoginName,
                    CAST(
                        SERVERPROPERTY('ProductVersion')
                        AS NVARCHAR(128)
                    ) AS SQLVersion,
                    d.state_desc AS DatabaseState,
                    d.recovery_model_desc AS RecoveryModel,
                    (
                        SELECT COUNT(*)
                        FROM sys.tables
                    ) AS VisibleTableCount
                FROM sys.databases AS d
                WHERE d.name = DB_NAME();
                """
            )

            row = cursor.fetchone()
        finally:
            cursor.close()

    if row is None:
        raise RuntimeError(
            "اطلاعات سلامت دیتابیس دریافت نشد."
        )

    return DatabaseHealth(
        server_name=str(row.ServerName),
        database_name=str(row.DatabaseName),
        login_name=str(row.LoginName),
        sql_version=str(row.SQLVersion),
        database_state=str(row.DatabaseState),
        recovery_model=str(row.RecoveryModel),
        visible_table_count=int(row.VisibleTableCount),
    )

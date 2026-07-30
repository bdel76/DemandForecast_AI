# -*- coding: utf-8 -*-
"""Application service for read-only system health checks."""

from __future__ import annotations

from dataclasses import dataclass

from common.config.settings import load_database_settings
from common.database.connection import get_database_health


@dataclass(frozen=True, slots=True)
class HealthDetail:
    """One display-safe system-health item."""

    label: str
    value: str


@dataclass(frozen=True, slots=True)
class SystemHealthResult:
    """Display-safe result returned to the UI layer."""

    is_healthy: bool
    title: str
    message: str
    details: tuple[HealthDetail, ...] = ()


def normalize_identifier(value: str) -> str:
    """Normalize SQL identifiers for a case-insensitive comparison."""

    return value.strip().casefold()


def check_system_health() -> SystemHealthResult:
    """Check the configured database without exposing credentials."""

    try:
        settings = load_database_settings()
        health = get_database_health(settings)

        server_matches = (
            normalize_identifier(settings.server)
            == normalize_identifier(health.server_name)
        )
        database_matches = (
            normalize_identifier(settings.database)
            == normalize_identifier(health.database_name)
        )
        database_is_online = health.database_state == "ONLINE"
        tables_are_visible = health.visible_table_count > 0

        is_healthy = all(
            (
                server_matches,
                database_matches,
                database_is_online,
                tables_are_visible,
            )
        )

        details = (
            HealthDetail("سرور", health.server_name),
            HealthDetail("دیتابیس", health.database_name),
            HealthDetail("وضعیت", health.database_state),
            HealthDetail(
                "Recovery Model",
                health.recovery_model,
            ),
            HealthDetail(
                "تعداد جداول قابل مشاهده",
                str(health.visible_table_count),
            ),
        )

        if is_healthy:
            return SystemHealthResult(
                is_healthy=True,
                title="اتصال دیتابیس سالم است",
                message=(
                    "برنامه به سرور و دیتابیس مورد انتظار "
                    "متصل شده است."
                ),
                details=details,
            )

        failed_checks: list[str] = []

        if not server_matches:
            failed_checks.append("نام سرور")

        if not database_matches:
            failed_checks.append("نام دیتابیس")

        if not database_is_online:
            failed_checks.append("وضعیت دیتابیس")

        if not tables_are_visible:
            failed_checks.append("دسترسی به جداول")

        return SystemHealthResult(
            is_healthy=False,
            title="بررسی اتصال کامل نشد",
            message=(
                "کنترل‌های ناموفق: "
                + "، ".join(failed_checks)
            ),
            details=details,
        )

    except Exception as error:
        return SystemHealthResult(
            is_healthy=False,
            title="ارتباط با دیتابیس برقرار نشد",
            message=(
                f"{type(error).__name__}: {error}"
            ),
        )

# -*- coding: utf-8 -*-
"""Load and validate local application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    """Validated SQL Server connection settings."""

    server: str
    database: str
    username: str
    password: str
    driver: str
    encrypt: str
    trust_server_certificate: str
    connection_timeout: int
    env_file: Path


def find_env_file() -> Path:
    """Return the project-level .env file."""

    if DEFAULT_ENV_FILE.is_file():
        return DEFAULT_ENV_FILE

    raise FileNotFoundError(
        f"فایل .env در ریشه پروژه پیدا نشد: {DEFAULT_ENV_FILE}"
    )


def get_required_setting(name: str) -> str:
    """Read a required non-empty setting."""

    value = os.getenv(name)

    if value is None or not value.strip():
        raise ValueError(
            f"متغیر {name} در فایل .env تعریف نشده یا خالی است."
        )

    return value.strip()


def get_required_password() -> str:
    """Read the password without stripping valid whitespace."""

    password = os.getenv("DB_PASSWORD")

    if password is None or password == "":
        raise ValueError(
            "متغیر DB_PASSWORD در فایل .env تعریف نشده یا خالی است."
        )

    return password


def normalize_yes_no(name: str, default: str) -> str:
    """Normalize a boolean-like setting to ODBC yes/no."""

    value = os.getenv(name, default).strip().casefold()
    true_values = {"yes", "true", "1", "on"}
    false_values = {"no", "false", "0", "off"}

    if value in true_values:
        return "yes"

    if value in false_values:
        return "no"

    raise ValueError(
        f"مقدار {name} باید یکی از مقادیر yes/no باشد."
    )


def get_connection_timeout() -> int:
    """Read and validate the connection timeout."""

    timeout_text = os.getenv(
        "DB_CONNECTION_TIMEOUT",
        "30",
    ).strip()

    try:
        timeout = int(timeout_text)
    except ValueError as error:
        raise ValueError(
            "DB_CONNECTION_TIMEOUT باید عدد صحیح باشد."
        ) from error

    if timeout <= 0:
        raise ValueError(
            "DB_CONNECTION_TIMEOUT باید بزرگ‌تر از صفر باشد."
        )

    return timeout


def load_database_settings() -> DatabaseSettings:
    """Load the .env file and return validated database settings."""

    env_file = find_env_file()

    # Real environment variables take precedence over values in .env.
    load_dotenv(env_file, override=False)

    return DatabaseSettings(
        server=get_required_setting("DB_SERVER"),
        database=get_required_setting("DB_NAME"),
        username=get_required_setting("DB_USERNAME"),
        password=get_required_password(),
        driver=get_required_setting("DB_DRIVER"),
        encrypt=normalize_yes_no("DB_ENCRYPT", "no"),
        trust_server_certificate=normalize_yes_no(
            "DB_TRUST_SERVER_CERTIFICATE",
            "yes",
        ),
        connection_timeout=get_connection_timeout(),
        env_file=env_file,
    )

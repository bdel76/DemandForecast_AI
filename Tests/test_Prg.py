import os
import sys
from pathlib import Path

import pyodbc
from dotenv import load_dotenv


def find_env_file() -> Path:
    """Find the .env file by searching the current file's parent folders."""
    current_file = Path(__file__).resolve()

    for directory in [current_file.parent, *current_file.parents]:
        env_file = directory / ".env"

        if env_file.is_file():
            return env_file

    raise FileNotFoundError(
        "فایل .env در پوشه پروژه یا پوشه‌های بالاتر پیدا نشد."
    )


def get_required_env(name: str) -> str:
    """Read and validate a required environment variable."""
    value = os.getenv(name)

    if value is None or not value.strip():
        raise ValueError(
            f"متغیر {name} در فایل .env تعریف نشده یا خالی است."
        )

    return value.strip()


def escape_odbc_value(value: str) -> str:
    """Safely escape a value used in an ODBC connection string."""
    return "{" + value.replace("}", "}}") + "}"


def test_database_connection() -> bool:
    """Test SQL Server connection and execute a read-only query."""
    connection = None

    try:
        env_file = find_env_file()
        load_dotenv(env_file, override=True)

        server = get_required_env("DB_SERVER")
        database = get_required_env("DB_NAME")
        username = get_required_env("DB_USERNAME")
        password = get_required_env("DB_PASSWORD")
        driver = get_required_env("DB_DRIVER")

        encrypt = os.getenv("DB_ENCRYPT", "no").strip()
        trust_certificate = os.getenv(
            "DB_TRUST_SERVER_CERTIFICATE",
            "yes",
        ).strip()

        timeout = int(
            os.getenv("DB_CONNECTION_TIMEOUT", "30").strip()
        )

        print(f"فایل تنظیمات پیدا شد: {env_file}")
        print(f"در حال اتصال به {server} / {database} ...")

        installed_drivers = pyodbc.drivers()

        if driver not in installed_drivers:
            print(f"\nخطا: درایور «{driver}» پیدا نشد.")
            print("درایورهای SQL قابل شناسایی:")

            for installed_driver in installed_drivers:
                print(f"  - {installed_driver}")

            return False

        connection_string = ";".join(
            [
                f"DRIVER={escape_odbc_value(driver)}",
                f"SERVER={escape_odbc_value(server)}",
                f"DATABASE={escape_odbc_value(database)}",
                f"UID={escape_odbc_value(username)}",
                f"PWD={escape_odbc_value(password)}",
                f"Encrypt={encrypt}",
                f"TrustServerCertificate={trust_certificate}",
                "APP=DemandForecast_AI Test Program",
            ]
        )

        connection = pyodbc.connect(
            connection_string,
            timeout=timeout,
        )

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                CAST(SERVERPROPERTY('ServerName') AS NVARCHAR(128))
                    AS ServerName,
                DB_NAME() AS DatabaseName,
                SUSER_SNAME() AS LoginName,
                CAST(SERVERPROPERTY('ProductVersion') AS NVARCHAR(128))
                    AS SQLVersion,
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

        result = cursor.fetchone()

        if result is None:
            print("\nخطا: اطلاعات دیتابیس دریافت نشد.")
            return False

        print("\nاتصال با موفقیت برقرار شد.")
        print("-" * 50)
        print(f"Server:          {result.ServerName}")
        print(f"Database:        {result.DatabaseName}")
        print(f"Login:           {result.LoginName}")
        print(f"SQL Version:     {result.SQLVersion}")
        print(f"Database State:  {result.DatabaseState}")
        print(f"Recovery Model:  {result.RecoveryModel}")
        print(f"Visible Tables:  {result.VisibleTableCount}")
        print("-" * 50)

        expected_server = server.split("\\")[0].lower()
        actual_server = str(result.ServerName).split("\\")[0].lower()

        server_is_correct = expected_server == actual_server
        database_is_correct = (
            str(result.DatabaseName).lower() == database.lower()
        )
        database_is_online = result.DatabaseState == "ONLINE"

        if not server_is_correct:
            print("هشدار: نام Server با مقدار موجود در .env یکسان نیست.")
            return False

        if not database_is_correct:
            print("هشدار: برنامه به دیتابیس مورد انتظار متصل نشده است.")
            return False

        if not database_is_online:
            print("هشدار: وضعیت دیتابیس ONLINE نیست.")
            return False

        print("نتیجه نهایی: اتصال به دیتابیس صحیح است.")
        return True

    except FileNotFoundError as error:
        print(f"\nخطای فایل: {error}")
        return False

    except ValueError as error:
        print(f"\nخطای تنظیمات: {error}")
        return False

    except pyodbc.Error as error:
        print("\nخطای اتصال به SQL Server:")
        print(error)
        return False

    except Exception as error:
        print(f"\nخطای پیش‌بینی‌نشده: {type(error).__name__}")
        print(error)
        return False

    finally:
        if connection is not None:
            connection.close()
            print("اتصال دیتابیس بسته شد.")


def main() -> int:
    test_succeeded = test_database_connection()

    if test_succeeded:
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Mapping


class DateRangeValidationError(ValueError):
    """Raised when a date range is missing, malformed, or invalid."""


@dataclass(frozen=True, slots=True)
class DateRange:
    """Framework-independent inclusive date range."""

    date_from: date
    date_to: date

    def __post_init__(self) -> None:
        self._validate_date_value(
            field_name="date_from",
            value=self.date_from,
        )
        self._validate_date_value(
            field_name="date_to",
            value=self.date_to,
        )

        if self.date_from > self.date_to:
            raise DateRangeValidationError(
                "date_from cannot be later than date_to."
            )

    @staticmethod
    def _validate_date_value(
        field_name: str,
        value: object,
    ) -> None:
        if isinstance(value, datetime) or not isinstance(value, date):
            raise DateRangeValidationError(
                f"{field_name} must be a date value, not datetime."
            )

    @staticmethod
    def _parse_iso_date(
        field_name: str,
        value: object,
    ) -> date:
        if not isinstance(value, str):
            raise DateRangeValidationError(
                f"{field_name} must be an ISO date string."
            )

        normalized_value = value.strip()

        if not normalized_value:
            raise DateRangeValidationError(
                f"{field_name} is required."
            )

        try:
            return date.fromisoformat(normalized_value)
        except ValueError as error:
            raise DateRangeValidationError(
                f"{field_name} must use YYYY-MM-DD format."
            ) from error

    @classmethod
    def from_iso_strings(
        cls,
        date_from: str,
        date_to: str,
    ) -> DateRange:
        """Create a validated range from ISO-formatted strings."""

        return cls(
            date_from=cls._parse_iso_date(
                field_name="date_from",
                value=date_from,
            ),
            date_to=cls._parse_iso_date(
                field_name="date_to",
                value=date_to,
            ),
        )

    @classmethod
    def from_dict(
        cls,
        payload: Mapping[str, object],
    ) -> DateRange:
        """Rebuild a range from a JSON-compatible mapping."""

        if not isinstance(payload, Mapping):
            raise DateRangeValidationError(
                "Date range payload must be a mapping."
            )

        return cls(
            date_from=cls._parse_iso_date(
                field_name="date_from",
                value=payload.get("date_from"),
            ),
            date_to=cls._parse_iso_date(
                field_name="date_to",
                value=payload.get("date_to"),
            ),
        )

    def to_dict(self) -> dict[str, str]:
        """Convert the range to a JSON-compatible dictionary."""

        return {
            "date_from": self.date_from.isoformat(),
            "date_to": self.date_to.isoformat(),
        }

    @property
    def end_exclusive(self) -> date:
        """
        Return the day after date_to.

        SQL datetime filters should use:
            column >= date_from
            AND column < end_exclusive
        """

        try:
            return self.date_to + timedelta(days=1)
        except OverflowError as error:
            raise DateRangeValidationError(
                "date_to is too large to create an exclusive upper bound."
            ) from error

    @property
    def days_inclusive(self) -> int:
        """Return the number of calendar days in the inclusive range."""

        return (self.date_to - self.date_from).days + 1

    def to_query_parameters(self) -> dict[str, date]:
        """Return safe values for a parameterized database query."""

        return {
            "date_from": self.date_from,
            "date_to_exclusive": self.end_exclusive,
        }
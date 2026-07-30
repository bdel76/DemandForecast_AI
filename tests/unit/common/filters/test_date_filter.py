from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError
from datetime import date, datetime

from common.filters import (
    DateRange,
    DateRangeValidationError,
)


class DateRangeTests(unittest.TestCase):
    def test_creates_valid_date_range(self) -> None:
        date_range = DateRange(
            date_from=date(2026, 7, 1),
            date_to=date(2026, 7, 31),
        )

        self.assertEqual(
            date_range.date_from,
            date(2026, 7, 1),
        )
        self.assertEqual(
            date_range.date_to,
            date(2026, 7, 31),
        )
        self.assertEqual(date_range.days_inclusive, 31)

    def test_accepts_single_day_range(self) -> None:
        date_range = DateRange(
            date_from=date(2026, 7, 15),
            date_to=date(2026, 7, 15),
        )

        self.assertEqual(date_range.days_inclusive, 1)
        self.assertEqual(
            date_range.end_exclusive,
            date(2026, 7, 16),
        )

    def test_builds_range_from_iso_strings(self) -> None:
        date_range = DateRange.from_iso_strings(
            date_from="2026-07-01",
            date_to="2026-07-31",
        )

        self.assertEqual(
            date_range,
            DateRange(
                date_from=date(2026, 7, 1),
                date_to=date(2026, 7, 31),
            ),
        )

    def test_rejects_reversed_range(self) -> None:
        with self.assertRaisesRegex(
            DateRangeValidationError,
            "date_from cannot be later than date_to",
        ):
            DateRange(
                date_from=date(2026, 7, 31),
                date_to=date(2026, 7, 1),
            )

    def test_rejects_empty_start_date(self) -> None:
        with self.assertRaisesRegex(
            DateRangeValidationError,
            "date_from is required",
        ):
            DateRange.from_iso_strings(
                date_from="",
                date_to="2026-07-31",
            )

    def test_rejects_invalid_iso_format(self) -> None:
        with self.assertRaisesRegex(
            DateRangeValidationError,
            "YYYY-MM-DD",
        ):
            DateRange.from_iso_strings(
                date_from="07/01/2026",
                date_to="2026-07-31",
            )

    def test_rejects_datetime_values(self) -> None:
        with self.assertRaisesRegex(
            DateRangeValidationError,
            "date_from must be a date value",
        ):
            DateRange(
                date_from=datetime(2026, 7, 1, 10, 30),
                date_to=date(2026, 7, 31),
            )

    def test_serializes_to_dictionary(self) -> None:
        date_range = DateRange(
            date_from=date(2026, 7, 1),
            date_to=date(2026, 7, 31),
        )

        self.assertEqual(
            date_range.to_dict(),
            {
                "date_from": "2026-07-01",
                "date_to": "2026-07-31",
            },
        )

    def test_restores_from_dictionary(self) -> None:
        date_range = DateRange.from_dict(
            {
                "date_from": "2026-07-01",
                "date_to": "2026-07-31",
            }
        )

        self.assertEqual(
            date_range.date_from,
            date(2026, 7, 1),
        )
        self.assertEqual(
            date_range.date_to,
            date(2026, 7, 31),
        )

    def test_rejects_missing_dictionary_value(self) -> None:
        with self.assertRaisesRegex(
            DateRangeValidationError,
            "date_to must be an ISO date string",
        ):
            DateRange.from_dict(
                {
                    "date_from": "2026-07-01",
                }
            )

    def test_returns_exclusive_query_boundary(self) -> None:
        date_range = DateRange(
            date_from=date(2026, 7, 1),
            date_to=date(2026, 7, 31),
        )

        self.assertEqual(
            date_range.to_query_parameters(),
            {
                "date_from": date(2026, 7, 1),
                "date_to_exclusive": date(2026, 8, 1),
            },
        )

    def test_is_immutable(self) -> None:
        date_range = DateRange(
            date_from=date(2026, 7, 1),
            date_to=date(2026, 7, 31),
        )

        with self.assertRaises(FrozenInstanceError):
            date_range.date_to = date(2026, 8, 1)


if __name__ == "__main__":
    unittest.main()
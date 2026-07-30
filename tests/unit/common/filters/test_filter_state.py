from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError
from datetime import date, datetime, timedelta, timezone

from common.filters import (
    DateRangeValidationError,
    FilterDraft,
    FilterState,
    FilterStateValidationError,
)


class FilterStateTests(unittest.TestCase):
    def test_initial_state_does_not_apply_filter(self) -> None:
        state = FilterState.initial("2026-07-01", "2026-07-31")
        self.assertIsNone(state.applied)
        self.assertIsNone(state.applied_at)
        self.assertEqual(state.revision, 0)
        self.assertTrue(state.has_pending_changes)

    def test_empty_initial_state_has_no_pending_changes(self) -> None:
        state = FilterState.initial()
        self.assertFalse(state.has_pending_changes)

    def test_draft_normalizes_whitespace_and_empty_values(self) -> None:
        draft = FilterDraft(" 2026-07-01 ", "   ")
        self.assertEqual(draft.date_from, "2026-07-01")
        self.assertIsNone(draft.date_to)

    def test_apply_creates_first_revision(self) -> None:
        timestamp = datetime(2026, 7, 30, 8, 15, tzinfo=timezone.utc)
        state = FilterState.initial("2026-07-01", "2026-07-31")
        applied = state.apply_draft(timestamp)
        self.assertEqual(applied.applied.date_from, date(2026, 7, 1))
        self.assertEqual(applied.applied.date_to, date(2026, 7, 31))
        self.assertEqual(applied.applied_at, timestamp)
        self.assertEqual(applied.revision, 1)
        self.assertFalse(applied.has_pending_changes)

    def test_apply_converts_timestamp_to_utc(self) -> None:
        iran_offset = timezone(timedelta(hours=3, minutes=30))
        timestamp = datetime(2026, 7, 30, 12, 0, tzinfo=iran_offset)
        applied = FilterState.initial(
            "2026-07-01", "2026-07-31"
        ).apply_draft(timestamp)
        self.assertEqual(
            applied.applied_at,
            datetime(2026, 7, 30, 8, 30, tzinfo=timezone.utc),
        )

    def test_invalid_apply_preserves_original_state(self) -> None:
        state = FilterState.initial("2026-07-31", "2026-07-01")
        with self.assertRaises(DateRangeValidationError):
            state.apply_draft()
        self.assertIsNone(state.applied)
        self.assertEqual(state.revision, 0)

    def test_incomplete_apply_preserves_original_state(self) -> None:
        state = FilterState.initial("2026-07-01", None)
        with self.assertRaisesRegex(
            DateRangeValidationError, "date_to is required"
        ):
            state.apply_draft()
        self.assertIsNone(state.applied)
        self.assertEqual(state.revision, 0)

    def test_update_draft_preserves_last_applied_range(self) -> None:
        timestamp = datetime(2026, 7, 30, tzinfo=timezone.utc)
        applied = FilterState.initial(
            "2026-07-01", "2026-07-31"
        ).apply_draft(timestamp)
        changed = applied.update_draft("2026-08-01", "2026-08-31")
        self.assertEqual(changed.applied, applied.applied)
        self.assertEqual(changed.revision, 1)
        self.assertTrue(changed.has_pending_changes)

    def test_second_apply_increments_revision(self) -> None:
        first = FilterState.initial(
            "2026-07-01", "2026-07-31"
        ).apply_draft(datetime(2026, 7, 30, tzinfo=timezone.utc))
        second = first.update_draft(
            "2026-08-01", "2026-08-31"
        ).apply_draft(datetime(2026, 8, 30, tzinfo=timezone.utc))
        self.assertEqual(second.revision, 2)
        self.assertEqual(second.applied.date_from, date(2026, 8, 1))

    def test_reset_changes_only_draft(self) -> None:
        applied = FilterState.initial(
            "2026-07-01", "2026-07-31"
        ).apply_draft(datetime(2026, 7, 30, tzinfo=timezone.utc))
        reset = applied.reset_draft("2026-07-15", "2026-07-30")
        self.assertEqual(reset.applied, applied.applied)
        self.assertEqual(reset.revision, 1)
        self.assertTrue(reset.has_pending_changes)

    def test_serialization_round_trip(self) -> None:
        original = FilterState.initial(
            "2026-07-01", "2026-07-31"
        ).apply_draft(datetime(2026, 7, 30, tzinfo=timezone.utc))
        restored = FilterState.from_dict(original.to_dict())
        self.assertEqual(restored, original)

    def test_rejects_unknown_schema_version(self) -> None:
        payload = FilterState.initial().to_dict()
        payload["schema_version"] = "99.0"
        with self.assertRaisesRegex(
            FilterStateValidationError, "unsupported"
        ):
            FilterState.from_dict(payload)

    def test_rejects_naive_applied_timestamp(self) -> None:
        with self.assertRaisesRegex(
            FilterStateValidationError, "timezone-aware"
        ):
            FilterState(
                draft=FilterDraft("2026-07-01", "2026-07-31"),
                applied=FilterDraft(
                    "2026-07-01", "2026-07-31"
                ).to_date_range(),
                applied_at=datetime(2026, 7, 30),
                revision=1,
            )

    def test_rejects_inconsistent_applied_state(self) -> None:
        with self.assertRaisesRegex(
            FilterStateValidationError, "both exist"
        ):
            FilterState(
                draft=FilterDraft(),
                applied=None,
                applied_at=datetime.now(timezone.utc),
                revision=0,
            )

    def test_state_is_immutable(self) -> None:
        state = FilterState.initial()
        with self.assertRaises(FrozenInstanceError):
            state.revision = 10


if __name__ == "__main__":
    unittest.main()

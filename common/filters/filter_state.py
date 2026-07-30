from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import ClassVar, Mapping

from common.filters.date_filter import (
    DateRange,
    DateRangeValidationError,
)


class FilterStateValidationError(ValueError):
    """Raised when persisted filter state is malformed or inconsistent."""


def _normalize_optional_text(
    field_name: str,
    value: object,
) -> str | None:
    if value is None:
        return None

    if not isinstance(value, str):
        raise FilterStateValidationError(
            f"{field_name} must be a string or None."
        )

    normalized_value = value.strip()
    return normalized_value or None


def _normalize_utc_datetime(value: datetime) -> datetime:
    if not isinstance(value, datetime):
        raise FilterStateValidationError(
            "applied_at must be a datetime value."
        )

    if value.tzinfo is None or value.utcoffset() is None:
        raise FilterStateValidationError(
            "applied_at must be timezone-aware."
        )

    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class FilterDraft:
    """Editable date values that may temporarily be incomplete or invalid."""

    date_from: str | None = None
    date_to: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "date_from",
            _normalize_optional_text("date_from", self.date_from),
        )
        object.__setattr__(
            self,
            "date_to",
            _normalize_optional_text("date_to", self.date_to),
        )

    def to_date_range(self) -> DateRange:
        """Validate the draft and return an applied DateRange."""

        if self.date_from is None:
            raise DateRangeValidationError(
                "date_from is required."
            )

        if self.date_to is None:
            raise DateRangeValidationError(
                "date_to is required."
            )

        return DateRange.from_iso_strings(
            date_from=self.date_from,
            date_to=self.date_to,
        )

    def to_dict(self) -> dict[str, str | None]:
        return {
            "date_from": self.date_from,
            "date_to": self.date_to,
        }

    @classmethod
    def from_dict(
        cls,
        payload: Mapping[str, object],
    ) -> FilterDraft:
        if not isinstance(payload, Mapping):
            raise FilterStateValidationError(
                "draft must be a mapping."
            )

        return cls(
            date_from=payload.get("date_from"),
            date_to=payload.get("date_to"),
        )


@dataclass(frozen=True, slots=True)
class FilterState:
    """Immutable Draft/Applied state for shared application filters."""

    SCHEMA_VERSION: ClassVar[str] = "1.0"

    draft: FilterDraft
    applied: DateRange | None = None
    applied_at: datetime | None = None
    revision: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.draft, FilterDraft):
            raise FilterStateValidationError(
                "draft must be a FilterDraft instance."
            )

        if self.applied is not None and not isinstance(
            self.applied,
            DateRange,
        ):
            raise FilterStateValidationError(
                "applied must be a DateRange or None."
            )

        if isinstance(self.revision, bool) or not isinstance(
            self.revision,
            int,
        ):
            raise FilterStateValidationError(
                "revision must be an integer."
            )

        if self.revision < 0:
            raise FilterStateValidationError(
                "revision cannot be negative."
            )

        if (self.applied is None) != (self.applied_at is None):
            raise FilterStateValidationError(
                "applied and applied_at must either both exist or both be None."
            )

        if self.applied_at is not None:
            object.__setattr__(
                self,
                "applied_at",
                _normalize_utc_datetime(self.applied_at),
            )

        if self.applied is None and self.revision != 0:
            raise FilterStateValidationError(
                "revision must be zero when no filter has been applied."
            )

        if self.applied is not None and self.revision == 0:
            raise FilterStateValidationError(
                "revision must be greater than zero after apply."
            )

    @classmethod
    def initial(
        cls,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> FilterState:
        """Create an initial state without running a query."""

        return cls(
            draft=FilterDraft(
                date_from=date_from,
                date_to=date_to,
            )
        )

    def update_draft(
        self,
        date_from: str | None,
        date_to: str | None,
    ) -> FilterState:
        """Return a new state while preserving the last applied range."""

        return replace(
            self,
            draft=FilterDraft(
                date_from=date_from,
                date_to=date_to,
            ),
        )

    def reset_draft(
        self,
        default_date_from: str | None = None,
        default_date_to: str | None = None,
    ) -> FilterState:
        """Reset only Draft; Applied remains active until the next apply."""

        return self.update_draft(
            date_from=default_date_from,
            date_to=default_date_to,
        )

    def apply_draft(
        self,
        applied_at: datetime | None = None,
    ) -> FilterState:
        """Validate Draft and atomically create a new Applied revision."""

        validated_range = self.draft.to_date_range()
        timestamp = _normalize_utc_datetime(
            applied_at or datetime.now(timezone.utc)
        )

        return replace(
            self,
            applied=validated_range,
            applied_at=timestamp,
            revision=self.revision + 1,
        )

    @property
    def has_pending_changes(self) -> bool:
        if self.applied is None:
            return (
                self.draft.date_from is not None
                or self.draft.date_to is not None
            )

        return self.draft.to_dict() != self.applied.to_dict()

    def to_dict(self) -> dict[str, object]:
        """Convert state to a JSON-compatible dictionary for dcc.Store."""

        return {
            "schema_version": self.SCHEMA_VERSION,
            "draft": self.draft.to_dict(),
            "applied": (
                self.applied.to_dict()
                if self.applied is not None
                else None
            ),
            "applied_at": (
                self.applied_at.isoformat()
                if self.applied_at is not None
                else None
            ),
            "revision": self.revision,
        }

    @classmethod
    def from_dict(
        cls,
        payload: Mapping[str, object],
    ) -> FilterState:
        """Restore and validate state from dcc.Store-compatible data."""

        if not isinstance(payload, Mapping):
            raise FilterStateValidationError(
                "filter state payload must be a mapping."
            )

        schema_version = payload.get("schema_version")

        if schema_version != cls.SCHEMA_VERSION:
            raise FilterStateValidationError(
                f"unsupported filter state schema: {schema_version!r}."
            )

        draft = FilterDraft.from_dict(payload.get("draft"))

        applied_payload = payload.get("applied")
        applied_at_payload = payload.get("applied_at")

        if applied_payload is None:
            applied = None
        elif isinstance(applied_payload, Mapping):
            applied = DateRange.from_dict(applied_payload)
        else:
            raise FilterStateValidationError(
                "applied must be a mapping or None."
            )

        if applied_at_payload is None:
            applied_at = None
        elif isinstance(applied_at_payload, str):
            try:
                applied_at = datetime.fromisoformat(applied_at_payload)
            except ValueError as error:
                raise FilterStateValidationError(
                    "applied_at must be a valid ISO datetime."
                ) from error
        else:
            raise FilterStateValidationError(
                "applied_at must be an ISO datetime string or None."
            )

        revision = payload.get("revision")

        return cls(
            draft=draft,
            applied=applied,
            applied_at=applied_at,
            revision=revision,
        )

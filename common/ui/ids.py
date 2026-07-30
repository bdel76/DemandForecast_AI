"""Central IDs for shared Dash components."""

from __future__ import annotations

import re


_ID_PART_PATTERN = re.compile(r"^[a-z][a-z0-9-]*$")


def make_component_id(scope: str, name: str) -> str:
    """Create a predictable and validated component ID."""

    for value, label in ((scope, "scope"), (name, "name")):
        if not _ID_PART_PATTERN.fullmatch(value):
            raise ValueError(
                f"Invalid component ID {label}: {value!r}"
            )

    return f"{scope}--{name}"


class AppIds:
    """IDs owned by the shared application shell."""

    ROOT = make_component_id("app", "root")
    HEADER = make_component_id("app", "header")
    SIDEBAR = make_component_id("app", "sidebar")
    CONTENT = make_component_id("app", "content")
    STATUS_BAR = make_component_id("app", "status-bar")
    DB_HEALTH_BUTTON = make_component_id(
        "home",
        "db-health-button",
    )
    DB_HEALTH_RESULT = make_component_id(
        "home",
        "db-health-result",
    )

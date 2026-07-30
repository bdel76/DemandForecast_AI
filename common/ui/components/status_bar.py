# -*- coding: utf-8 -*-
"""Shared application status bar."""

from __future__ import annotations

from dash import html

from common.ui.ids import AppIds
from common.ui.theme import UI_BASELINE_VERSION


def build_status_bar() -> html.Footer:
    """Build a non-sensitive application status bar."""

    return html.Footer(
        id=AppIds.STATUS_BAR,
        className="app-status-bar",
        children=[
            html.Span("DemandForecast AI"),
            html.Span(f"UI Baseline {UI_BASELINE_VERSION}"),
            html.Span("محیط محلی توسعه"),
        ],
    )

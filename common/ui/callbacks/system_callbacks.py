# -*- coding: utf-8 -*-
"""Callbacks owned by the shared system UI."""

from __future__ import annotations

from dash import Dash, Input, Output, html

from common.services.system_health import (
    SystemHealthResult,
    check_system_health,
)
from common.ui.ids import AppIds


def _build_health_result(
    result: SystemHealthResult,
) -> html.Div:
    status_class = (
        "health-result health-result--success"
        if result.is_healthy
        else "health-result health-result--error"
    )

    details = [
        html.Div(
            className="health-detail",
            children=[
                html.Dt(detail.label),
                html.Dd(detail.value),
            ],
        )
        for detail in result.details
    ]

    return html.Div(
        className=status_class,
        children=[
            html.Strong(result.title),
            html.P(result.message),
            html.Dl(details) if details else None,
        ],
    )


def register_system_callbacks(app: Dash) -> None:
    """Register shared callbacks on one Dash application."""

    @app.callback(
        Output(AppIds.DB_HEALTH_RESULT, "children"),
        Input(AppIds.DB_HEALTH_BUTTON, "n_clicks"),
        prevent_initial_call=True,
    )
    def update_database_health(
        _n_clicks: int | None,
    ) -> html.Div:
        result = check_system_health()
        return _build_health_result(result)

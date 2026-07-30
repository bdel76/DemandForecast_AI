# -*- coding: utf-8 -*-
"""Shared application sidebar."""

from __future__ import annotations

from dash import dcc, html

from common.ui.ids import AppIds
from common.ui.navigation import NAVIGATION_ITEMS
from common.ui.theme import APP_SHORT_TITLE


def _build_navigation_item(
    label: str,
    path: str,
    enabled: bool,
) -> html.Div:
    if enabled:
        content = dcc.Link(
            label,
            href=path,
            className="sidebar-link",
        )
        class_name = "sidebar-item sidebar-item--enabled"
    else:
        content = html.Div(
            [
                html.Span(label),
                html.Small("به‌زودی"),
            ],
            className="sidebar-link sidebar-link--disabled",
        )
        class_name = "sidebar-item sidebar-item--disabled"

    return html.Div(content, className=class_name)


def build_sidebar() -> html.Aside:
    """Build the right-to-left application sidebar."""

    return html.Aside(
        id=AppIds.SIDEBAR,
        className="app-sidebar",
        children=[
            html.Div(
                APP_SHORT_TITLE,
                className="app-sidebar__brand",
            ),
            html.Nav(
                className="app-sidebar__navigation",
                children=[
                    _build_navigation_item(
                        item.label,
                        item.path,
                        item.enabled,
                    )
                    for item in NAVIGATION_ITEMS
                ],
            ),
        ],
    )

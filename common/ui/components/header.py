# -*- coding: utf-8 -*-
"""Shared application header."""

from __future__ import annotations

from dash import html

from common.ui.ids import AppIds
from common.ui.theme import APP_DESCRIPTION, APP_TITLE


def build_header() -> html.Header:
    """Build the application header."""

    return html.Header(
        id=AppIds.HEADER,
        className="app-header",
        children=[
            html.Div(
                className="app-header__identity",
                children=[
                    html.H1(APP_TITLE, className="app-header__title"),
                    html.P(
                        APP_DESCRIPTION,
                        className="app-header__description",
                    ),
                ],
            ),
            html.Div(
                className="app-header__badge",
                children="نسخه توسعه",
            ),
        ],
    )

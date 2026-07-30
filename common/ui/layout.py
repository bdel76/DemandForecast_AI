"""Build the shared Dash application shell."""

from __future__ import annotations

from dash import html, page_container

from common.ui.components.header import build_header
from common.ui.components.sidebar import build_sidebar
from common.ui.components.status_bar import build_status_bar
from common.ui.ids import AppIds


def build_app_layout() -> html.Div:
    """Return the stable application shell."""

    return html.Div(
        id=AppIds.ROOT,
        className="app-shell",
        dir="rtl",
        children=[
            build_header(),
            html.Div(
                className="app-body",
                children=[
                    build_sidebar(),
                    html.Main(
                        id=AppIds.CONTENT,
                        className="app-content",
                        children=page_container,
                    ),
                ],
            ),
            build_status_bar(),
        ],
    )

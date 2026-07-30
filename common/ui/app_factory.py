# -*- coding: utf-8 -*-
"""Dash application factory."""

from __future__ import annotations

from pathlib import Path

from dash import Dash

from common.ui.callbacks.system_callbacks import (
    register_system_callbacks,
)
from common.ui.layout import build_app_layout
from common.ui.pages import home_page
from common.ui.theme import APP_DESCRIPTION, APP_TITLE


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ASSETS_FOLDER = PROJECT_ROOT / "assets"


INDEX_STRING = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""


def create_app() -> Dash:
    """Create and configure one Dash application instance."""

    app = Dash(
        __name__,
        use_pages=True,
        pages_folder="",
        assets_folder=str(ASSETS_FOLDER),
        title=APP_TITLE,
        update_title="در حال بارگذاری...",
        meta_tags=[
            {
                "name": "description",
                "content": APP_DESCRIPTION,
            },
            {
                "name": "viewport",
                "content": (
                    "width=device-width, initial-scale=1"
                ),
            },
        ],
        suppress_callback_exceptions=False,
    )

    app.index_string = INDEX_STRING
    home_page.register()
    app.layout = build_app_layout
    register_system_callbacks(app)

    return app

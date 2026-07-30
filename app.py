# -*- coding: utf-8 -*-
"""Local entry point for the DemandForecast Dash application."""

from __future__ import annotations

from common.ui.app_factory import create_app


app = create_app()
server = app.server


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8050,
        debug=True,
        use_reloader=False,
    )

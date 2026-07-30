"""Smoke tests for the first Dash application baseline."""

from __future__ import annotations

import unittest

from common.ui.app_factory import create_app
from common.ui.ids import AppIds
from common.ui.theme import APP_TITLE


class DashApplicationSmokeTest(unittest.TestCase):
    """Verify startup without opening a browser or querying SQL."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = create_app()

    def test_title_is_configured(self) -> None:
        self.assertEqual(self.app.title, APP_TITLE)

    def test_root_page_responds(self) -> None:
        client = self.app.server.test_client()
        response = client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"<!DOCTYPE html>", response.data)

    def test_database_callback_is_registered(self) -> None:
        callback_key = (
            f"{AppIds.DB_HEALTH_RESULT}.children"
        )

        self.assertIn(callback_key, self.app.callback_map)


if __name__ == "__main__":
    unittest.main()

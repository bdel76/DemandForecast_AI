# -*- coding: utf-8 -*-
"""Shared home page for the Dash application."""

from __future__ import annotations

import dash
from dash import dcc, html

from common.ui.ids import AppIds
from common.ui.theme import APP_TITLE


def register() -> None:
    """Register the home page exactly once."""

    if __name__ in dash.page_registry:
        return

    dash.register_page(
        __name__,
        path="/",
        name="خانه",
        title=APP_TITLE,
        order=0,
        layout=layout,
    )


def _build_module_card(
    title: str,
    description: str,
    status: str,
) -> html.Article:
    return html.Article(
        className="module-card",
        children=[
            html.Div(status, className="module-card__status"),
            html.H3(title, className="module-card__title"),
            html.P(
                description,
                className="module-card__description",
            ),
        ],
    )


def layout() -> html.Div:
    """Return the home-page layout."""

    return html.Div(
        className="page home-page",
        children=[
            html.Section(
                className="page-heading",
                children=[
                    html.P(
                        "زیرساخت مشترک",
                        className="page-heading__eyebrow",
                    ),
                    html.H2(
                        "شروع کنترل‌شده سامانه",
                        className="page-heading__title",
                    ),
                    html.P(
                        (
                            "در این مرحله پوسته اصلی، مسیریابی، "
                            "RTL و سلامت اتصال دیتابیس بررسی می‌شود."
                        ),
                        className="page-heading__description",
                    ),
                ],
            ),
            html.Section(
                className="module-grid",
                children=[
                    _build_module_card(
                        "گزارش‌ها",
                        (
                            "گزارش‌های تفصیلی و قابل خروجی "
                            "از داده‌های فروش."
                        ),
                        "در انتظار طراحی",
                    ),
                    _build_module_card(
                        "پیش‌بینی",
                        (
                            "نمایش نتایج پیش‌بینی و مقایسه "
                            "با فروش واقعی."
                        ),
                        "در انتظار طراحی",
                    ),
                    _build_module_card(
                        "داشبورد",
                        (
                            "شاخص‌ها و نمای مدیریتی از عملکرد "
                            "فروش."
                        ),
                        "در انتظار طراحی",
                    ),
                ],
            ),
            html.Section(
                className="health-panel",
                children=[
                    html.Div(
                        className="health-panel__heading",
                        children=[
                            html.H3("سلامت اتصال دیتابیس"),
                            html.P(
                                (
                                    "این کنترل فقط اطلاعات سلامت "
                                    "را می‌خواند و داده‌ای تغییر نمی‌دهد."
                                )
                            ),
                        ],
                    ),
                    html.Button(
                        "بررسی اتصال",
                        id=AppIds.DB_HEALTH_BUTTON,
                        className="primary-button",
                        n_clicks=0,
                        type="button",
                    ),
                    dcc.Loading(
                        type="circle",
                        children=html.Div(
                            id=AppIds.DB_HEALTH_RESULT,
                            className="health-result",
                            children=(
                                "برای بررسی، دکمه بالا را انتخاب کنید."
                            ),
                        ),
                    ),
                ],
            ),
        ],
    )

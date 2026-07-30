# -*- coding: utf-8 -*-
"""Shared application navigation definitions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NavigationItem:
    """One item displayed in the application sidebar."""

    key: str
    label: str
    path: str
    enabled: bool


NAVIGATION_ITEMS: tuple[NavigationItem, ...] = (
    NavigationItem(
        key="home",
        label="خانه",
        path="/",
        enabled=True,
    ),
    NavigationItem(
        key="reports",
        label="گزارش‌ها",
        path="/reports",
        enabled=False,
    ),
    NavigationItem(
        key="forecast",
        label="پیش‌بینی",
        path="/forecast",
        enabled=False,
    ),
    NavigationItem(
        key="dashboard",
        label="داشبورد مدیریتی",
        path="/dashboard",
        enabled=False,
    ),
)

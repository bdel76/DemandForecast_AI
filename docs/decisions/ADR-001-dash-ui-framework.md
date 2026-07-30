# ADR-001: انتخاب Dash برای رابط کاربری

## وضعیت

APPROVED — LOCKED

## تصمیم

رابط کاربری پروژه DemandForecast با Plotly Dash و معماری چندصفحه‌ای
پیاده‌سازی می‌شود.

## قواعد قفل‌شده

- رابط کاربری فارسی و راست‌چین است.
- UI مستقیماً Query دیتابیس اجرا نمی‌کند.
- مسیر فراخوانی `UI → Service → Database` است.
- شناسه Componentهای مشترک به‌صورت متمرکز تعریف می‌شوند.
- Duplicate Callback Output به‌صورت پیش‌فرض ممنوع است.
- داده حجیم در State مرورگر نگهداری نمی‌شود.
- هر مرحله پیش از Commit باید Compile و Smoke Test شود.
- Report، Forecast و Dashboard صفحات دامنه‌ای خود را خواهند داشت.

## نسخه خط مبنا

UI Baseline 0.1.0

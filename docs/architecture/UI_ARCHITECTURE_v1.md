# معماری رابط کاربری نسخه ۱

## لایه‌ها

1. `app.py`: ورودی محلی برنامه
2. `common/ui`: پوسته، صفحه مشترک، Component و Callback
3. `common/services`: منطق هماهنگ‌کننده مستقل از Dash
4. `common/database`: اتصال و اجرای عملیات دیتابیس
5. `assets/styles`: تم، Layout و RTL
6. `tests/smoke`: کنترل راه‌اندازی برنامه

## قاعده Callback

Callback فقط ورودی UI را دریافت و Service را فراخوانی می‌کند. منطق
کسب‌وکار و SQL داخل Callback قرار نمی‌گیرند.

## وضعیت فعلی

فقط صفحه خانه و کنترل خواندنی سلامت دیتابیس فعال است. صفحات Report،
Forecast و Dashboard هنوز وارد پیاده‌سازی نشده‌اند.

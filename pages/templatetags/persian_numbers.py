# pages/templatetags/persian_numbers.py

from django import template
from decimal import Decimal, InvalidOperation

register = template.Library()

# دیکشنری تبدیل اعداد
PERSIAN_DIGITS = {
    '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
    '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹',
}

@register.filter(name='to_persian_digit')
def to_persian_digit(number):
    """
    فیلتر جدید: فقط ارقام انگلیسی را به فارسی تبدیل می‌کند.
    (مناسب برای شماره تلفن، کد پستی و ...)
    """
    output = ""
    try:
        for digit in str(number):
            output += PERSIAN_DIGITS.get(digit, digit)
        return output
    except (ValueError, TypeError):
        return number


@register.filter(name='to_persian_int')
def to_persian_int(number):
    """
    فیلتر قبلی: اعداد را با جداکننده هزارگان فرمت می‌کند.
    (مناسب برای قیمت‌ها)
    """
    try:
        # ۱. فرمت‌دهی با کاما (بدون اعشار)
        number_with_commas = "{:,.0f}".format(Decimal(number))

        # ۲. تبدیل ارقام و کاما به فارسی
        persian_map = PERSIAN_DIGITS.copy()
        persian_map.update({',': '٬'}) # کاما را هم اضافه می‌کنیم

        output = ""
        for char in str(number_with_commas):
            output += persian_map.get(char, char)
        return output
    except (ValueError, TypeError, InvalidOperation):
        return number
from django import template
import locale

register = template.Library()

@register.filter
def currency_format(value):
    """
    Định dạng một số thành chuỗi tiền tệ theo kiểu Việt Nam (dấu chấm).
    Ví dụ: 5000000 -> "5.000.000"
    """
    if value is None or value == '':
        return 0
    try:
        # Chuyển đổi thành số nguyên để bỏ phần thập phân
        val = int(value)
        # Sử dụng f-string để định dạng với dấu phẩy, sau đó thay thế bằng dấu chấm
        return f"{val:,}".replace(",", ".")
    except (ValueError, TypeError):
        return value
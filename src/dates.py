"""Локальное время и календарь без обращения к системной оболочке."""
import calendar
from datetime import datetime

MONTHS = ("Январь Февраль Март Апрель Май Июнь Июль Август Сентябрь "
          "Октябрь Ноябрь Декабрь").split()
MIN_YEAR = 1
MAX_YEAR = 9999


def date():
    print(datetime.now().strftime("%d.%m.%Y %H:%M:%S"))


def month_view(month, year):
    """Построить месяц с понедельника по воскресенье."""
    title = f"{MONTHS[month - 1]} {year}".center(20)
    lines = [title, "Пн Вт Ср Чт Пт Сб Вс"]
    for week in calendar.monthcalendar(year, month):
        row = " ".join(f"{n:2}" if n else "  " for n in week)
        lines.append(row.rstrip())
    return "\n".join(lines)


def cal(first=None, second=None):
    """Показать текущий месяц, год или указанный месяц года."""
    now = datetime.now()
    if first is None:
        print(month_view(now.month, now.year))
        return
    try:
        year = int(second or first)
        month = int(first) if second else None
    except ValueError as exc:
        raise ValueError("Ожидаются числа — cal [месяц] год") from exc
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ValueError("Укажите год от 1 до 9999")
    if month is None:
        print("\n\n".join(month_view(m, year) for m in range(1, 13)))
    elif 1 <= month <= len(MONTHS):
        print(month_view(month, year))
    else:
        raise ValueError("Укажите месяц от 1 до 12")

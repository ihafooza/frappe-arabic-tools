"""Arabic date formatting for print formats and reports."""

from __future__ import annotations

from datetime import date, datetime

ARABIC_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]

ARABIC_WEEKDAYS = [
    "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد",
]


def arabic_date(value: date | datetime | str, *, with_weekday: bool = False) -> str:
    """Format a date the way Egyptian and Gulf documents usually read.

    >>> arabic_date("2027-01-01")
    '1 يناير 2027'
    >>> arabic_date("2027-01-01", with_weekday=True)
    'الجمعة 1 يناير 2027'
    """
    if isinstance(value, str):
        value = datetime.fromisoformat(value[:19])

    parts = [str(value.day), ARABIC_MONTHS[value.month - 1], str(value.year)]
    text = " ".join(parts)

    if with_weekday:
        text = f"{ARABIC_WEEKDAYS[value.weekday()]} {text}"

    return text

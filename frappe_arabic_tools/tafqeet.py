"""Arabic number-to-words (tafqeet) for invoices and print formats.

Pure Python, no dependencies. Handles integers up to 999,999,999,999 and
renders an amount with its currency and fraction the way Arabic invoices
expect it: "فقط ثلاثة آلاف وخمسمائة جنيه مصري لا غير".
"""

from __future__ import annotations

ONES = [
    "", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة",
]
TEENS = [
    "عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر",
    "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر",
]
TENS = [
    "", "", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون",
]
HUNDREDS = [
    "", "مائة", "مائتان", "ثلاثمائة", "أربعمائة", "خمسمائة",
    "ستمائة", "سبعمائة", "ثمانمائة", "تسعمائة",
]

# (singular, dual, plural) for each scale above a thousand.
SCALES = [
    (10**12, ("تريليون", "تريليونان", "تريليونات")),
    (10**9, ("مليار", "ملياران", "مليارات")),
    (10**6, ("مليون", "مليونان", "ملايين")),
    (10**3, ("ألف", "ألفان", "آلاف")),
]

CURRENCIES = {
    "EGP": ("جنيه مصري", "جنيهان مصريان", "جنيهات مصرية", "قرش", "قرشان", "قروش"),
    "SAR": ("ريال سعودي", "ريالان سعوديان", "ريالات سعودية", "هللة", "هللتان", "هللات"),
    "AED": ("درهم إماراتي", "درهمان إماراتيان", "دراهم إماراتية", "فلس", "فلسان", "فلوس"),
    "USD": ("دولار أمريكي", "دولاران أمريكيان", "دولارات أمريكية", "سنت", "سنتان", "سنتات"),
    "EUR": ("يورو", "يوروان", "يوروات", "سنت", "سنتان", "سنتات"),
}


def _under_1000(number: int) -> str:
    """Render 1..999 as Arabic words."""
    if number <= 0:
        return ""

    parts: list[str] = []
    hundreds, rest = divmod(number, 100)

    if hundreds:
        parts.append(HUNDREDS[hundreds])

    if rest:
        if rest < 10:
            parts.append(ONES[rest])
        elif rest < 20:
            parts.append(TEENS[rest - 10])
        else:
            tens, ones = divmod(rest, 10)
            if ones:
                parts.append(ONES[ones] + " و" + TENS[tens])
            else:
                parts.append(TENS[tens])

    return " و".join(parts)


def _scale_word(count: int, forms: tuple[str, str, str]) -> str:
    """Pick the singular, dual or plural form for a scale word."""
    singular, dual, plural = forms
    if count == 1:
        return singular
    if count == 2:
        return dual
    if 3 <= count <= 10:
        return plural
    return singular


def number_to_arabic_words(number: int) -> str:
    """Render a non-negative integer in Arabic words."""
    if number < 0:
        raise ValueError("number must be zero or positive")
    if number == 0:
        return "صفر"
    if number > 999_999_999_999:
        raise ValueError("number is too large for this implementation")

    chunks: list[str] = []
    remainder = number

    for value, forms in SCALES:
        count, remainder = divmod(remainder, value)
        if not count:
            continue
        if count == 1:
            chunks.append(forms[0])
        elif count == 2:
            chunks.append(forms[1])
        else:
            # "three thousand" -> "ثلاثة آلاف", but "three million" -> "ثلاثة ملايين"
            chunks.append(f"{_under_1000(count)} {_scale_word(count, forms)}")

    if remainder:
        chunks.append(_under_1000(remainder))

    return " و".join(chunk for chunk in chunks if chunk)


def _currency_words(amount: int, currency: str, forms: tuple[str, str, str]) -> str:
    singular, dual, plural = forms
    if amount == 1:
        return singular
    if amount == 2:
        return dual
    if 3 <= amount % 100 <= 10:
        return plural
    return singular


def tafqeet(amount: float | int, currency: str = "EGP", *, prefix: bool = True, suffix: bool = True) -> str:
    """Render a money amount in Arabic words.

    >>> tafqeet(3500, "EGP")
    'فقط ثلاثة آلاف وخمسمائة جنيه مصري لا غير'
    >>> tafqeet(1.25, "EGP", prefix=False, suffix=False)
    'واحد جنيه مصري وخمسة وعشرون قرش'
    """
    currency = currency.upper()
    if currency not in CURRENCIES:
        raise ValueError(f"unsupported currency: {currency}")

    whole_forms = CURRENCIES[currency][:3]
    fraction_forms = CURRENCIES[currency][3:]

    # Round to two decimals the way an invoice would.
    total = int(round(float(amount) * 100))
    whole, fraction = divmod(abs(total), 100)

    def _amount_words(value: int, forms: tuple[str, str, str]) -> str:
        # Arabic drops the numeral for one and two: "جنيهان" not "اثنان جنيهان".
        if value == 1:
            return _currency_words(value, currency, forms)
        if value == 2:
            return _currency_words(value, currency, forms)
        return f"{number_to_arabic_words(value)} {_currency_words(value, currency, forms)}"

    if whole:
        words = _amount_words(whole, whole_forms)
    elif fraction:
        words = ""  # 0.50 is "خمسون قرشاً", not "صفر جنيه وخمسون قرشاً"
    else:
        words = f"صفر {whole_forms[0]}"

    if fraction:
        fraction_words = _amount_words(fraction, fraction_forms)
        words = f"{words} و{fraction_words}" if words else fraction_words

    if total < 0:
        words = "سالب " + words

    if prefix:
        words = "فقط " + words
    if suffix:
        words = words + " لا غير"

    return words

import pytest

from frappe_arabic_tools import tafqeet, number_to_arabic_words, arabic_date


@pytest.mark.parametrize(
    "number,expected",
    [
        (0, "صفر"),
        (1, "واحد"),
        (2, "اثنان"),
        (11, "أحد عشر"),
        (21, "واحد وعشرون"),
        (100, "مائة"),
        (999, "تسعمائة وتسعة وتسعون"),
        (1000, "ألف"),
        (2000, "ألفان"),
        (3000, "ثلاثة آلاف"),
        (1000000, "مليون"),
        (2000000, "مليونان"),
        (3500, "ثلاثة آلاف وخمسمائة"),
    ],
)
def test_number_to_arabic_words(number, expected):
    assert number_to_arabic_words(number) == expected


def test_negative_numbers_are_rejected():
    with pytest.raises(ValueError):
        number_to_arabic_words(-1)


def test_numbers_above_the_supported_range_are_rejected():
    with pytest.raises(ValueError):
        number_to_arabic_words(10**13)


@pytest.mark.parametrize(
    "amount,expected",
    [
        (3500, "فقط ثلاثة آلاف وخمسمائة جنيه مصري لا غير"),
        (1, "فقط جنيه مصري لا غير"),
        (2, "فقط جنيهان مصريان لا غير"),
        (0.5, "فقط خمسون قرش لا غير"),
        (1234.75, "فقط ألف ومائتان وأربعة وثلاثون جنيه مصري وخمسة وسبعون قرش لا غير"),
    ],
)
def test_tafqeet_egp(amount, expected):
    assert tafqeet(amount, "EGP") == expected


def test_tafqeet_other_currencies():
    assert tafqeet(500, "SAR") == "فقط خمسمائة ريال سعودي لا غير"
    assert tafqeet(1200, "USD", prefix=False, suffix=False) == "ألف ومائتان دولار أمريكي"


def test_tafqeet_rejects_unknown_currency():
    with pytest.raises(ValueError):
        tafqeet(10, "XYZ")


def test_arabic_date():
    assert arabic_date("2027-01-01") == "1 يناير 2027"
    assert arabic_date("2027-01-01", with_weekday=True) == "الجمعة 1 يناير 2027"

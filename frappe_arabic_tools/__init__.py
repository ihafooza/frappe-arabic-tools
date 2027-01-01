"""Arabic helpers for Frappe and ERPNext: tafqeet, dates, print formats."""

from .tafqeet import tafqeet, number_to_arabic_words
from .dates import arabic_date, ARABIC_MONTHS

__all__ = ["tafqeet", "number_to_arabic_words", "arabic_date", "ARABIC_MONTHS"]
__version__ = "0.1.0"

# frappe-arabic-tools

Arabic helpers for Frappe and ERPNext that most Arabic-speaking implementations end up writing from scratch: **tafqeet** (an amount written out in words, as Egyptian and Gulf invoices require), Arabic date formatting, and an RTL invoice print format.

Pure Python. No dependencies. Works inside a Frappe app or standalone.

```
فقط ثلاثة آلاف وخمسمائة جنيه مصري لا غير
```

## Why this exists

ERPNext ships with English number-to-words. Arabic invoices — especially tax invoices in Egypt and Saudi Arabia — are expected to carry the total written out in words, and the grammar is not a straight translation:

- Numbers 1 and 2 drop the numeral: **جنيه مصري**, **جنيهان مصريان** — not "واحد جنيه".
- 3 to 10 take the plural: **ثلاثة جنيهات مصرية**.
- 11 and above take the singular again: **أحد عشر جنيهاً مصرياً**.
- Thousands and millions have their own dual and plural forms: **ألف / ألفان / آلاف**, **مليون / مليونان / ملايين**.
- The fraction has its own name per currency: **قرش** for EGP, **هللة** for SAR, **فلس** for AED.

Getting this wrong on an invoice is the kind of thing a customer notices immediately.

## Install

```bash
pip install git+https://github.com/ihafooza/frappe-arabic-tools.git
```

Or drop the `frappe_arabic_tools` folder into your app.

## Use it

```python
from frappe_arabic_tools import tafqeet, number_to_arabic_words, arabic_date

tafqeet(3500, "EGP")
# 'فقط ثلاثة آلاف وخمسمائة جنيه مصري لا غير'

tafqeet(1234.75, "EGP")
# 'فقط ألف ومائتان وأربعة وثلاثون جنيه مصري وخمسة وسبعون قرش لا غير'

tafqeet(500, "SAR")
# 'فقط خمسمائة ريال سعودي لا غير'

tafqeet(1200, "USD", prefix=False, suffix=False)
# 'ألف ومائتان دولار أمريكي'

number_to_arabic_words(1234567)
# 'مليون ومائتان وأربعة وثلاثون ألف وخمسمائة وسبعة وستون'

arabic_date("2027-01-01", with_weekday=True)
# 'الجمعة 1 يناير 2027'
```

Supported currencies: `EGP`, `SAR`, `AED`, `USD`, `EUR`. Adding one is a single line in `CURRENCIES`.

### Inside Frappe

Register the helper as a Jinja method in your app's `hooks.py`:

```python
jenv = {
    "methods": [
        "frappe_arabic_tools.tafqeet",
        "frappe_arabic_tools.arabic_date",
    ]
}
```

Then use it directly in any print format:

```jinja
<p class="words">{{ tafqeet(doc.grand_total, doc.currency) }}</p>
```

## The RTL invoice print format

[`print_format/sales_invoice_rtl.html`](print_format/sales_invoice_rtl.html) is a complete Frappe print format for Sales Invoice: right-to-left layout, a red rule under the header, a clean item table, totals aligned left, the amount in words in a highlighted band, and print-specific font sizing.

To use it: **Print Format → New → HTML**, paste the file, set it as the default for Sales Invoice.

It reads the company name, tax ID and phone from the Company record, so it works across companies without editing the template.

## Tests

```bash
pip install pytest
pytest -q
```

23 tests cover the grammar cases that break in practice: the dual forms, 11 to 99, hundreds, scale words, zero, fractions, negative amounts, and the currency names.

## Design notes

- **Integer maths, not floats.** The amount is multiplied by 100 and rounded once, then split into whole and fraction. No accumulating float error.
- **Explicit grammar tables.** The forms are data (`ONES`, `TEENS`, `TENS`, `HUNDREDS`, `SCALES`), not branches, so a correction is a one-line change.
- **Fails loudly.** An unknown currency or an out-of-range number raises rather than returning something plausible and wrong.

## License

MIT

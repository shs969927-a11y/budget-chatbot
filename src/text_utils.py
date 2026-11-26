"""Small text helpers: language detection and number normalisation."""
import re

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
ARABIC_CHARS = re.compile(r"[؀-ۿ]")


def detect_language(text: str, default: str = "ar") -> str:
    """Return 'ar' if the message is mostly Arabic, 'en' if mostly Latin letters."""
    arabic = len(ARABIC_CHARS.findall(text or ""))
    latin = len(re.findall(r"[A-Za-z]", text or ""))
    if arabic == 0 and latin == 0:
        return default
    return "ar" if arabic >= latin else "en"


def normalize_digits(text: str) -> str:
    text = (text or "").translate(ARABIC_DIGITS)
    text = text.replace("٫", ".").replace("٬", ",")
    return text


def to_number(value):
    """Convert LLM output (number or string such as '12,000' / '12k') into float, else None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = normalize_digits(str(value)).strip().lower().replace(",", "")
    mult = 1
    if text.endswith("k"):
        mult, text = 1000, text[:-1]
    match = re.search(r"-?\d+(\.\d+)?", text)
    if not match:
        return None
    return float(match.group()) * mult


def fmt_money(amount: float, currency: str = "SAR") -> str:
    if amount is None:
        return "-"
    if abs(amount - round(amount)) < 0.005:
        return f"{amount:,.0f} {currency}"
    return f"{amount:,.2f} {currency}"

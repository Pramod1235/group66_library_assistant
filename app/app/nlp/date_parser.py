"""Date parsing helpers using only the Python standard library."""
import re
import calendar
from datetime import date, timedelta

MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if name}
MONTHS.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if name})

def _valid(y, m, d):
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None

def parse_date_tokens(message, today=None):
    """Extract dates from ISO, '20 December 2026', today/tomorrow and weekdays.

    Returns a list of ISO date strings in the order mentioned.
    Ambiguous dates such as '03/04' are intentionally not guessed.
    """
    today = today or date.today()
    text = message.lower()
    found = []

    for m in re.finditer(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", text):
        # Preserve ISO-shaped invalid dates so the business layer can return
        # its explicit validation error rather than treating them as missing.
        value = _valid(*map(int, m.groups()))
        found.append((m.start(), value or m.group(0)))

    # 20 December 2026 / December 20, 2026 / 20 Dec
    month_names = "|".join(sorted(MONTHS, key=len, reverse=True))
    patterns = [
        rf"\b(\d{{1,2}})\s+({month_names})(?:\s+(\d{{4}}))?\b",
        rf"\b({month_names})\s+(\d{{1,2}})(?:,?\s+(\d{{4}}))?\b",
    ]
    for idx, pattern in enumerate(patterns):
        for m in re.finditer(pattern, text):
            if idx == 0:
                day, month_name, year = m.groups()
            else:
                month_name, day, year = m.groups()
            month = MONTHS[month_name]
            year = int(year) if year else today.year
            value = _valid(year, month, int(day))
            if value:
                found.append((m.start(), value))

    relative = {
        "today": today,
        "tomorrow": today + timedelta(days=1),
        "day after tomorrow": today + timedelta(days=2),
    }
    for phrase, value in relative.items():
        for m in re.finditer(rf"\b{re.escape(phrase)}\b", text):
            found.append((m.start(), value.isoformat()))

    weekdays = {name.lower(): i for i, name in enumerate(calendar.day_name)}
    for name, weekday in weekdays.items():
        for m in re.finditer(rf"\b(?:next\s+)?{name}\b", text):
            delta = (weekday - today.weekday()) % 7
            if delta == 0 or re.search(r"\bnext\s+", text[max(0, m.start()-5):m.start()]):
                delta = delta or 7
            found.append((m.start(), (today + timedelta(days=delta)).isoformat()))

    # Deduplicate dates while preserving the earliest textual occurrence.
    result, seen = [], set()
    for _, value in sorted(found):
        if value not in seen:
            result.append(value)
            seen.add(value)
    return result

def parse_duration(message):
    text = message.lower()
    patterns = [
        r"\bfor\s+(\d+)\s+days?\b",
        r"\b(\d+)\s+days?\b",
        r"\bfor\s+(one|two|three|four|five|six|seven)\s+days?\b",
    ]
    words = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7}
    for pattern in patterns:
        m = re.search(pattern, text)
        if m:
            raw = m.group(1)
            return words.get(raw, int(raw) if raw.isdigit() else None)
    return None

def extract_dates(message, today=None):
    """Return {'start': ..., 'end': ...} when the message provides dates."""
    dates = parse_date_tokens(message, today)
    if not dates:
        return {}
    text = message.lower()
    if len(dates) >= 2:
        return {"start": dates[0], "end": dates[1]}
    value = dates[0]
    if re.search(r"\b(end|until|till|through)\b", text):
        return {"end": value}
    if re.search(r"\b(start|from|begin(?:ning)?)\b", text):
        return {"start": value}
    return {"date": value}

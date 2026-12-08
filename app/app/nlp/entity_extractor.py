"""Entity extraction for equipment copies, members, dates and conditions."""
import re
from .date_parser import extract_dates, parse_duration

COPY_RE = re.compile(r"\b([PCRDS]\d{2}-\d+)\b", re.I)
MEMBER_RE = re.compile(r"\b(M\d{3})\b", re.I)
RESERVATION_RE = re.compile(r"\b(?:reservation|booking)\s*(?:id\s*)?#?\s*(\d+)\b", re.I)
CONDITION_RE = re.compile(r"\b(good|damaged|under\s+repair)\b", re.I)

def extract_entities(message, equipment_names=None, today=None):
    """Extract only entities supported by explicit text; never invent IDs."""
    if not isinstance(message, str):
        return {}
    result = {}
    m = COPY_RE.search(message)
    if m:
        result["copy_id"] = m.group(1).upper()
    m = MEMBER_RE.search(message)
    if m:
        result["member_id"] = m.group(1).upper()
    m = RESERVATION_RE.search(message)
    if m:
        result["reservation_id"] = int(m.group(1))
    m = CONDITION_RE.search(message)
    if m:
        value = re.sub(r"\s+", " ", m.group(1).title())
        result["condition"] = "Under repair" if value == "Under Repair" else value
    duration = parse_duration(message)
    if duration is not None:
        result["days"] = duration
    result.update(extract_dates(message, today))
    if equipment_names:
        lower = message.lower()
        matches = [name for name in equipment_names if re.search(
            rf"\b{re.escape(name.lower())}\b", lower)]
        if matches:
            result["equipment_name"] = max(matches, key=len)
    return result

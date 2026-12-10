"""Copy and member descriptions used while clarifying requests."""

from ..database import connect
from ..nlp.parser import COPY_PATTERN


def _name_for_copy(path, copy_id):
    prefix = copy_id.split("-", 1)[0] + "-%"
    with connect(path) as db:
        row = db.execute("""
            SELECT e.name FROM copies c
            JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.copy_id LIKE ? LIMIT 1
        """, (prefix,)).fetchone()
    return row["name"] if row else None

def _copy_question(path, equipment_name=None, exclude_id=None):
    with connect(path) as db:
        rows = db.execute("""
            SELECT c.copy_id, e.name FROM copies c
            JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.condition = 'Good' AND (? IS NULL OR e.name = ?)
              AND c.copy_id != ?
            ORDER BY c.copy_id
        """, (equipment_name, equipment_name, exclude_id or "")).fetchall()
    choices = ", ".join(f"{row['copy_id']} ({row['name']})" for row in rows)
    if not choices:
        return "No good-condition copies are listed."
    example = rows[0]["copy_id"]
    prefix, number = example.rsplit("-", 1)
    return (f"Which copy ID? {equipment_name or 'Good'} copy IDs: {choices}. "
            f"For example, {example} and {prefix}-{int(number):02d} mean the same copy.")

def _copy_details(path, message, today):
    match = COPY_PATTERN.search(message)
    copy_id = f"{match.group(1).upper()}-{int(match.group(2))}"
    with connect(path) as db:
        row = db.execute("""
            SELECT e.name, e.description, c.condition,
                   EXISTS(SELECT 1 FROM loans l WHERE l.copy_id = c.copy_id
                          AND l.returned_date IS NULL) AS on_loan,
                   EXISTS(SELECT 1 FROM reservations r WHERE r.copy_id = c.copy_id
                          AND r.status = 'active' AND r.start_date <= ?
                          AND r.end_date >= ?) AS reserved_today
            FROM copies c JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.copy_id = ?
        """, (today.isoformat(), today.isoformat(), copy_id)).fetchone()
    if row is None:
        return f"I couldn't find {copy_id}. " + _copy_question(path)
    if row["condition"] != "Good":
        status = "not available for lending"
    elif row["on_loan"]:
        status = "currently on loan"
    elif row["reserved_today"]:
        status = "reserved today"
    else:
        status = "available today"
    return (f"{copy_id} is a {row['name']} ({row['description']}). "
            f"Condition: {row['condition']}. Status: {status}.")

def _member_question(path):
    with connect(path) as db:
        rows = db.execute("SELECT member_id FROM members ORDER BY member_id").fetchall()
    choices = ", ".join(row["member_id"] for row in rows)
    return (f"What is the member ID? Known IDs: {choices}. "
            "For example, M1 and M001 mean the same member.") if choices else "No members are registered yet."

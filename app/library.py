"""Database rules for lending, reservations and inventory."""

from datetime import date, timedelta

from .database import DEFAULT_DB, connect, initialize


class LibraryError(ValueError):
    pass


def _date(value):
    try:
        return value if isinstance(value, date) else date.fromisoformat(value)
    except (TypeError, ValueError):
        raise LibraryError("Use a valid date in YYYY-MM-DD format.") from None


def _copy_and_member(db, copy_id, member_id):
    copy = db.execute(
        "SELECT copy_id, condition FROM copies WHERE copy_id = ?", (copy_id,)
    ).fetchone()
    if copy is None:
        raise LibraryError(f"Copy {copy_id} does not exist.")
    if db.execute(
        "SELECT 1 FROM members WHERE member_id = ?", (member_id,)
    ).fetchone() is None:
        raise LibraryError(f"Member {member_id} does not exist.")
    return copy


def list_inventory(path=DEFAULT_DB, start=None, end=None):
    """Retrieve equipment inventory and availability.

    Calculates:
        - Total physical copies per equipment category.
        - Available copies for the requested date range.
        - Equipment unavailable due to active loans.
        - Equipment unavailable due to active reservations.
        - Equipment excluded due to physical condition.

    Args:
        path: Database location.
        start: Requested availability start date.
        end: Requested availability end date.

    Returns:
        Dictionary containing equipment totals and availability.
    """
    start = _date(start or date.today())
    end = _date(end or start)
    if end < start:
        raise LibraryError("End date must be on or after start date.")
    initialize(path)
    with connect(path) as db:
        rows = db.execute("""
            SELECT e.equipment_id, e.name, c.copy_id, c.condition,
                   EXISTS(SELECT 1 FROM loans l WHERE l.copy_id = c.copy_id
                          AND l.returned_date IS NULL) AS on_loan,
                   EXISTS(SELECT 1 FROM reservations r
                          WHERE r.copy_id = c.copy_id AND r.status = 'active'
                            AND r.start_date <= ? AND r.end_date >= ?) AS reserved
            FROM equipment e LEFT JOIN copies c ON c.equipment_id = e.equipment_id
            ORDER BY e.equipment_id, c.copy_id
        """, (end.isoformat(), start.isoformat())).fetchall()
    result = {}
    for row in rows:
        item = result.setdefault(row["name"], {"total": 0, "available": 0})
        if row["copy_id"] is not None:
            item["total"] += 1
            if row["condition"] == "Good" and not row["on_loan"] and not row["reserved"]:
                item["available"] += 1
    return result


def reserve(copy_id, member_id, start, end, path=DEFAULT_DB, today=None):
    """Create an equipment reservation.

    Validates:
        - Reservation start and end dates.
        - Equipment copy and member existence.
        - Equipment physical condition.
        - Existing active loans.
        - Overlapping reservations.

    Uses an immediate database transaction to protect
    the reservation validation and insertion operation.

    Returns:
        Newly generated reservation ID.
    """
    start, end = _date(start), _date(end)
    today = _date(today or date.today())
    if start < today:
        raise LibraryError("Reservation start date cannot be in the past.")
    if end < start:
        raise LibraryError("End date must be on or after start date.")
    initialize(path)
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        copy = _copy_and_member(db, copy_id, member_id)
        if copy["condition"] != "Good":
            raise LibraryError(
                f"{copy_id} is {copy['condition'].lower()} and cannot be reserved."
            )
        if db.execute(
            "SELECT 1 FROM loans WHERE copy_id = ? AND returned_date IS NULL", (copy_id,)
        ).fetchone():
            raise LibraryError(
                f"{copy_id} is on loan; its return date is uncertain."
            )
        if db.execute("""
            SELECT 1 FROM reservations WHERE copy_id = ? AND status = 'active'
                AND start_date <= ? AND end_date >= ?
        """, (copy_id, end.isoformat(), start.isoformat())).fetchone():
            raise LibraryError(
                f"{copy_id} already has a reservation in that period."
            )
        cur = db.execute("""
            INSERT INTO reservations (copy_id, member_id, start_date, end_date)
            VALUES (?, ?, ?, ?)
        """, (copy_id, member_id, start.isoformat(), end.isoformat()))
        return cur.lastrowid


def lend(copy_id, member_id, days=7, path=DEFAULT_DB, today=None):
    """Process an equipment checkout request.

    Validates:
        - Equipment copy and member existence.
        - Loan duration between 1 and 30 days.
        - Equipment physical condition.
        - Existing active loans.
        - Conflicting reservations.

    Creates a loan record and calculates its due date.

    Returns:
        Dictionary containing loan ID and due date.
    """
    today = _date(today or date.today())
    try:
        days = int(days)
    except (TypeError, ValueError):
        raise LibraryError("Loan length must be a whole number of days.") from None
    if not 1 <= days <= 30:
        raise LibraryError("Loan length must be between 1 and 30 days.")
    due = today + timedelta(days=days)
    initialize(path)
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        copy = _copy_and_member(db, copy_id, member_id)
        if copy["condition"] != "Good":
            raise LibraryError(
                f"{copy_id} is {copy['condition'].lower()} and cannot be lent."
            )
        if db.execute(
            "SELECT 1 FROM loans WHERE copy_id = ? AND returned_date IS NULL", (copy_id,)
        ).fetchone():
            raise LibraryError(f"{copy_id} is already on loan.")
        bookings = db.execute("""
            SELECT reservation_id, member_id, start_date, end_date
            FROM reservations WHERE copy_id = ? AND status = 'active'
              AND start_date <= ? AND end_date >= ?
        """, (copy_id, due.isoformat(), today.isoformat())).fetchall()
        own_booking = None
        for booking in bookings:
            if (booking["member_id"] == member_id
                    and booking["start_date"] <= today.isoformat()
                    and booking["end_date"] >= due.isoformat()):
                own_booking = booking["reservation_id"]
            else:
                raise LibraryError(f"{copy_id} has a conflicting reservation.")
        cur = db.execute("""
            INSERT INTO loans (copy_id, member_id, checkout_date, due_date)
            VALUES (?, ?, ?, ?)
        """, (copy_id, member_id, today.isoformat(), due.isoformat()))
        if own_booking is not None:
            db.execute(
                "UPDATE reservations SET status = 'fulfilled' WHERE reservation_id = ?",
                (own_booking,),
            )
        return {"loan_id": cur.lastrowid, "due_date": due.isoformat()}


def return_copy(copy_id, condition, path=DEFAULT_DB, today=None):
    """Process an equipment return.

    Records the return date and physical condition.
    Updates the corresponding equipment copy condition.

    Supported conditions:
        Good, Damaged and Under Repair.

    Returns:
        Dictionary containing loan ID and return condition.
    """
    today = _date(today or date.today())
    condition = condition.strip().title() if isinstance(condition, str) else ""
    if condition not in {"Good", "Damaged", "Under Repair"}:
        raise LibraryError("Condition must be Good, Damaged or Under repair.")
    if condition == "Under Repair":
        condition = "Under repair"
    initialize(path)
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        loan = db.execute("""
            SELECT loan_id FROM loans WHERE copy_id = ? AND returned_date IS NULL
        """, (copy_id,)).fetchone()
        if loan is None:
            raise LibraryError(f"No active loan exists for {copy_id}.")
        db.execute("""
            UPDATE loans SET returned_date = ?, return_condition = ? WHERE loan_id = ?
        """, (today.isoformat(), condition, loan["loan_id"]))
        db.execute("UPDATE copies SET condition = ? WHERE copy_id = ?", (condition, copy_id))
        return {"loan_id": loan["loan_id"], "condition": condition}


def overdue(path=DEFAULT_DB, today=None):
    today = _date(today or date.today())
    initialize(path)
    with connect(path) as db:
        return [dict(row) for row in db.execute("""
            SELECT loan_id, copy_id, member_id, due_date
            FROM loans WHERE returned_date IS NULL AND due_date < ?
            ORDER BY due_date, copy_id
        """, (today.isoformat(),)).fetchall()]


def cancel_reservation(reservation_id, path=DEFAULT_DB):
    """Cancel an active equipment reservation.

    Updates the reservation status to cancelled.
    Retains the reservation record for historical tracking.

    Args:
        reservation_id: Reservation identifier.
        path: Database location.
    """
    initialize(path)
    with connect(path) as db:
        cur = db.execute("""
            UPDATE reservations SET status = 'cancelled'
            WHERE reservation_id = ? AND status = 'active'
        """, (reservation_id,))
        if cur.rowcount == 0:
            raise LibraryError("No active reservation has that ID.")

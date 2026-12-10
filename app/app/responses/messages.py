"""Text for common conversational responses."""


def database_unavailable():
    return ("Database unavailable. The action could not be confirmed; "
            "check the record before retrying because it may have committed.")


def greeting():
    return "Hello! I can help with equipment, lending, returns, and reservations. What would you like to do?"


def help_message():
    return ("I can check inventory, reserve a copy, lend a copy, record a return, "
            "or list overdue loans. Please tell me which action you need.")


def inventory(name, items, start, end):
    if name:
        item = items[name]
        return (f"{name}: {item['available']} available out of "
                f"{item['total']} total for {start} to {end}.")
    return "; ".join(
        f"{item_name}: {counts['available']}/{counts['total']} available"
        for item_name, counts in items.items()
    ) or "No equipment has been added yet."


def overdue(loans):
    return "No overdue loans." if not loans else "; ".join(
        f"{row['copy_id']} lent to {row['member_id']}, due {row['due_date']}"
        for row in loans
    )


def reservation(reservation_id, slots):
    return (f"Reservation {reservation_id} confirmed: {slots['copy_id']} "
            f"for {slots['member_id']} from {slots['start']} to {slots['end']}.")


def loan(loan_result, slots):
    return (f"Loan {loan_result['loan_id']} recorded: {slots['copy_id']} lent to "
            f"{slots['member_id']}. Due {loan_result['due_date']}.")


def returned(result, slots):
    return f"Return recorded for {slots['copy_id']}. Condition: {result['condition']}."


def cancelled(reservation_id):
    return f"Reservation {reservation_id} cancelled."

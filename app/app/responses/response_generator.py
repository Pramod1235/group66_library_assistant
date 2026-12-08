"""Consistent response templates for the community library assistant."""

def clarification(question):
    return question

def help_message():
    return ("I can help you check equipment availability, reserve a copy, "
            "borrow/lend equipment, record a return, cancel a reservation, "
            "or list overdue loans. Example: 'Reserve P01-1 for M001 from "
            "2026-12-20 to 2026-12-22'.")

def greeting():
    return "Hello! I can help with library equipment, reservations, lending and returns. What would you like to do?"

def unknown():
    return ("I couldn't identify that request. You can ask me to check availability, "
            "reserve, borrow, return equipment, cancel a reservation, or show overdue loans.")

def success(intent, result, slots):
    if intent == "reserve":
        return (f"Reservation {result} confirmed: {slots['copy_id']} for "
                f"{slots['member_id']} from {slots['start']} to {slots['end']}.")
    if intent == "lend":
        return (f"Loan {result['loan_id']} recorded: {slots['copy_id']} lent to "
                f"{slots['member_id']}. Due {result['due_date']}.")
    if intent == "return":
        return (f"Return recorded for {slots['copy_id']}. "
                f"Condition: {result['condition']}.")
    if intent == "cancel_reservation":
        return f"Reservation {slots['reservation_id']} cancelled."
    return str(result)

def inventory(items, start, end, requested_name=None):
    if requested_name and requested_name in items:
        item = items[requested_name]
        return (f"{requested_name}: {item['available']} available out of {item['total']} "
                f"for {start} to {end}.")
    if not items:
        return "No equipment has been added yet."
    return "; ".join(
        f"{name}: {counts['available']}/{counts['total']} available"
        for name, counts in items.items()
    )

def overdue(loans):
    if not loans:
        return "No overdue loans."
    return "; ".join(
        f"{row['copy_id']} lent to {row['member_id']}, due {row['due_date']}"
        for row in loans
    )

def failure(error):
    return f"Could not complete the request: {error}"

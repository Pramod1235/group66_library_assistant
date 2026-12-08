# Design and technical decisions

## Problem and boundary

Community-library staff need to know which physical equipment copies can be
lent, reserve them for specific dates, record returns, and spot overdue or
damaged items. The system stores fictional member IDs and equipment records.
It performs no external notification, payment, identity check, or physical
handover. A response that says an operation completed means a SQLite transaction
committed; no real-world handover is implied.

## Components

```mermaid
flowchart LR
    U[Staff user] --> I[CLI or FastAPI]
    I --> C[Conversation parser and session state]
    C --> L[Library rules]
    L --> D[(SQLite)]
    C --> I
```

The user request enters `conversation.reply`. The parser identifies one of the
supported intents and extracts copy ID, member ID, dates, duration or condition.
If information is missing, it stores the pending intent and slots in
`conversation_sessions` and asks a focused question. When all fields are present,
it calls a rule function in `library.py`. The rule function validates records,
checks conflicts, changes SQLite state, and returns a result. The reply is based
on the result or a caught validation error.

## Data model

```mermaid
erDiagram
    EQUIPMENT ||--o{ COPIES : has
    COPIES ||--o{ LOANS : has
    COPIES ||--o{ RESERVATIONS : has
    MEMBERS ||--o{ LOANS : borrows
    MEMBERS ||--o{ RESERVATIONS : books
```

`equipment` stores item types; `copies` stores each physical unit and its latest
condition. Total quantity is the count of copy rows, so a separate inventory
quantity cannot become stale. `loans` retains checkout, due, return and return
condition history. `reservations` retains date ranges and status. The session
table stores only the pending conversation fields, not a full chat transcript.

## Main rules

| Action | Checks and result |
| --- | --- |
| Reserve | Copy and member exist; copy condition is Good; no open loan or overlapping active reservation; start date is not past. |
| Lend | Copy and member exist; copy condition is Good; no other open loan; no conflicting reservation during the loan period. |
| Return | Open loan exists; record return date and condition together; a damaged copy becomes unavailable. |
| Inventory | Count copies by type; available copies are Good, without an open loan or an active reservation overlapping the requested dates. |
| Overdue | Open loan with due date earlier than the current date. |

Reservation and loan changes use `BEGIN IMMEDIATE` so two writers cannot both
pass a conflict check and then book the same copy. A partial unique index also
prevents more than one open loan per copy. Dates are inclusive, so a reservation
ending on a date conflicts with another beginning on that same date.

## Technology decision

| Choice | Reason | Tradeoff |
| --- | --- | --- |
| SQLite | Simple, local, transactional and reproducible for a small team demo | Not designed for a large multi-site deployment |
| Rule-based intent parser | Transparent, deterministic and easy to test | Understands a limited set of phrasing |
| Persisted slot state | Supports multi-turn clarification without a separate server | Stores only one pending request per session |
| CLI plus FastAPI | CLI runs with no external package; HTTP endpoint supports integration | FastAPI needs packages installed in the target environment |

## Known limitations and Phase II direction

An open loan blocks new reservations until the item is returned, even if its due
date is earlier than a proposed reservation. This is conservative because actual
returns can be late. The prototype does not authenticate users, send notices,
support concurrent staff roles, or interpret unrestricted natural language.
Phase II can add more flexible conversational reservation handling, usage
analytics, retrieval over maintenance history, and notification tools, with
approval controls for any external action.

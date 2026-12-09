# Community Library Equipment Assistant (Group 66)

A small conversational application for lending shared library equipment. It keeps
individual copy records, blocks conflicting loans and reservations, records return
condition, and reports overdue loans. The included data is fictional.

## What works

- Inventory counts by equipment type and date range
- Reservations for a specific copy with overlap checks
- Loans for 1-30 days, with one open loan per copy
- Returns with condition updates; damaged items cannot be lent again
- Overdue-loan lookup
- Multi-turn requests that retain the copy, member, and dates until complete
- Clear failure replies for invalid IDs, conflicts, dates, and database errors

The conversational layer uses explicit intent patterns and slot filling. It does
not call an LLM or an external service. The rules and limitations are described
in [docs/design.md](docs/design.md).

## Requirements and setup

Python 3.10 or newer is required. The command-line interface and tests use only
the standard library. Run all commands from this directory.

```bash
python3 -m app.cli
```

The CLI initializes `community_lib.db` and adds five equipment types, two copies
per type, and two fictional members (`M001`, `M002`). This seed can be run again
without duplicating records. The generated database is ignored by Git.

### Jupyter notebook

Open `Group_66_Community_Library_Assistant.ipynb` in Jupyter and run its cells
from top to bottom. The notebook is self-contained and uses only Python's
standard library. It creates `community_lib_notebook.db` in Jupyter's current
working directory. The examples use a separate temporary database so they do
not change the notebook application data.

Example requests:

```text
How many projectors are available?
What is C01-01?
Reserve P01-1 for M001 from 2027-01-20 to 2027-01-22
Lend C01-1 to M001 for 7 days
Return C01-1 damaged
Show overdue loans
Cancel reservation 1
```

Use dates in the future for live reservations. To reset an unfinished request,
type `reset`. To exit the CLI, type `quit`. Asking what a copy ID means shows
its equipment type and condition without selecting it for a pending loan.

### Optional FastAPI interface

Install the dependencies and start the server:

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload
```

Send a chat request to `POST /chat`:

```json
{"session_id":"demo-1","message":"How many projectors are available?"}
```

The reply is a JSON object with a `reply` field. `GET /inventory` accepts optional
`start` and `end` query parameters in `YYYY-MM-DD` format. FastAPI also exposes
interactive API documentation at `/docs`.

## Tests and reproducible demonstration

```bash
python3 -m unittest discover -s tests -v
python3 -m app.demo
```

`app.demo` uses a fresh temporary database and a fixed clock of January 2026,
so its output is repeatable. The actual local run is saved in
`evidence/phase1_transcripts.txt`. The automated tests use isolated temporary
databases and do not alter the live demo database.

## Project files

| Path | Responsibility |
| --- | --- |
| `app/database.py` | Schema, connections, fictional seed data |
| `app/library.py` | Inventory, loan, return, reservation and overdue rules |
| `app/conversation.py` | Intent recognition, slot filling and session state |
| `app/cli.py` | Local interactive interface |
| `app/main.py` | Optional FastAPI interface |
| `app/demo.py` | Reproducible scenario transcripts |
| `tests/` | Functional and negative tests |
| `docs/` | Design and report draft |

## Before academic submission

The team must review and understand the code, run it in BITS Prayogshala, capture
real screenshots, record each member's own technical contribution and commits,
obtain faculty approval where required, and add the GitHub and Microsoft Stream
links. Do not use the sample names as real member identities. See the report
draft and `CONTRIBUTIONS.md` for the remaining evidence fields.

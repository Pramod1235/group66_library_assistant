# Community Library Equipment Assistant (Group 66)

A small conversational application for lending shared library equipment. It keeps
individual copy records, blocks conflicting loans and reservations, records return
condition, and reports overdue loans. The included data is fictional.

## Project purpose

This Phase I prototype helps community-library lending-desk staff manage individual
physical equipment copies. Staff can check availability, reserve a copy, record a
loan or return, and identify overdue items through a conversational CLI. It aims
to prevent double booking and keep damaged equipment unavailable. All member and
equipment records are fictional; confirmations describe database changes, not a
physical handover.

## Phase I project status

The package is consolidated into one `app/` directory. The CLI and business rules are implemented, and the report records **19 local tests passed with no skips**. Prayogshala test/scripted-demo and interactive CLI screenshots are included for Members 1, 2, and 4; Member 3 remains a placeholder. The supplied Prayogshala captures are separate from the local no-skip result.

The project remains a submission draft. Remaining work includes Member 3's evidence, a no-skip Prayogshala suite run, refreshed saved test output, the verified recording link and playback-access check, faculty approval evidence, declarations/signatures, the final PDF, and the `assignment-1` tag. The tag is not currently visible locally, and `STREAM_LINK.txt` remains a placeholder. See the [Phase I report](docs/phase1_report.md) for the detailed readiness audit.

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

## Architecture

Requests pass through one shared application package:

```mermaid
flowchart LR
    User[Library staff] --> CLI[app/cli.py]
    CLI --> Conversation[app/conversation.py]
    Conversation --> Parser[app/nlp/parser.py]
    Conversation <--> State[app/dialogue/state.py]
    Conversation --> Catalog[app/dialogue/catalog.py]
    Conversation --> Rules[app/library.py]
    Rules <--> DB[(SQLite: community_lib.db)]
    State <--> DB
    Catalog --> DB
    Conversation --> Messages[app/responses/messages.py]
    Messages --> CLI
```

`conversation.reply()` identifies the intent using the parser, merges extracted
fields with saved session slots, and asks for missing information. Once the
request is complete, library rules validate it and execute the database operation.
The coordinator formats the result or a failure reply and clears completed state.
Valid fields remain available when a request needs correction.

`app/database.py` defines the schema, connection/transaction handling, and seed
data. SQLite stores equipment types, physical copies, members, loans,
reservations, and conversation sessions. Foreign keys, a unique index for open
loans, and transactional conflict checks protect record consistency. The optional
FastAPI adapter and static assets remain in the repository; the run instructions
below use the CLI.

## Prerequisites

- Python **3.10 or newer** with SQLite support (included in standard Python builds).
- A terminal and permission to write the project database in the checkout.
- Git to clone the repository, or an extracted copy of the project.
- pip is needed only for the optional HTTP integration test dependencies.
- No browser, API key, or external database is required for the CLI.
- The CLI, core library tests, and notebook use Python's standard library.
  HTTP integration tests additionally need the web dependencies and `httpx`.

Run commands from the project root: the directory containing `README.md`,
`requirements.txt`, and the `app` folder.

## Setup and installation

Clone the repository, or open an existing checkout:

```powershell
git clone https://github.com/Pramod1235/group66_library_assistant.git
cd group66_library_assistant
```

If the repository is already present, change to its root instead of cloning it
again. Create the virtual environment with the platform-specific commands below.
The CLI requires **no third-party package installation**, `.env` configuration,
or separate database setup. It initializes and seeds SQLite on first launch.

To install dependencies for the optional HTTP integration tests on Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install httpx
```

On macOS/Linux, use `./.venv/bin/python -m pip` with the same install arguments.
These installation steps require the virtual environment to have been created.

## Run the command-line application

Run commands from the project root.

### Windows / PowerShell

```powershell
cd C:\Drives\Documents\MyGit\group66_library_assistant
python -m venv .venv
.\.venv\Scripts\python.exe -m app.cli
```

If `python` is not recognized, use `py` to create the virtual environment.
The CLI uses only Python's standard library, so no dependency installation or
virtual-environment activation is needed. For later launches, run only:

```powershell
.\.venv\Scripts\python.exe -m app.cli
```

### macOS / Linux

```bash
python3 -m venv .venv
./.venv/bin/python -m app.cli
```

### Use the CLI

Type a request at the `You:` prompt and press **Enter**. Answer follow-up questions
with the requested copy ID, member ID, condition, or dates. Read the assistant's
reply to confirm whether the action succeeded. Type `reset` to clear an unfinished
request and `quit` to exit; resetting does not cancel existing loans or reservations.
Asking `What is C01-01?` describes the copy without selecting it for an unfinished
loan or reservation.

### Demo records and example requests

Starting the CLI initializes `community_lib.db` in the project root
and seeds the following fictional records. Seeding is safe to repeat and does
not duplicate records or reset existing transactions.

| Equipment | Copy IDs |
| --- | --- |
| Projector | `P01-1`, `P01-2` |
| Camera | `C01-1`, `C01-2` |
| Cleaning robot | `R01-1`, `R01-2` |
| Drone | `D01-1`, `D01-2` |
| Speakers | `S01-1`, `S01-2` |

Member IDs: **`M001`** and **`M002`**. Padded copy IDs such as `C01-01` are also
accepted and normalized to `C01-1`.

```text
How many projectors are available?
What is C01-01?
Lend C01-1 to M001 for 7 days
Return C01-1 good
Reserve P01-1 for M001 from 2027-01-20 to 2027-01-22
Show overdue loans
Cancel reservation 1
```

Replace the example reservation dates with dates on or after today, and replace
`1` with the reservation ID returned by your own request. Loan, return,
reservation, and cancellation requests change the shared database.

Loans default to **7 days** if no duration is specified; explicitly request
**1–30 days** to choose another duration. Return conditions are `Good`, `Damaged`,
or `Under repair`. Damaged items and items under repair cannot be lent or reserved.

## Expected input and output

Enter one request per line at the `You:` prompt. The following exchange is
expected on a freshly seeded database with no loans or reservations:

```text
You: Hi
Assistant: Hello! I can help with equipment, lending, returns, and reservations. What would you like to do?
You: What is C01-01?
Assistant: C01-1 is a Camera (Digital camera). Condition: Good. Status: available today.
You: Show overdue loans
Assistant: No overdue loans.
```

For a multi-turn loan, enter `lend`, then a copy ID such as `C01-1`, then a member
ID such as `M001`. The assistant first asks for the copy and member, then confirms
the loan ID, normalized copy ID, borrower, and due date. The default due date is
seven days after the execution date. Existing transactions can cause a conflict
reply instead of confirmation; restarting the CLI preserves those transactions.

For a repeatable example independent of today's date and the live database, run:

```powershell
.\.venv\Scripts\python.exe -m app.demo
```

The fixed-clock demo includes these actual request/reply pairs (excerpt):

```text
[inventory; clock=2026-01-10] User: How many projectors are available?
Assistant: Projector: 2 available out of 2 total for 2026-01-10 to 2026-01-10.

[lending; clock=2026-01-10] User: Lend C01-1 to M001 for 2 days
Assistant: Loan 1 recorded: C01-1 lent to M001. Due 2026-01-12.

[return; clock=2026-01-13] User: Return C01-1 damaged
Assistant: Return recorded for C01-1. Condition: Damaged.
```

For invalid IDs, dates, or conflicting bookings, expect `Could not complete the
request:` followed by the reason and, where supported, a correction prompt.
A storage error reports that the outcome could not be confirmed; check the record
before retrying because a domain action may already have committed.

## Troubleshooting startup

| Symptom | What to do |
| --- | --- |
| `python` is not recognized | Try `py` on Windows or install Python 3.10+ and reopen the terminal. |
| `No module named app` | Change to the project root, which contains the `app` folder, before running the CLI. |
| The virtual environment's Python executable is missing | Create the environment with `python -m venv .venv` on Windows or `python3 -m venv .venv` on macOS/Linux. |
| The assistant reports a database error | Check that the project directory is writable. If an action may have committed, verify the record before retrying it. |

## Notebook demonstration

Open `Group_66_Community_Library_Assistant.ipynb` in an existing Jupyter installation
and run its cells from top to bottom. The notebook's application code uses only
Python's standard library. It creates **`community_lib_notebook.db`** in Jupyter's
current working directory, separate from the web/CLI database. Its examples use
a temporary database so they do not change notebook application data.

## Tests and reproducible demonstration

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m app.demo
```

On macOS/Linux, use `./.venv/bin/python` with the same arguments. The current suite contains 14 core tests,
2 reservation tests, and 3 HTTP integration tests. Core and reservation tests
run without third-party packages.
Web integration tests are skipped when their optional dependencies are absent.
With all dependencies installed, the expected summary is `Ran 19 tests` and `OK`
with no skips. Without the web dependencies, expect 16 passes and 3 skipped tests;
`OK (skipped=3)` is not a full 19-test pass.
To include those checks in the Windows virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install httpx
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`app.demo` uses a fresh temporary database and a fixed clock of January 2026,
so its output is repeatable. The actual local run is saved in
`evidence/phase1_transcripts.txt`. The automated tests use isolated temporary
databases and do not alter the live demo database.

## Limitations

- The deterministic parser supports a finite set of phrases. Synonyms, spelling
  errors, and requests such as listing all equipment held by one member may
  receive a help response.
- Each CLI session has one pending request. `reset` clears that request; it does
  not undo a committed loan or cancel a reservation.
- Reservations select one physical copy at a time and use inclusive dates. An
  open loan blocks new reservations until the actual return, even after its due
  date, so future availability is deliberately conservative.
- Damaged and under-repair copies cannot be lent or reserved. There is no
  maintenance workflow to restore their condition through the conversation.
- This is a local SQLite prototype with synthetic members and no authentication,
  staff roles, notifications, payment, or physical checkout integration. It has
  not been evaluated as a production or multi-site service.
- The notebook has a separate database and self-contained implementation; its
  records are not synchronized with the CLI database.

## Team ownership

| Member | Responsibility | Selected commit | Actual recording window |
| --- | --- | --- | --- |
| Alluri Pramod Kumar Reddy - 2025AA05714 | Database and Data Management | `cc942b7` | 01:22-05:20 |
| S Syeed - 2025AA05925 | Inventory, Lending and Returns | `ec13f28` | 05:21-09:58 |
| Choudhury Bhabani Prasad - 2025AA05967 | Reservation Management and Conflict Prevention | `af0e9ef` | 09:59-14:39 |
| Savdesh Soni - 2025AA05986 | Conversational AI and Application Integration | `2c7b4c9` | 14:40-20:00 |

Coordinator: **Alluri Pramod Kumar Reddy**. The actual recording duration supplied by the team is **23:54**; the verified Stream URL remains pending. The selected commits are team contribution references; their inspected scope and current function responsibilities are described in [CONTRIBUTIONS.md](CONTRIBUTIONS.md) and [report Section 8](docs/phase1_report.md#8-member-responsibilities-contribution-evidence-and-recording-plan).

Members 2 and 3 share `app/library.py` at the function level. Member 2 covers
`list_inventory()`, `lend()`, `return_copy()`, and `overdue()`; Member 3 covers
`reserve()` and `cancel_reservation()`. Member 1 covers `app/database.py` and
Member 4 covers the conversation, parser, dialogue, responses, and interface
integration. See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for the complete matrix and
the [report recording plan](docs/phase1_report.md#8-member-responsibilities-contribution-evidence-and-recording-plan)
for the actual opening, member presentations, and closing timestamps.

## Execution evidence

| Member | Test and scripted-demo evidence | Interactive CLI evidence | Visible test result |
| --- | --- | --- | --- |
| Member 1 | [Test/demo screenshot](docs/figures/member1_prayogshala.png) | [CLI screenshot](docs/figures/member1_prayogshala_cli.png) | Earlier revision: 10 passed |
| Member 2 | [Test/demo screenshot](docs/figures/member2_prayogshala.png) | [CLI screenshot](docs/figures/member2_prayogshala_cli.png) | 14 passed, 3 skipped out of 17 discovered |
| Member 3 | Placeholder in the report | Pending | Pending |
| Member 4 | [Test/demo screenshot](docs/figures/member4_prayogshala.png) | [CLI screenshot](docs/figures/member4_prayogshala_cli.png) | 16 passed, 3 skipped out of 19 discovered |

The skipped cases are optional web integration tests. These screenshots do not establish a no-skip Prayogshala pass. The [saved test output](evidence/test_results.txt) is an earlier 14-test local run and still needs refreshing; the [demo transcript](evidence/phase1_transcripts.txt) contains fixed-clock scenarios. Report Section 6.3 describes exactly what each screenshot shows, including incomplete conversations. `docs/img.png` is a separate historical development image.

## Project files

The repository root contains the documentation, evidence, tests, and notebook.
`app/` is the single Python application package. Run commands from the repository
root so the CLI and web server share the same root-level `community_lib.db`.

| Path | Responsibility |
| --- | --- |
| `app/database.py` | Schema, connections, fictional seed data |
| `app/library.py` | Inventory, loan, return, reservation and overdue rules |
| `app/conversation.py` | Conversation coordination, slot filling and recovery |
| `app/nlp/parser.py` | Intent recognition and field extraction |
| `app/dialogue/` | Session persistence and copy/member clarification |
| `app/responses/messages.py` | Consistent assistant response wording |
| `app/cli.py` | Local interactive interface |
| `app/main.py` | FastAPI routes and browser UI hosting |
| `app/static/` | Browser interface: HTML, CSS, and JavaScript |
| `app/demo.py` | Reproducible scenario transcripts |
| `tests/test_library.py` | 14 core rule and conversation tests |
| `tests/test_reservations.py` | 2 reservation validation/lifecycle tests |
| `tests/test_web.py` | 3 optional HTTP/UI integration tests |
| `docs/` | Design and current Phase I report |
| `docs/figures/` | Architecture diagrams and member execution screenshots |
| `evidence/` | Fixed-clock demo transcript and saved test output |
| `CONTRIBUTIONS.md` | Member responsibilities, selected commits, technical challenges, and actual member timestamps |
| `STREAM_LINK.txt` | Verified recording URL placeholder |

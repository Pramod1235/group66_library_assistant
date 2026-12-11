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

## Requirements

- Python **3.10 or newer** and pip.
- No browser, API key, or external database is required for the CLI.
- The CLI, core library tests, and notebook use Python's standard library.
  HTTP integration tests additionally need the web dependencies and `httpx`.

Run commands from the project root: the directory containing `README.md`,
`requirements.txt`, and the `app` folder.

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
python -m unittest discover -s tests -v
python -m app.demo
```

Use `python3` on macOS / Linux, or the virtual environment's Python executable
if you followed the CLI setup. Core tests run without third-party packages.
Web integration tests are skipped when their optional dependencies are absent.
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
| `tests/` | Functional and negative tests |
| `docs/` | Design and report draft |

# Group 66 — Assignment 1, Phase I report draft

**Course:** Conversational AI (S1-26_AIMLCZG521)  
**Project:** Community Library Equipment Lending and Return Coordinator  
**Status:** Technical draft. Add approved scope, verified member details, Prayogshala screenshots, links and signatures before PDF submission.

## Team identification

| Member | Bits Id | Coordinator? | Owned module | Repository commit | Video timestamp |
| --- | --- | --- | --- | --- | --- |
| ALLURI PRAMOD KUMAR REDDY| 2025AA05714@wilp.bits-pilani.ac.in| Yes| conversation| bf081819| To fill |
| S SYEED | 2025aa05925@wilp.bits-pilani.ac.in| Yes| library| To fill | To fill |
| CHOUDHURY BHABANI PRASAD| 2025aa05967@wilp.bits-pilani.ac.in | Yes | database| To fill | To fill |
| SAVDESH SONI| 2025aa05986@wilp.bits-pilani.ac.in | Yes | fastapi| To fill | To fill |

## Abstract and problem

A community library lends shared equipment. Staff need to know which physical
copies exist, whether a copy is available, who has it, when it is due, and
whether it returned damaged. The application provides a conversational interface
backed by SQLite. It checks each loan and reservation before changing records,
retains missing details across turns, and gives an explicit failure when an
operation cannot be completed. All seeded records are fictional.

**Target users:** library lending desk staff.  
**Expected benefit:** fewer double bookings and clearer overdue and condition records.  
**Boundary:** no authentication, payment, real member data, notifications, or physical handover.

## Measurable objectives and functional requirements

1. Return a count of total and available physical copies by equipment type.
2. Reject a second open loan for the same copy.
3. Reject overlapping reservations for the same copy, including shared boundary dates.
4. Record return condition and prevent a damaged copy from being lent.
5. Identify open loans after their due date.
6. Ask for missing fields and retain previously supplied details across turns.
7. Report invalid records and unavailable storage without falsely claiming success.

## Five initial conversational use cases

| ID | Example user input | Expected behavior and success criterion |
| --- | --- | --- |
| U1 Inventory | “How many projectors are available?” | Count physical projector copies and exclude unavailable ones. |
| U2 Reservation | “Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22” | Save a valid booking and return its ID. |
| U3 Conflict | “Reserve P01-1 for M002 from 2026-01-21 to 2026-01-23” | Reject overlap; save no second booking. |
| U4 Lending | “Lend C01-1 to M001 for 2 days” | Save one open loan and show its due date. |
| U5 Return | “Return C01-1 damaged” | Close the loan, record damage, and block later lending. |

Additional scenarios cover overdue lookup and a multi-turn reservation. Actual
outputs are in `evidence/phase1_transcripts.txt`; that file was produced by
`python3 -m app.demo` with a fixed clock and a fresh temporary database.

## Architecture and implementation

The annotated component and entity diagrams, data flow, interface roles, and
technology tradeoffs are in `docs/design.md`. The pipeline is:

`user input → CLI/FastAPI → intent and slot parser → library rules → SQLite → response`

The main original modules are `app/database.py` (schema and seed),
`app/library.py` (domain rules and transactions), `app/conversation.py`
(multi-turn state), `app/cli.py` (local interface), and `app/main.py` (HTTP
interface). The database has equipment types, individual copies, fictional
members, loans, reservations, and conversation sessions. Quantity is derived
from copies rather than duplicated in a separate inventory field.

The system uses deterministic rules instead of a pretrained model. This suits
the small set of high-consequence inventory actions because the accepted syntax
and conflict rules are inspectable. It limits language flexibility; Phase II
can add a constrained LLM or retrieval component while keeping the SQLite
checks as the authority for actual actions.

## Test method and initial results

**Environment used for local validation:** Python 3.14.2, SQLite through the
Python standard library, FastAPI 0.165.2 and Uvicorn 0.55.0 for an HTTP smoke
test. Tests use temporary databases and a fixed date of 2026-01-10. Each test
run starts with the same fictional seed records. No model or quantization is
used. Record the Prayogshala environment separately after running there.

**Command:** `python3 -m unittest discover -s tests -v`  
**Local result:** 10 tests passed; full output is in `evidence/test_results.txt`.
The local `POST /chat` HTTP smoke test returned status 200 and a projector
inventory reply. This check used a temporary localhost server.

| Test | Expected result | Actual local result |
| --- | --- | --- |
| Inventory quantity | Two projector copies | Pass |
| Double loan | Second open loan rejected | Pass |
| Return | Copy available after good return | Pass |
| Damaged return | Damaged copy cannot be lent | Pass |
| Overlap | Second overlapping reservation rejected | Pass |
| Adjacent dates | Nonoverlapping later reservation accepted | Pass |
| Reservation versus loan | Conflicting loan rejected | Pass |
| Overdue | Loan shown after due date, not on it | Pass |
| Multi-turn | Copy and member remembered until dates supplied | Pass |
| Invalid ID/date or unavailable DB | Explicit failure, no success claim | Pass |

**Prayogshala evidence to add:** startup screenshot, representative chat
screenshots, test output screenshot, and environment/version screenshot. Label
each figure with its input, expected result, actual result and date.

## Limitations and Phase II plan

The intent parser understands supported phrases rather than unrestricted
language. An open loan blocks future reservation of that copy until it is
actually returned, which avoids promising an uncertain return. There is no
authentication or external notification. The Phase II proposal is to improve
conversational reservation handling, add usage analytics, retrieve maintenance
history, and add controlled notification tools. Faculty approval is required
before Phase II implementation.

## Reproduction and submission fields

1. Run `python3 -m app.cli` for the local interface.
2. Run `python3 -m unittest discover -s tests -v` for functional and negative tests.
3. Run `python3 -m app.demo` for fixed-clock transcripts.
4. Open `Group_66_Community_Library_Assistant.ipynb` in Jupyter and run every cell in order.
5. In Prayogshala, install `requirements.txt` to run the FastAPI endpoint and record exact installed versions.
6. Add the GitHub URL, tag `assignment-1`, verified Stream URL, screenshots, and four-person contribution matrix.
7. Export this completed report to `Group_66_A1_PhaseI_Report.pdf`.

**Approved title and scope:** To fill after faculty approval.  
**GitHub repository URL:** To fill.  
**Microsoft Stream URL and playback check:** To fill.  
**Submission portal and deadline verification:** To fill.

## AI assistance and references

AI assistance was used to draft and review the initial implementation, tests,
design notes, and report structure. The team must review, revise, run, and
understand every component it credits to itself. Record any additional tools
and the actual human contributions before submission.

1. BITS Pilani WILP, “Assignment 1 — Phase I: Conversational AI System Design and Core Implementation,” supplied course handout.
2. Python Software Foundation, [`sqlite3` documentation](https://docs.python.org/3/library/sqlite3.html), accessed 2026-12-07.
3. Python Software Foundation, [`unittest` documentation](https://docs.python.org/3/library/unittest.html), accessed 2026-12-07.
4. FastAPI, [First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/), accessed 2026-12-07. Record the installed version after Prayogshala validation.

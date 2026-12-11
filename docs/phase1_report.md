# Group 66 — Assignment 1, Phase I

## Community Library Equipment Lending and Return Coordinator

**Course:** Conversational AI (S1-26_AIMLCZG521)  
**Assessment:** Phase I — system design and core implementation (10 marks)  
**Report status:** Technical content reviewed against the assignment. Test and interactive CLI evidence for all four members is included in Section 6.3. Team verification, a no-skip Prayogshala suite run, faculty approval evidence, video details, and the phase tag remain to be completed before PDF submission.

**Table 1. Team identification and proposed technical areas.**

| Member | Registration number | Proposed technical area | Verified commit / video evidence |
| --- | --- | --- | --- |
| Alluri Pramod Kumar Reddy | 2025AA05714 | Database & Data Management | `cc942b7` / 01:22-05:20 |
| S Syeed | 2025AA05925 | Inventory, Lending & Returns | `ec13f28` / 05:21-09:58 |
| Choudhury Bhabani Prasad | 2025AA05967 | Reservation Management | `af0e9ef` / 09:59-14:39 |
| Savdesh Soni | 2025AA05986 | Conversational AI & Integration | `2c7b4c9` / 14:40-20:00 |

**Coordinator:** Alluri Pramod Kumar Reddy

## Abstract

The project is a conversational assistant for a community library that lends shared equipment. It records individual physical copies, fictional members, loans, due dates, reservations, and return condition in SQLite. A rule-based dialogue layer recognizes supported requests, asks for missing details, and retains context across turns. The library layer validates state before writing: it rejects a second open loan, overlapping reservations, and lending of damaged copies. Staff can also find overdue loans. The implementation runs through a browser interface served by FastAPI, a Python command-line interface, and a FastAPI `/chat` endpoint. Phase I uses deterministic intent and slot rules rather than a pretrained language model; this choice makes inventory actions traceable and testable. The seeded data is synthetic, and no physical handover or external notification occurs.

## 1. Problem definition, users, scope, and objectives

**Domain and real-world problem.** Community libraries may lend projectors, cameras, cleaning robots, drones, and speakers. A count such as “two projectors” is insufficient when one copy is borrowed or damaged. Staff need copy-level records and must not promise the same copy to two people for overlapping periods.

**Target users.** Lending-desk staff are the primary users. Members are represented by synthetic IDs (`M001`, `M002`) in the prototype; there is no member-facing login.

**Expected benefits.** The assistant should reduce accidental double booking, expose overdue items, and preserve the condition observed on return. These are proposed benefits, not measured field outcomes.

**Phase I boundaries.** The system records database actions only. It does not verify identity, transfer physical equipment, take payment, send messages, or access a live library inventory. The provided data is synthetic. A success response means the corresponding SQLite transaction committed; it does not claim that a physical item changed hands.

**Measurable objectives.** In the supplied test workload, the system should:

1. Count total and available physical copies by equipment type.
2. Reject a second open loan for the same copy.
3. Reject date-overlapping reservations, including a shared boundary date.
4. Record the return date and condition; make a damaged copy unavailable.
5. Identify an open loan only after its due date has passed.
6. Ask for missing information and reuse prior-turn fields without asking for them again.
7. Report invalid IDs, dates, conflicts, or unavailable storage without falsely claiming success.

## 2. Conversational use cases

The example outputs below come from `python3 -m app.demo`, which uses a fresh temporary database and a fixed date of **2026-01-10** unless a different date is shown. They are reproducible examples, not live transactions.

**Table 2. Six distinct conversational scenarios and acceptance criteria.**

| ID and user goal | Example input | Expected behavior and success criterion | Observed output / evidence |
| --- | --- | --- | --- |
| U1 — Check inventory | “How many projectors are available?” | Count copy rows; report two available out of two total when no copy is blocked. | `Projector: 2 available out of 2 total...` |
| U2 — Reserve a copy | “Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22” | Verify copy, member, condition, dates, and overlap; create one active reservation with an ID. | `Reservation 1 confirmed...` |
| U3 — Lend a copy | “Lend C01-1 to M001 for 2 days” | Create one open loan; due date must be 2026-01-12. | `Loan 1 recorded... Due 2026-01-12.` |
| U4 — Find overdue loans | On 2026-01-13: “Show overdue loans” | List the still-open camera loan after its due date. | `C01-1 lent to M001, due 2026-01-12` |
| U5 — Return and record condition | On 2026-01-13: “Return C01-1 damaged” | Close the open loan, keep the return-condition record, and block later lending. | `Return recorded for C01-1. Condition: Damaged.` |
| U6 — Complete a multi-turn request | “Reserve R01-1” → “M001” → “2026-01-24” → “2026-01-26” | Ask only for the missing member and dates; reuse `R01-1` and `M001` without repetition; create a reservation. | `Reservation 2 confirmed: R01-1 for M001...` |

**Negative and edge scenarios.** Reserving `P01-1` for `M002` from 2026-01-21 to 2026-01-23 is rejected because it overlaps U2. Lending the damaged `C01-1` is rejected after U5. Automated tests additionally check a second open loan, an unknown member, an invalid date, an unavailable database, and recovery after correcting a bad end date or copy ID. Full actual messages are in `evidence/phase1_transcripts.txt`; assertions are in `tests/test_library.py` and `tests/test_reservations.py`. Browser-asset delivery, HTTP validation, and chat-session isolation are checked in `tests/test_web.py`. All source and evidence paths in this report are relative to the repository root; figure links are relative to this report in `docs/`.

## 3. Architecture and data flow

### 3.1 High-level architecture

![Figure 1. High-level system architecture](figures/architecture.png)

**Figure 1.** The interface passes text and a session ID to the dialogue manager. The dialogue manager stores unfinished slots and invokes library rules. Library rules read or mutate SQLite. Responses are generated from validated results or explicit errors. The entry points are `app/cli.py` and `app/main.py`; the active conversation logic is `app/conversation.py`. The web server serves `app/static/index.html` at `/` and the CSS and JavaScript under `/static`. The browser sends chat messages to `POST /chat` and fetches copy counts from `GET /inventory`.

The conversation implementation is divided by responsibility: `app/nlp/parser.py` recognizes intents and extracts fields; `app/dialogue/state.py` persists unfinished requests; `app/dialogue/catalog.py` supplies copy and member information for clarification; and `app/responses/messages.py` formats replies. `app/conversation.py` remains the coordinator and preserves the public `reply()` call used by both interfaces.

### 3.2 Component pipeline and recovery

![Figure 2. User-to-response pipeline and error recovery](figures/pipeline.png)

**Figure 2.** The parser normalizes copy IDs such as `P01-01` to stored ID `P01-1` and member ID `M01` to `M001`, extracts intent and dates, and merges them with saved slots. If a field is missing, the conversation coordinator asks a targeted question and keeps the request open through `app/dialogue/state.py`. If a domain rule fails, it reports failure and preserves valid fields so the user can correct the invalid value. A question such as “what is C01-01?” is read-only and does not consume a pending lending choice.

### 3.3 Component interfaces

**Table 3. Module interfaces and data effects.**

| Module or interface | Input | Output and responsibility | State effect |
| --- | --- | --- | --- |
| `app/static/` | Browser input and API responses | HTML, CSS, and JavaScript for chat, guided actions, inventory search, and date filtering | Calls the API; no direct database access |
| `GET /` and `/static` in `app/main.py` | Browser requests | Serves the HTML page and static assets | Read-only |
| `app/cli.py` | One line of user text | Calls `reply('local-demo', message)` and prints the answer | No direct SQL |
| `POST /chat` in `app/main.py` | JSON `session_id`, `message` | Returns JSON `reply` | Delegates to dialogue and domain modules |
| `GET /inventory` in `app/main.py` | Optional `start`, `end` dates | Returns per-type total and available counts | Read-only |
| `app/conversation.py` | Session ID, text, optional test date | Coordinates parsing, clarification, library calls, and recovery | Delegates session writes |
| `app/nlp/parser.py` | Text and current slots | Intent and extracted copy, member, dates, duration, and condition | No direct SQL |
| `app/dialogue/state.py` | Session ID, database path, and pending state | Initializes storage when loading; loads or saves current conversation context | Reads/writes `conversation_sessions` |
| `app/dialogue/catalog.py` | Copy/member ID and date | Describes records and offers available IDs | Read-only SQL |
| `app/responses/messages.py` | Library results or error status | Formats user-facing answers | No direct SQL |
| `app/library.py` | Validated copy/member IDs, dates, condition | Inventory, reserve, lend, return, overdue and cancellation rules | Reads or writes loans, reservations and copies |
| `app/database.py` | Database path | Schema, foreign-key connection and synthetic seed | Creates tables and initial records |

### 3.4 Data model and constraints

![Figure 3. SQLite data model and key relationships](figures/data_model.png)

**Figure 3. Entity relationships.** `equipment` is a type (for example, Camera); `copies` contains physical units (for example, `C01-1`, `C01-2`). Quantity is computed from copy rows, so a separate inventory count cannot drift. `members` contains synthetic borrowers. `loans` stores checkout, due, return and return-condition history. `reservations` stores inclusive date ranges and active/cancelled/fulfilled status. `conversation_sessions` is separate from the lending data and holds only the current dialogue state for each session ID.

The database enables foreign-key checks on each connection. A partial unique index permits at most one open loan for each copy. Reservation and loan actions use `BEGIN IMMEDIATE` before checking conflicts and writing, preventing two simultaneous writers from both accepting the same copy. Overlap uses `existing.start <= requested.end` **and** `existing.end >= requested.start`; the shared end/start date therefore counts as a conflict.

### 3.5 Dialogue-state example

After the messages “Reserve P01-1” and “M001”, the stored session state is conceptually:

```json
{"intent":"reserve","slots":{"copy_id":"P01-1","member_id":"M001"}}
```

The assistant asks for a start date, then an end date. It does not ask for the copy or member again. On a bad end date it retains the valid start and asks for a replacement. On successful completion it clears the pending request. An explicit `reset` clears it without a backend booking. The parser is intentionally limited to supported phrases and does not claim unrestricted natural-language understanding.

### 3.6 Current repository and package structure

The repository contains one Python application package, `app/`. Documentation, evidence, tests, setup files, and the self-contained notebook belong at the repository root. The package layout after consolidation is:

```text
group66_library_assistant/
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- cli.py
|   |-- conversation.py
|   |-- database.py
|   |-- library.py
|   |-- demo.py
|   |-- nlp/
|   |   |-- __init__.py
|   |   `-- parser.py
|   |-- dialogue/
|   |   |-- __init__.py
|   |   |-- catalog.py
|   |   `-- state.py
|   |-- responses/
|   |   |-- __init__.py
|   |   `-- messages.py
|   `-- static/
|       |-- index.html
|       |-- styles.css
|       `-- app.js
|-- docs/
|   |-- design.md
|   |-- phase1_report.md
|   |-- img.png
|   `-- figures/
|-- evidence/
|   |-- phase1_transcripts.txt
|   `-- test_results.txt
|-- tests/
|   |-- test_library.py
|   |-- test_reservations.py
|   `-- test_web.py
|-- Group_66_Community_Library_Assistant.ipynb
|-- README.md
|-- CONTRIBUTIONS.md
|-- requirements.txt
|-- STREAM_LINK.txt
|-- .env.example
`-- .gitignore
```

The dialogue refactor is integrated into this package: `conversation.py` coordinates `nlp`, `dialogue`, and `responses` while retaining the existing `reply()` interface. The current library rules, web entry point, static assets, and latest documentation comments are preserved. The CLI and web server share the generated root-level `community_lib.db`, whose location is resolved from `app/database.py`. The self-contained notebook instead uses `community_lib_notebook.db` in its working directory. Generated databases, virtual environments, caches, and editor settings are omitted from the tree above.

## 4. Technology selection and deployment

**Table 4. Technology decisions and tradeoffs.**

| Decision | Why it fits Phase I | Tradeoff or limitation |
| --- | --- | --- |
| Python standard library for rules and tests | Simple source ownership and reproducible core | Manual SQL and explicit parsing code |
| SQLite | Local transactional storage without a separate server | Not a multi-site production datastore |
| Rule-based intent and slot handling | Transparent decisions for inventory actions; simple multi-turn memory | Limited phrasing; no semantic retrieval or LLM generation |
| FastAPI and Pydantic | Typed JSON request boundary and interactive API documentation | External packages and an exposed HTTP port are needed for browser access |
| Uvicorn | Supports the optional FastAPI ASGI interface | Not required for the CLI demonstration |
| CLI and Jupyter notebook | Easy local and Prayogshala walkthrough of the same core behavior | Notebook is a demonstration format, not the deployed API |

**Local CLI execution.** Run all commands from the repository root. Python 3.10 or newer is required. On Windows, create the virtual environment and start the CLI:

```
cd group66_library_assistant 
python3 -m venv .venv 
source .venv/bin/activate 
pip install -r requirements.txt 
python -m app.cli
```

The CLI uses only Python's standard library; no dependency installation is required. For subsequent launches, run `.\.venv\Scripts\python.exe -m app.cli`. Type requests at the `You:` prompt, answer follow-up questions, use `reset` to clear an unfinished request, and type `quit` to exit. The CLI initializes the root-level `community_lib.db` and adds fictional seed records without resetting existing transactions.


**Prayogshala execution.** From the repository root, use `python3 -m app.cli`. Record the actual command, Python and SQLite versions, and observed conversational inputs and replies with the final Prayogshala evidence.

**Reproduction settings verified locally on 2026-12-11:** Python 3.12.0; SQLite 3.42.0; FastAPI 0.165.2; Uvicorn 0.55.0; Pydantic 2.14.4; Starlette 1.10.0; httpx 0.29.0. The root `requirements.txt` pins FastAPI and Uvicorn. Core and reservation tests use only the standard library; HTTP integration tests additionally require the web dependencies and `httpx`. Domain tests use temporary SQLite databases and a fixed test date of 2026-01-10; HTTP tests also use temporary databases, with the application's current date. No latency or throughput benchmark is claimed. Record the exact Prayogshala versions separately when capturing final evidence.

## 5. Core implementation and business rules

**Table 5. Business rules implemented by the library layer.**

| Operation | Checks | Database outcome and response status |
| --- | --- | --- |
| Inventory | Copy condition, open loan, reservation overlap for requested dates | Read-only count; no success claim about physical handover |
| Reserve | Existing copy/member, Good condition, start on or after today, valid range, no open loan or overlapping active reservation | Insert active reservation and confirm ID only after commit; otherwise explicit failure |
| Lend | Existing copy/member, Good condition, 1–30 day loan length, no open loan or conflicting reservation | Insert open loan and due date; otherwise explicit failure |
| Return | Existing open loan and valid condition | Set return date and condition together; damaged copy becomes unavailable |
| Overdue | Open loan with `due_date < today` | Return list of overdue copies and member IDs; no mutation |
| Cancel reservation | Active reservation ID | Change status to cancelled; reject missing or already inactive ID |

The API does not contact a physical checkout system. Consequently, successful messages mean **database execution succeeded**, while failures say “Could not complete the request.” There is no pending-approval or simulated external action in this prototype. The sample dataset itself is fictional. A database error returns an unavailable-storage response. If a session write fails after a domain transaction, the reply says the outcome is uncertain and asks staff to verify the record before retrying; it does not claim that a committed action was rolled back.

## 6. Evaluation, actual results, and limitations

### 6.1 Metrics and procedure

**Table 6. Evaluation metrics selected for the equipment-lending problem.**

| Metric | Definition | Local result | Why it matters |
| --- | --- | --- | --- |
| Automated functional pass rate | Passing `unittest` cases / total cases | **19/19; no skips** | 14 core tests, 2 reservation tests, and 3 HTTP/UI integration tests |
| Required scenario coverage | Distinct conversational scenarios with observed output | **6 documented** in Section 2 | Exceeds the minimum five |
| Multi-turn context retention | Test where earlier copy/member values are reused | **Passed** | Checks context-aware behavior |
| Conflict rejection | Tests for second open loan, overlapping reservation and reservation-versus-loan | **All passed** | Prevents double booking |
| Graceful failure | Invalid member/date and unavailable-database responses | **All passed** | Prevents crashes or false success |

Procedure: install the root requirements and the optional HTTP test dependency, then run the suite from the project root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install httpx
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m app.demo
```

On macOS/Linux, use `./.venv/bin/python`. Without the optional HTTP test dependencies, the three web tests are skipped; this must be reported rather than counted as a full pass. Each case creates a temporary database, seeds the same five equipment types and two copies per type, performs its actions, and checks expected state or response. Run `python3 -m app.demo` for readable transcripts from a separate temporary database and fixed clock. The current local suite passed all 19 tests after consolidation. `evidence/test_results.txt` still contains the earlier 14-test run and must be refreshed before submission; it does not substantiate the 19-test result. Deterministic pass/fail checks were used instead of a timing estimate; no performance measurement is reported.

### 6.2 Scenario and negative-test results

**Table 7. Expected and actual results from local functional and negative tests.**

| Test or scenario | Expected result | Actual result and evidence |
| --- | --- | --- |
| Inventory | 2 projector copies available initially | 2/2 reported; demo transcript and `test_inventory_counts_physical_copies` |
| Valid reservation | One record and ID | Reservation 1 confirmed; demo transcript |
| Overlapping reservation | Second booking rejected | Explicit conflict response; `test_reservation_conflict_and_nonoverlapping_dates` |
| Double loan | Second open loan rejected | `test_lending_blocks_second_loan_then_return_releases_copy` passed |
| Reservation versus loan | Conflicting loan rejected, no loan row inserted | `test_reservation_blocks_conflicting_loan` passed |
| Lending and due date | Two-day loan due 2026-01-12 | Due date shown; demo transcript |
| Overdue | Not overdue on due date, overdue the next day | `test_overdue_and_not_yet_overdue` passed; demo transcript |
| Good return | Copy becomes available again | `test_lending_blocks_second_loan_then_return_releases_copy` passed |
| Damaged return | Copy remains unavailable and cannot be lent | Explicit failure; demo transcript and `test_damaged_return_cannot_be_lent` |
| Multi-turn reservation | Retain earlier copy and member | `test_multiturn_reservation_remembers_details` passed |
| Invalid date then correction | Keep valid start date; accept corrected end date | `test_reservation_recovers_from_bad_end_date` passed |
| Unknown copy then correction | Ask for another copy; retain member | `test_lending_recovers_from_unknown_copy` passed |
| Copy-information question during a loan | Explain item without silently selecting it | `test_copy_question_does_not_select_copy_during_lending` passed |
| Unknown member / invalid date | No loan or reservation created | `test_invalid_requests_do_not_claim_success` passed |
| Past, reversed, or impossible reservation dates | Reject each request without inserting a reservation | `test_invalid_dates_do_not_create_reservations` passed |
| Same-day reservation and cancellation | Today is allowed; cancellation restores availability, retains history, and cannot be repeated | `test_same_day_reservation_and_cancellation_preserve_history` passed |
| Browser page and static assets | HTML, CSS, and JavaScript served successfully | `test_home_and_assets_are_served` passed |
| HTTP chat and session isolation | Multi-turn loan changes shared inventory; separate session retains independent dialogue state; return restores availability | `test_chat_flow_updates_inventory_and_isolates_sessions` passed |
| HTTP input validation | Invalid inventory range returns an error; empty chat message returns HTTP 422 | `test_invalid_dates_and_empty_messages_are_rejected` passed |
| Unavailable database | Graceful failure, no success claim | `test_unavailable_database_is_reported` passed |
| Session failure after a committed loan | Do not claim that the loan was rolled back | `test_session_failure_after_commit_does_not_claim_rollback` passed |

**Conversational quality.** The assistant asks for missing member and dates, retains supplied slots, and corrects invalid entries without starting from scratch. It answers a read-only item question without turning it into a loan. The supported parser still has a finite grammar; a request outside those forms receives a help response rather than a fabricated action. This is the main current quality limitation.

### 6.3 Member-wise Prayogshala execution evidence

The following evidence is organized by the member order in Table 1. All four members supplied test and interactive CLI screenshots, reproduced unchanged below. The local 19-test result in Section 6.1 is separate from the Prayogshala results shown here.

**Member 1 - Alluri Pramod Kumar Reddy (2025AA05714)**

![Figure 4. Member 1 Prayogshala terminal showing 10 passing tests and a complete multi-turn CLI demo](figures/member1_prayogshala.png)

**Figure 4. Member 1 - Prayogshala test and CLI demonstration evidence.** The supplied screenshot shows a JupyterLab terminal in `/workspace/group66_library_assistant`. An initial `pythom3` typo produces a command-not-found error; the corrected `python3` command runs successfully.

| Evidence field | Observed detail |
| --- | --- |
| Test command | `python3 -m unittest discover -s tests -v` |
| Expected test result | All tests discovered in the displayed revision pass |
| Actual test result | `Ran 10 tests in 0.108s`; `OK` - all 10 tests passed |
| Demonstration command | `python3 -m app.demo` |
| Actual visible demonstration result | Projector availability 2/2; reservation confirmation; overlap rejection; camera loan and due date; overdue lookup; damaged return and rejection of a later loan; completed multi-turn reservation |
| Multi-turn evidence | `Reserve R01-1`, `M001`, `2026-01-24`, and `2026-01-26` produce targeted follow-up questions and `Reservation 2 confirmed` |
| Evidence scope | Documents the earlier 10-test revision and its CLI demo; does not establish execution of the current 19-test suite |

**Member 1 - Interactive CLI execution**

![Figure 5. Member 1 Prayogshala interactive CLI showing loan conflict recovery and completed returns](figures/member1_prayogshala_cli.png)

**Figure 5. Member 1 - Interactive CLI evidence.** The supplied screenshot shows `python -m app.cli` running at `/workspace/group66_library_assistant`. Earlier virtual-environment creation and activation attempts report missing files, but the CLI subsequently starts using the available Python interpreter. The original browser-profile panel obscures part of the terminal.

| CLI interaction | Actual visible behavior |
| --- | --- |
| Startup and greeting | The CLI displays its welcome message and responds to `hi` with the supported actions |
| Copy-ID normalization and loan conflict | After `lend`, `C01-01`, and `M001`, the assistant identifies stored copy `C01-1`, rejects it because it is already on loan, and offers `C01-2` |
| Multi-turn recovery | The user replies `C01-02` without repeating the member; the assistant confirms `Loan 2 recorded: C01-2 lent to M001. Due 2026-12-17.` |
| Unsupported phrasing and clarification | `returns` receives a help response; `return` starts the supported return flow and asks for the copy ID and condition |
| Completed returns | `C01-01` and `C01-02`, each followed by `Good`, produce explicit return confirmations for `C01-1` and `C01-2` |
| Lending after return | A new `lend` request for `C01-01` and `M001` succeeds as loan 3, demonstrating that the returned copy can be lent again |
| Final completed return | Returning `C01-01` with `good` produces `Return recorded for C01-1. Condition: Good.` |
| Evidence scope | Demonstrates interactive slot filling, recovery from an unavailable copy while retaining the member, copy-ID normalization, and completed loan/return transactions |

**Member 2 - S Syeed (2025AA05925)**

![Figure 6. Member 2 Prayogshala terminal showing test results and CLI demo outputs](figures/member2_prayogshala.png)

**Figure 6. Member 2 - Prayogshala test and CLI demonstration evidence.** The supplied screenshot shows a JupyterLab terminal in `/workspace/group66_library_assistant` running `python3 -m unittest discover -s tests -v`, followed by `python3 -m app.demo`. The browser-profile panel is part of the supplied capture; it obscures some terminal text.

| Evidence field | Observed detail |
| --- | --- |
| Test command | `python3 -m unittest discover -s tests -v` |
| Expected test result | Discovered core tests pass; web tests may be skipped when their optional dependencies are absent |
| Actual test result | `Ran 17 tests in 0.176s`; `OK (skipped=3)` - 14 tests passed and 3 optional web tests were skipped |
| Demonstration command | `python3 -m app.demo` |
| Expected demonstration result | Inventory counts, reservation confirmation, overlap rejection, lending with due date, overdue lookup, and damaged-return recording |
| Actual visible demonstration result | Projector availability 2/2; reservation 1 confirmed; overlapping reservation rejected; camera loan due 2026-01-12; overdue camera listed on the demo clock of 2026-01-13; return recorded as Damaged |
| Evidence scope | Supports the displayed test and demo run; does not establish a 19-test Prayogshala pass or the two additional reservation tests in the consolidated suite |

The dates printed beside demo scenarios are fixed application test dates, not the screenshot capture date. A complete multi-turn correction is not visible in this capture and remains to be evidenced separately.

**Member 2 - Interactive CLI execution**

![Figure 7. Member 2 Prayogshala interactive CLI showing lending, inventory, overdue lookup, and return clarification](figures/member2_prayogshala_cli.png)

**Figure 7. Member 2 - Interactive CLI evidence.** This separate screenshot shows the assistant running through `python -m app.cli` in an active virtual environment at `/workspace/group66_library_assistant`. It supplements the test and scripted-demo evidence in Figure 6 with user-entered requests and follow-up replies. The original browser-profile panel remains in the supplied image and obscures some terminal text.

| CLI interaction | Actual visible behavior |
| --- | --- |
| Startup and greeting | The assistant displays the CLI welcome message and responds to `Hi` with supported equipment, lending, return, and reservation actions |
| Multi-turn drone lending | The user supplies `Drone`, `D01-1`, and `M001` across turns; the assistant narrows the copy choices, asks for the member ID, and confirms `Loan 3 recorded: D01-1 lent to M001. Due 2026-12-18.` |
| Inventory query | `show me inventory` reports counts including Drone 1/2 available after the drone loan |
| Speaker lending | `I want to lend speaker`, followed by `S01-2` and `M002`, produces `Loan 4 recorded: S01-2 lent to M002. Due 2026-12-18.` |
| Unsupported phrasing | `what are equipments with M002` receives a supported-actions help response rather than a fabricated member-equipment listing |
| Updated inventory | `check inventory` reports Projector 1/2, Camera 2/2, Cleaning robot 2/2, Drone 1/2, and Speakers 1/2 available |
| Overdue lookup | `list overdue loans` returns `No overdue loans.` |
| Return clarification | `record a return` asks for a copy ID; equipment-name replies keep that question open. After `S01-2`, the assistant asks for Good, Damaged, or Under repair |
| Evidence boundary | The capture ends at the condition question. It shows the return conversation in progress, not a completed return transaction |

**Member 3 - Choudhury Bhabani Prasad (2025AA05967)**

**Test Evidence - Member 3**

![Figure 8. Member 3 Prayogshala terminal showing 19 discovered tests and scripted-demo outputs](figures/member3_prayogshala.png)

**Figure 8. Member 3 - Prayogshala test evidence.** The supplied screenshot shows the test summary and subsequent `python3 -m app.demo` execution in an active virtual environment at `/workspace/group66_library_assistant`. The terminal is scrolled below the original test invocation, and the browser-profile panel obscures some result lines. The screenshot is reproduced unchanged.

| Evidence field | Observed detail |
| --- | --- |
| Test reproduction command | `python3 -m unittest discover -s tests -v`; the invocation itself is above the visible terminal region |
| Actual test result | `Ran 19 tests in 1.018s`; `OK (skipped=3)` - 16 tests passed and 3 optional web tests were skipped |
| Reservation coverage | The consolidated reservation tests for invalid dates and same-day reservation/cancellation history appear in the output |
| Demonstration command | `python3 -m app.demo` |
| Actual visible demonstration result | Projector availability 2/2; reservation 1 confirmed for P01-1 and M001; overlapping reservation for M002 rejected; camera loan recorded with due date 2026-01-12; overdue camera listed on the fixed demo clock of 2026-01-13 |
| Evidence boundary | The damaged-return request is visible at the bottom, but its reply is outside the capture. This is a 16-pass/3-skip Prayogshala run, not a full no-skip pass |

**CLI Evidence - Member 3**

![Figure 9. Member 3 Prayogshala interactive CLI showing greeting, inventory, and copy-ID clarification](figures/member3_prayogshala_cli.png)

**Figure 9. Member 3 - Interactive CLI evidence.** The supplied screenshot shows dependency installation followed by `python -m app.cli` in an active virtual environment. The CLI starts successfully and accepts user-entered requests. The browser-profile panel remains part of the original capture.

| CLI interaction | Actual visible behavior |
| --- | --- |
| Startup and greeting | The assistant displays its welcome message and answers `hi` with the supported equipment, lending, return, and reservation actions |
| Unsupported phrasing | `lending` receives a supported-actions help response |
| Inventory query | `inventory` reports Projector 1/2, Camera 2/2, Cleaning robot 2/2, Drone 2/2, and Speakers 2/2 available |
| Lending request | `lend` starts a pending loan and asks for a physical copy ID, listing good-condition copies |
| Clarification | After `speaker`, the assistant repeats the copy-ID question and list; no specific copy or member has yet been supplied |
| Evidence boundary | The capture ends while awaiting a copy ID. It demonstrates CLI startup, inventory, and clarification, not a completed loan, return, or reservation |

**Member 4 - Savdesh Soni (2025AA05986)**

![Figure 10. Member 4 Prayogshala terminal showing consolidated-suite results and CLI demo outputs](figures/member4_prayogshala.png)

**Figure 10. Member 4 - Prayogshala test and CLI demonstration evidence.** The supplied screenshot shows an active virtual environment in a JupyterLab terminal at `/workspace/group66_library_assistant`. The browser-profile panel is part of the supplied capture and obscures some terminal text.

| Evidence field | Observed detail |
| --- | --- |
| Test command | `python3 -m unittest discover -s tests -v` |
| Expected test result | Core and reservation tests pass; web tests may be skipped when their optional dependencies are absent |
| Actual test result | `Ran 19 tests in 0.148s`; `OK (skipped=3)` - 16 tests passed and 3 optional web tests were skipped |
| Reservation regression coverage | Both invalid-date rejection and same-day reservation/cancellation-history tests are visibly marked `ok` |
| Demonstration command | `python3 -m app.demo` |
| Actual visible demonstration result | Projector availability 2/2; reservation confirmation; overlap rejection; camera loan due 2026-01-12; overdue camera listed; return recorded as Damaged |
| Evidence scope | Shows discovery of the consolidated 19-test suite and passing core/reservation checks; does not establish a no-skip HTTP/UI test pass |

**Member 4 - Interactive CLI execution**

![Figure 11. Member 4 Prayogshala interactive CLI showing reservation confirmation and overlap rejection](figures/member4_prayogshala_cli.png)

**Figure 11. Member 4 - Interactive CLI evidence.** The supplied screenshot shows `python -m app.cli` running in an active virtual environment at `/workspace/group66_library_assistant`. It supplements Member 4's test evidence in Figure 10 with a user-driven reservation conversation. The original browser-profile panel obscures part of the terminal.

| CLI interaction | Actual visible behavior |
| --- | --- |
| Greeting and supported-action guidance | `Hello` receives a greeting; `equipment` receives the supported-actions help response |
| Initial inventory | `inventory` reports 2/2 available for Projector, Camera, Cleaning robot, Drone, and Speakers |
| Multi-turn reservation | `reserve`, `Camera`, `C01-1`, `M001`, `2026-12-11`, and `2026-12-31` produce equipment-specific choices and targeted member/date questions |
| Reservation confirmation | `Reservation 1 confirmed: C01-1 for M001 from 2026-12-11 to 2026-12-31.` |
| Subsequent inventory | The next unfiltered `inventory` reply visibly still reports Camera 2/2; this capture does not establish the server clock or a date-filtered availability result for the reservation period |
| Overlapping reservation | A second request for `C01-1`, member `M002`, and the same dates is rejected because the copy already has a reservation in that period |
| Conflict clarification | The assistant offers `C01-2` as an alternative Camera copy and asks which copy ID to use |
| Evidence boundary | The second request ends awaiting an alternative copy. No second reservation confirmation is shown |


### 6.4 Known constraints and defects

- The parser uses explicit patterns, so unusual synonyms, typos and long free-form instructions may need clarification.
- An open loan blocks future reservations until the actual return, even if its due date is before the requested period. This conservative rule avoids promising an uncertain return.
- Reservation choice is for one physical copy at a time; the user may need to select an ID after asking for an equipment type.
- Demo member IDs are synthetic; there is no authentication, role control, notification service, physical handover integration, or maintenance workflow to restore a damaged copy.

## 7. Phase II extension on the same project

The proposed Phase II work is richer conversational reservation handling, usage analytics, retrieval over maintenance history, and controlled notification tools. The same repository and project identity should continue. Any external notification or approval action should be clearly gated and audited. **Faculty approval is required before Phase II implementation.**

## 8. Member responsibilities, contribution evidence, and recording plan

The responsibilities below follow the team's updated allocation and supplied recording outline. They identify the active files and functions each member will explain and execute. Only the four commit references specified in the team's supplied table are used. Commit descriptions reflect the inspected Git changes; a responsibility assignment does not imply sole authorship of every listed function. The current package paths are used throughout.

**Table 8. Individual module responsibilities and technical contribution evidence.**

| Member | Files/functions for demonstration and responsibility | Technical challenge and implemented resolution | Commit ID(s) and verified scope | Video timestamp |
| --- | --- | --- | --- | --- |
| Member 1 - Alluri Pramod Kumar Reddy (2025AA05714) | **Database and Data Management:** `app/database.py` - `connect()`, `initialize()`, `seed_demo()`, and `DEFAULT_DB`. Explain equipment/copy separation, six SQLite tables, foreign keys, condition/status checks, the partial unique index for open loans, transaction commit/rollback, and repeatable fictional seed data. | Preserve referential integrity and prevent multiple open loans for one copy. Enable foreign keys on each connection, use commit/rollback handling, enforce the partial unique index, and seed with `INSERT OR IGNORE`. | `cc942b7` - the team-selected contribution reference for Member 1. The commit concerns historical dialogue work; the database responsibility follows the team allocation. | Actual **01:22-05:20** |
| Member 2 - S Syeed (2025AA05925) | **Inventory, Lending and Returns:** `app/library.py` - `list_inventory()`, `lend()`, `return_copy()`, `overdue()`, with `_date()` and `_copy_and_member()` as shared helpers. Explain date-range availability, 1-30 day loans, due dates, condition restrictions, conflicting loans/reservations, reservation fulfillment, and overdue queries. Use `app/demo.py` and the lending/return tests in `tests/test_library.py` as execution support. | A returned item must not become available when damaged. Update the loan's return details and the copy condition in one transaction; inventory excludes damaged or under-repair copies and copies blocked by loans/reservations. | `ec13f28` - package consolidation preserving the current inventory, lending, return, and dialogue behavior. | Actual **05:21-09:58** |
| Member 3 - Choudhury Bhabani Prasad (2025AA05967) | **Reservation Management and Conflict Prevention:** `app/library.py` - `reserve()` and `cancel_reservation()`, reservation overlap queries, inclusive dates, and active/cancelled status transitions. Explain shared validation helpers, availability effects, and coordination with lending. Demonstrate `tests/test_reservations.py` and the reservation/conflict cases in `tests/test_library.py`. | Reject invalid dates and overlapping bookings while retaining cancellation history. Validate start on/after today and end on/after start, use `BEGIN IMMEDIATE` for conflict-check/write operations, apply inclusive overlap checks, and update status instead of deleting cancelled reservations. | `af0e9ef` - reservation and cancellation documentation in `app/library.py`. | Actual **09:59-14:39** |
| Member 4 - Savdesh Soni (2025AA05986) | **Conversational AI and Application Integration:** `app/conversation.py` - `reply()`, `_reply()`, `_recover()`, `_save()`; `app/nlp/parser.py` - `_intent()` and `_extract()`; `app/dialogue/state.py` - `load()` and `save()`; `app/dialogue/catalog.py`; `app/responses/messages.py`. Explain CLI integration through `app/cli.py`, optional API boundaries in `app/main.py`, and execution of the root test suite and `app/demo.py`. | Retain copy/member/date slots across turns and allow correction without losing valid context. Persist session-specific JSON in SQLite, ask targeted questions, recover from domain errors, and report uncertainty if a session write fails after a domain transaction committed. | `2c7b4c9` documents intent recognition, extraction, state persistence, and `reply()`. Those comments remain in the corresponding active modules after consolidation. The assigned integration/testing scope is broader than this documentation commit. | Actual **14:40-20:00** |


**Actual recording timeline supplied by the team.** Total duration: **23 minutes 54 seconds**. The table below records the actual presenter windows provided by the team.

| Actual time | Presenter | Technical focus and execution |
| --- | --- | --- |
| 00:00-01:21 | Coordinator - Alluri Pramod Kumar Reddy | Project title, Group 66, problem, repository, and four-module allocation |
| 01:22-05:20 | Member 1 - Alluri Pramod Kumar Reddy | Database schema, connections, integrity constraints, seed data, and CLI inventory verification |
| 05:21-09:58 | Member 2 - S Syeed | Inventory, lending, due dates, return conditions, overdue lookup, and reproducible damaged-return demonstration |
| 09:59-14:39 | Member 3 - Choudhury Bhabani Prasad | Reservation date validation, overlapping booking rejection, cancellation, and reservation tests |
| 14:40-20:00 | Member 4 - Savdesh Soni | Current parser/dialogue module paths, multi-turn CLI reservation, recovery, interface boundaries, and automated tests |
| 20:01-23:54 | Coordinator - Alluri Pramod Kumar Reddy | Results, remaining limitations, and proposed Phase II work |

**Recording commands.** Run the CLI from the repository root with `python3 -m app.cli` in Prayogshala. Use `python3 -m app.demo` for fixed-clock scenarios and `python3 -m unittest discover -s tests -v` for automated checks. The supplied script's older 14-test total must be replaced by the current suite's **19 discovered tests**; report passed and skipped counts exactly as shown by the recording environment. Open `app/nlp/parser.py` for `_intent()` and `_extract()`, and `app/dialogue/state.py` for persisted state, rather than showing their old locations inside the monolithic conversation file. Use reservation dates on or after the demonstration date for live CLI requests.

## 9. Submission package and rubric readiness

**Table 9. Phase I rubric readiness; this is an evidence audit, not a predicted score.**

| Rubric component | Maximum | Evidence prepared | Still needed before claiming full readiness |
| --- | ---: | --- | --- |
| Problem and use cases | 1 | Group 66 scope, measurable objectives, six scenarios | Faculty-approved scope confirmation |
| Architecture and design | 2 | Two labeled architecture figures, entity diagram, pipeline, data model and decision table | Check diagram rendering in final PDF |
| Core implementation | 4 | Runnable CLI and FastAPI code, database rules, transcript and README | Demonstrate current build in Prayogshala |
| Tests and execution | 1 | 19 local tests passed, expected/actual table, negative cases and limitations | Refresh saved test output; complete no-skip consolidated-suite Prayogshala evidence; record versions |
| Individual contribution/video | 2 | Four names, assigned responsibilities, selected commits, and team-supplied actual timestamps | Verify contribution demonstrations and add an accessible Stream link |


**Repository URL from local Git remote:** https://github.com/Pramod1235/group66_library_assistant  
**Phase tag `assignment-1`:** Not yet visible locally.  
**Microsoft Stream URL and faculty playback check:**  
https://wilpbitspilaniacin0-my.sharepoint.com/personal/2025aa05986_wilp_bits-pilani_ac_in/_layouts/15/stream.aspx?id=%2Fpersonal%2F2025aa05986%5Fwilp%5Fbits%2Dpilani%5Fac%5Fin%2FDocuments%2FVideos%2FClipchamp%2FVideo%20Project%2FAssets%2F12%5F11%5F2026%2C%204%5F12%5F14%20PM%20%2D%20Screen%20%2D%20Video%20Project%2Ewebm&referrer=StreamWebApp%2EWeb&referrerScenario=AddressBarCopied%2Eview%2Ee2f6a912%2Dd547%2D4003%2Dac67%2D87b272884fc9&isSPOFile=1&xsdata=MDV8MDJ8fDM0YWVmZWFhMjNlNjQ0MTkwMWY0MDhkZjU3N2VhNGJmfGUyNGFjMDk0ZWZkODRhNmI5OGQ1YTEyOWIzMmE4YzlhfDB8MHw2MzkzMjU4NzM1NTEzODM1ODZ8VW5rbm93bnxWR1ZoYlhOVFpXTjFjbWwwZVZObGNuWnBZMlY4ZXlKRFFTSTZJbFJsWVcxelgwRlVVRk5sY25acFkyVmZVMUJQVEU5R0lpd2lWaUk2SWpBdU1DNHdNREF3SWl3aVVDSTZJbGRwYmpNeUlpd2lRVTRpT2lKUGRHaGxjaUlzSWxkVUlqb3hNWDA9fDF8TDJOb1lYUnpMekU1T2pWa1lqSTBOamd5WWpFMllqUTJOMkZoTnpBMU9Ua3dORFpsWTJWalpUTTNRSFJvY21WaFpDNTJNaTl0WlhOellXZGxjeTh4TnprMk9Ua3dOVFV5TnpFMHxhMDQzMWJmYTYwN2E0NDY5NmYzYzA4ZGY1NzdlYTRiZXxlNTk3MDMzYzQzNjc0YThhYTg1YWUzODc0N2Q0MTAzZg%3D%3D&sdata=WTVWMG9GNjFIS2R5UU5aNmxSQWR1bFdxWlY5TWkyRGdxMkhPSS95NUFGOD0%3D&ovuser=e24ac094-efd8-4a6b-98d5-a129b32a8c9a%2C2025aa05925%40wilp.bits-pilani.ac.in


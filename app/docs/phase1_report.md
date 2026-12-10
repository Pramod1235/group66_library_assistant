# Group 66 — Assignment 1, Phase I

## Community Library Equipment Lending and Return Coordinator

**Course:** Conversational AI (S1-26_AIMLCZG521)  
**Assessment:** Phase I — system design and core implementation (10 marks)  
**Report status:** Technical content reviewed against the assignment. Team verification, current Prayogshala screenshots, faculty approval evidence, video details, and the phase tag remain to be added before PDF submission.

**Table 1. Team identification and proposed technical areas.**

| Member | Registration number | Proposed technical area | Verified commit / video evidence |
| --- | --- | --- | --- |
| Alluri Pramod Kumar Reddy | 2025AA05714 | Conversation and dialogue | `cc942b7` records earlier dialogue work; confirm active-file ownership and video timestamp |
| S Syeed | 2025AA05925 | Lending and reservation rules | Member-authored commit and video timestamp pending |
| Choudhury Bhabani Prasad | 2025AA05967 | SQLite schema and seed data | Member-authored commit and video timestamp pending |
| Savdesh Soni | 2025AA05986 | FastAPI interface | Member-authored commit and video timestamp pending |

**Coordinator:** Select and identify exactly one member before submission. The earlier draft marked all four as coordinators; that was not verified. The technical areas above are the team's draft allocation, not a claim of completed individual ownership.

## Abstract

The project is a conversational assistant for a community library that lends shared equipment. It records individual physical copies, fictional members, loans, due dates, reservations, and return condition in SQLite. A rule-based dialogue layer recognizes supported requests, asks for missing details, and retains context across turns. The library layer validates state before writing: it rejects a second open loan, overlapping reservations, and lending of damaged copies. Staff can also find overdue loans. The implementation runs through a Python command-line interface and a FastAPI `/chat` endpoint. Phase I uses deterministic intent and slot rules rather than a pretrained language model; this choice makes inventory actions traceable and testable. The seeded data is synthetic, and no physical handover or external notification occurs.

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

**Negative and edge scenarios.** Reserving `P01-1` for `M002` from 2026-01-21 to 2026-01-23 is rejected because it overlaps U2. Lending the damaged `C01-1` is rejected after U5. Automated tests additionally check a second open loan, an unknown member, an invalid date, an unavailable database, and recovery after correcting a bad end date or copy ID. Full actual messages are in `evidence/phase1_transcripts.txt`; assertions are in `tests/test_library.py`.

## 3. Architecture and data flow

### 3.1 High-level architecture

![Figure 1. High-level system architecture](figures/architecture.png)

**Figure 1.** The interface passes text and a session ID to the dialogue manager. The dialogue manager stores unfinished slots and invokes library rules. Library rules read or mutate SQLite. Responses are generated from validated results or explicit errors. The entry points are `app/cli.py` and `app/main.py`; the active conversation logic is `app/conversation.py`.

The conversation implementation is divided by responsibility: `app/nlp/parser.py` recognizes intents and extracts fields; `app/dialogue/state.py` persists unfinished requests; `app/dialogue/catalog.py` supplies copy and member information for clarification; and `app/responses/messages.py` formats replies. `app/conversation.py` remains the coordinator and preserves the public `reply()` call used by both interfaces.

### 3.2 Component pipeline and recovery

![Figure 2. User-to-response pipeline and error recovery](figures/pipeline.png)

**Figure 2.** The parser normalizes copy IDs such as `P01-01` to stored ID `P01-1` and member ID `M01` to `M001`, extracts intent and dates, and merges them with saved slots. If a field is missing, it asks a targeted question and keeps the request open. If a domain rule fails, it reports failure and preserves valid fields so the user can correct the invalid value. A question such as “what is C01-01?” is read-only and does not consume a pending lending choice.

### 3.3 Component interfaces

**Table 3. Module interfaces and data effects.**

| Module or interface | Input | Output and responsibility | State effect |
| --- | --- | --- | --- |
| `app/cli.py` | One line of user text | Calls `reply('local-demo', message)` and prints the answer | No direct SQL |
| `POST /chat` in `app/main.py` | JSON `session_id`, `message` | Returns JSON `reply` | Delegates to dialogue and domain modules |
| `GET /inventory` in `app/main.py` | Optional `start`, `end` dates | Returns per-type total and available counts | Read-only |
| `app/conversation.py` | Session ID, text, optional test date | Coordinates parsing, clarification, library calls, and recovery | Delegates session writes |
| `app/nlp/parser.py` | Text and current slots | Intent and extracted copy, member, dates, duration, and condition | No direct SQL |
| `app/dialogue/state.py` | Session ID and pending state | Loads or saves current conversation context | Writes `conversation_sessions` |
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

## 4. Technology selection and deployment

**Table 4. Technology decisions and tradeoffs.**

| Decision | Why it fits Phase I | Tradeoff or limitation |
| --- | --- | --- |
| Python standard library for rules and tests | Simple source ownership and reproducible core | Manual SQL and explicit parsing code |
| SQLite | Local transactional storage without a separate server | Not a multi-site production datastore |
| Rule-based intent and slot handling | Transparent decisions for inventory actions; simple multi-turn memory | Limited phrasing; no semantic retrieval or LLM generation |
| FastAPI and Pydantic | Typed JSON request boundary and interactive API documentation | External packages and an exposed HTTP port are needed for browser access |
| Uvicorn | Runs the FastAPI ASGI app | Server process must be kept running during demonstration |
| CLI and Jupyter notebook | Easy local and Prayogshala walkthrough of the same core behavior | Notebook is a demonstration format, not the deployed API |

**Deployment flow.** From the project root, install `requirements.txt`, run `python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000`, and send `POST /chat` to the server. In Prayogshala, localhost `curl` demonstrated the endpoint even when port 8000 was not exposed to the browser. The CLI runs with `python3 -m app.cli`. The database is a local file and demo seed records are added on startup. No model download, external service, API key, quantization, or inference framework is used in Phase I.

**Reproduction settings measured locally:** Python 3.14.2; SQLite 3.50.4; FastAPI 0.165.2; Uvicorn 0.55.0; Pydantic 2.14.4; Starlette 1.10.0. The `requirements.txt` pins FastAPI and Uvicorn. Functional tests use one request at a time, temporary SQLite databases, and a fixed test date of 2026-01-10. No latency or throughput benchmark is claimed. Record the exact Prayogshala versions separately when capturing final evidence.

## 5. Core implementation and business rules

**Table 5. Business rules implemented by the library layer.**

| Operation | Checks | Database outcome and response status |
| --- | --- | --- |
| Inventory | Copy condition, open loan, reservation overlap for requested dates | Read-only count; no success claim about physical handover |
| Reserve | Existing copy/member, Good condition, future start, valid range, no open loan or overlapping active reservation | Insert active reservation and confirm ID only after commit; otherwise explicit failure |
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
| Automated functional pass rate | Passing `unittest` cases / total cases | **14/14** | Covers core rules and error paths |
| Required scenario coverage | Distinct conversational scenarios with observed output | **6 documented** in Section 2 | Exceeds the minimum five |
| Multi-turn context retention | Test where earlier copy/member values are reused | **Passed** | Checks context-aware behavior |
| Conflict rejection | Tests for second open loan, overlapping reservation and reservation-versus-loan | **All passed** | Prevents double booking |
| Graceful failure | Invalid member/date and unavailable-database responses | **All passed** | Prevents crashes or false success |

Procedure: run `python3 -m unittest discover -s tests -v` from the project root. Each case creates a temporary database, seeds the same five equipment types and two copies per type, performs its actions, and checks expected state or response. Run `python3 -m app.demo` for readable transcripts from a separate temporary database and fixed clock. `evidence/test_results.txt` contains the latest local test output. Deterministic pass/fail checks were used instead of a timing estimate; no performance measurement is reported.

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
| Unavailable database | Graceful failure, no success claim | `test_unavailable_database_is_reported` passed |
| Session failure after a committed loan | Do not claim that the loan was rolled back | `test_session_failure_after_commit_does_not_claim_rollback` passed |

**Conversational quality.** The assistant asks for missing member and dates, retains supplied slots, and corrects invalid entries without starting from scratch. It answers a read-only item question without turning it into a loan. The supported parser still has a finite grammar; a request outside those forms receives a help response rather than a fabricated action. This is the main current quality limitation.

**Prayogshala evidence still required.** Capture a current screenshot of the 14-test output, a current API request and response, at least five scenario outputs, and the multi-turn correction. Label each with date, command, expected result and actual result. The existing `docs/img.png` is an older **10-test** development screenshot and includes a browser-profile overlay; it should not be presented as evidence for the current build. The current local results above are not mislabeled as Prayogshala results.

### 6.3 Known constraints and defects

- The parser uses explicit patterns, so unusual synonyms, typos and long free-form instructions may need clarification.
- An open loan blocks future reservations until the actual return, even if its due date is before the requested period. This conservative rule avoids promising an uncertain return.
- Reservation choice is for one physical copy at a time; the user may need to select an ID after asking for an equipment type.
- Demo member IDs are synthetic; there is no authentication, role control, notification service, physical handover integration, or maintenance workflow to restore a damaged copy.
- The earlier alternate `app/app/` package was removed because the documented startup commands and tests use `app/`. Its previous implementation remains available in Git history; the team should credit only active code it can explain and demonstrate.

## 7. Phase II extension on the same project

The proposed Phase II work is richer conversational reservation handling, usage analytics, retrieval over maintenance history, and controlled notification tools. The same repository and project identity should continue. Any external notification or approval action should be clearly gated and audited. **Faculty approval is required before Phase II implementation.**

## 8. Member-owned work and demonstration evidence

The proposed module split appears in the cover table. For full individual evidence, each person must identify their actual files/functions, give commit IDs, explain one design choice and technical challenge, and execute their own component in the 12–20 minute Microsoft Stream recording. The four-person matrix below must be completed from real repository and video evidence.

**Table 8. Individual technical contribution evidence to complete from actual work.**

| Member | Actual files/functions demonstrated | Technical challenge and resolution | Commit ID(s) | Video timestamp |
| --- | --- | --- | --- | --- |
| Alluri Pramod Kumar Reddy | Confirm actual active dialogue code in `app/conversation.py` | To fill from member explanation | `cc942b7` is visible as historical work; confirm current scope | To fill |
| S Syeed | To verify | To fill | To fill | To fill |
| Choudhury Bhabani Prasad | To verify | To fill | To fill | To fill |
| Savdesh Soni | To verify | To fill | To fill | To fill |

**Current verification gap.** The inspected local Git history shows commits authored under `pramod1235`; it does not yet provide separate commit evidence for all four members. The table must not be completed by attribution alone. Obtain authentic member commits and a matching four-person demonstration. The report, Git history and video must agree. This item carries **2 individually assessed marks**.

**Suggested video outline (adjust to actual ownership):** 0:00–2:00 problem and repository; 2:00–5:00 database and seed; 5:00–8:00 lending/reservation rules; 8:00–11:00 dialogue and multi-turn test; 11:00–14:00 FastAPI and CLI run; 14:00–17:00 negative tests, limitations and Phase II. Replace these ranges with real timestamps after recording. All four members should speak and run their own code.

## 9. Submission package and rubric readiness

**Table 9. Phase I rubric readiness; this is an evidence audit, not a predicted score.**

| Rubric component | Maximum | Evidence prepared | Still needed before claiming full readiness |
| --- | ---: | --- | --- |
| Problem and use cases | 1 | Group 66 scope, measurable objectives, six scenarios | Faculty-approved scope confirmation |
| Architecture and design | 2 | Two labeled architecture figures, entity diagram, pipeline, data model and decision table | Check diagram rendering in final PDF |
| Core implementation | 4 | Runnable CLI and FastAPI code, database rules, transcript and README | Demonstrate current build in Prayogshala |
| Tests and execution | 1 | 14 local tests, expected/actual table, negative cases and limitations | Current Prayogshala screenshots and version record |
| Individual contribution/video | 2 | Four names and draft allocation | Four verifiable technical contributions, commits, Stream timestamps and accessible link |

**Required files and links.** Submit one report PDF named `Group_66_A1_PhaseI_Report.pdf`; a GitHub repository with readable history and tag `assignment-1`; a working Microsoft Stream institutional-access URL; the contribution matrix; screenshots, transcripts and test results; and setup commands. The README, `requirements.txt`, safe `.env.example`, source code and tests should remain in the same project repository. Complete the prescribed Taxila process and verify its deadline. No tag or Stream link was visible in the inspected local repository at the time of this draft.

**Repository URL from local Git remote:** https://github.com/Pramod1235/group66_library_assistant  
**Phase tag `assignment-1`:** Not yet visible locally.  
**Microsoft Stream URL and faculty playback check:** To fill after recording.  
**Faculty-approved project title/scope evidence:** To fill.  
**Current Prayogshala screenshot references:** To fill after capturing the current build.  
**Coordinator:** To confirm exactly one member.  
**Individual declaration/signatures:** To complete accurately before submission.

## 10. AI assistance and references

AI assistance was used to draft and revise parts of the Python implementation, notebook, tests, diagrams and report. The team must review, test, understand and defend every credited component. Record any additional AI tools and significant generated portions used by the group. Do not fabricate commits, screenshots, tests, video participation or approval.

1. BITS Pilani WILP, *Assignment 1 — Phase I: Conversational AI System Design and Core Implementation*, supplied course handout, especially the Group 66 row in Appendix A.
2. Python Software Foundation, [`sqlite3` documentation](https://docs.python.org/3/library/sqlite3.html), accessed 2026-12-07.
3. Python Software Foundation, [`unittest` documentation](https://docs.python.org/3/library/unittest.html), accessed 2026-12-07.
4. FastAPI, [First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/), accessed 2026-12-07.

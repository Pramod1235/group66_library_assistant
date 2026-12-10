# Group 66 - Assignment 1, Phase I: Execution and Submission Plan

**Course:** Conversational AI, S1-26_AIMLCZG521  
**Project:** Community-library equipment lending and return coordinator  
**Assessment:** 10 marks; exactly four members  
**Prepared:** 10 December 2026  
**Status:** Phase I planning and repository review; not a claim of completed implementation or submission.

**Assessment scope: Phase I only.** All marks, grading evidence, acceptance criteria, implementation priorities, and submission gates in this plan apply to Assignment 1 / Phase I. The Phase II assignment has not yet been issued. Phase II implementation, grading, deliverables, and readiness are deferred. Only the short future-extension proposal requested by the Phase I brief belongs in the current submission.

This plan covers implementation, architecture, infrastructure, documentation, evaluation, individual ownership, demonstration, future work, and submission. Its purpose is to eliminate avoidable omissions. Full marks remain the evaluator's decision.

## 1. Source of truth and marking

Primary source: [supplied assignment brief](../biz/AIMLCZG521_CRB_Assignment_1_Phase_I.docx.pdf).

| Pages | Requirements |
| --- | --- |
| 1 | Guidelines, metrics, reproducibility, Prayogshala, team size, working implementation |
| 2 | Approval, continuity, D1-D4, conversational quality, tests, truthful outcomes |
| 3 | D5, report, individual video, rubric |
| 4 | Submission, naming, integrity, declaration, checklist |
| 7 | Group 66 topic, Phase I behavior, possible stack, Phase II direction |

**Mandatory** means explicitly required by the brief. **Recommended** means an engineering/evidence improvement. **Confirm** means a fact to check in Taxila or with faculty.

Group 66 must manage shared equipment lending, due dates, condition records, and reservations; prevent double booking; and flag overdue or damaged items.

Python, FastAPI, and SQLite are the possible stack. No particular model/framework is prescribed. LLMs, RAG, GPUs, public cloud deployment, elaborate frontends, Docker, and Kubernetes are not explicit Phase I requirements. A rule-based system must still demonstrate appropriate conversation, context, and substantive implementation.

| Criterion | Marks | Excellent evidence |
| --- | ---: | --- |
| Problem and use cases | 1 | Approved specific scope, measurable objectives, five complete scenarios |
| Architecture and design | 2 | Annotated diagrams, interfaces, data flow, context design, tradeoffs |
| Core implementation | 4 | Integrated executable system covering the assigned domain |
| Testing and evidence | 1 | Actual results, positive/negative cases, context retention, limitations |
| Individual contribution/video | 2 per student | Technical ownership, commits, explanation, execution, timestamps |

The first four criteria total eight shared technical marks. The two-mark individual component is assessed per member. Faculty may request a viva, walkthrough, or fresh execution. Equal membership does not guarantee equal marks.

## 2. Current repository assessment

These observations reflect inspection on 10 December 2026. Tests were not rerun during the planning review. Saved evidence reports ten passing tests and must be regenerated for the final release.

| Finding | Risk | Action |
| --- | --- | --- |
| Both `app/` and `app/app/` contain implementations | Different execution paths may contradict the report/video | Consolidate one authoritative tree |
| Documented commands import outer `app/` | Newer nested conversation modules are bypassed | Integrate intended modules into documented commands |
| Contribution record has placeholders | Individual ownership is unverifiable | Complete actual functions, commits, challenges, timestamps |
| Visible Git history has one author identity | Four-member ownership is not established by history alone | Preserve history; add genuine attributable technical work |
| All report members marked coordinator | Inconsistent team identification | Identify actual coordinator and verify registration numbers |
| No local phase tag found | Required snapshot absent | Push `assignment-1` on the final verified release |
| Report/Stream fields incomplete | Mandatory links/evidence missing | Complete and verify |
| Notebook execution counts are empty | No executed notebook record | If retained, run from fresh kernel and preserve outputs |
| Environment claims differ | Reproduction may fail | Record exact final Prayogshala environment |
| Screenshot shows tests on a proxy URL | URL alone does not establish Prayogshala provenance | Capture contextual required-environment evidence |
| No explicit conversational metric definitions | Evaluation guideline incomplete | Add workload, metrics, procedure, results |

Inspected machine: Python 3.12.0, FastAPI 0.139.2, Uvicorn 0.51.0. The report names a different earlier environment; dependency pins are FastAPI 0.165.2 and Uvicorn 0.55.0. Differences alone do not prove invalid pins. Validate installation in Prayogshala. Notebook code passed syntax parsing, which is not notebook execution.

## 3. End-to-end roadmap

These gates are recommended sequencing controls, not additional faculty approvals.

```mermaid
flowchart TD
    A[Verify team, Taxila process, deadline, scope] --> B[Freeze requirements and real ownership]
    B --> C[Consolidate architecture and application]
    C --> D[Complete domain and conversation behavior]
    D --> E[Reproduce and test in BITS Prayogshala]
    E --> F{Required behavior and evidence pass?}
    F -- No --> D
    F -- Yes --> G[Freeze demonstrated code version]
    G --> H[Record all four members and verify Stream]
    H --> I[Finalize report and contribution evidence]
    I --> J[Commit final materials and push assignment-1]
    J --> K[Verify access and submit in Taxila]
    K --> L[Reopen submission and save acknowledgement]
```

| Step | Deliverable / exit criterion |
| --- | --- |
| 1. Logistics | Verified registration, approval status, deadline, upload process |
| 2. Scope | Requirements and five complete use cases |
| 3. Ownership | Four technical modules and genuine responsibility matrix |
| 4. Design | One runtime path with matching diagrams/interfaces |
| 5. Implementation | Required domain and conversation behaviors execute |
| 6. Infrastructure | Fresh-checkout Prayogshala reproduction |
| 7. Evaluation | Actual results, metrics, logs, screenshots, defect status |
| 8. Video | 12-20 minutes with four meaningful technical executions |
| 9. Report | Complete, rendered PDF with links and declarations |
| 10. Release | Accessible tag, portal upload, saved acknowledgement |

Secure mandatory behavior and evidence before adding optional technology.

## 4. Team, approval, and submission logistics

1. Verify exactly four members and official registration numbers.
2. Identify one coordinator and use one consistent project title.
3. Check Taxila for deadline, timezone, upload limits/fields, and coordinator versus individual submission procedure.
4. Submit title, users, problem, five use cases, architecture, and Phase II proposal through the prescribed process.
5. Retain faculty approval/scope confirmation and record unresolved approval status honestly.
6. Include the brief future-extension proposal requested for Phase I. Defer Phase II work until its assignment is issued; obtain faculty approval before that later implementation begins. Phase II approval is not a completion gate for the current Phase I submission.

The brief refers to approved scope as acceptance evidence and says selected topic, stack, and advanced extension require approval. It explicitly requires approval before Phase II. The supplied PDF does not give a calendar deadline.

**Done when:** team, portal instructions, deadline, and approval status are recorded without placeholders.

## 5. Scope, policies, and use cases

### Problem definition

Library lending-desk staff need a conversational application that records equipment loans/reservations, tracks due dates and return condition, prevents conflicting allocations, and identifies overdue/damaged equipment.

**Users:** lending-desk staff. **Benefits:** fewer conflicts, copy-level availability, traceable due dates and condition. **Boundary:** synthetic data; no physical handover, payment, authentication, or real notifications unless actually implemented and authorized.

| ID | Requirement | Acceptance criterion |
| --- | --- | --- |
| FR01 | Copy inventory | Correct totals/availability by equipment type |
| FR02 | Interval availability | Requested dates affect availability |
| FR03 | Lending | Valid copy/member/duration create one persisted loan with correct due date |
| FR04 | Double-loan prevention | Second open loan for the copy rejected |
| FR05 | Reservations | Valid nonconflicting dates create persisted reservation |
| FR06 | Conflict prevention | Overlaps and conflicting loans rejected |
| FR07 | Return | Loan closure and condition recorded consistently |
| FR08 | Condition | Damaged/under-repair copies blocked and identifiable |
| FR09 | Overdue | Open loans after due date identifiable |
| FR10 | Context/clarification | Ask for missing fields and retain earlier valid fields |
| FR11 | Recovery/outcomes | No crash or false success on invalid/failed operation |
| FR12 | Cancellation, if retained | Release dates while retaining history |

FR12 is useful existing scope rather than an explicitly named Group 66 requirement.

Document inclusive/exclusive dates, duration bounds/defaults, overdue boundary, own-reservation fulfillment, and open-loan policy. Current outer code uses inclusive dates and blocks future reservation while a copy is on loan; explain this conservative policy.

### Initial scenarios

Use fixed test clock **2026-01-10** for these fixtures. Use future dates in live operation.

| ID | Input | Expected behavior/output | Success criterion |
| --- | --- | --- | --- |
| U01 | How many projectors are available? | Inventory counts | Reply agrees with actual copy state |
| U02 | Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22 | Confirmation with ID | One valid row persists |
| U03 | Reserve P01-1 for M002 from 2026-01-21 to 2026-01-23 | Overlap rejection after U02 | No conflicting row |
| U04 | Lend C01-1 to M001 for 2 days | Loan ID, due 2026-01-12 | Correct open loan persists |
| U05 | Return C01-1 damaged | Return and damage acknowledged | Loan closes; later lending blocked |
| U06 | Show overdue loans | C01-1 appears at clock 2026-01-13 before return | Correct overdue boundary |
| U07 | Reserve R01-1; M001; 2026-01-24; 2026-01-26 | Focused questions, final confirmation | Earlier fields reused without repetition |

Define preconditions or reset fixtures. U06 precedes U05 when sharing the loan fixture. Add actual transcripts separately from expectations.

## 6. Architecture at different levels

These diagrams describe the **recommended consolidated Phase I design**. The newer nested modules are not yet established as the documented runtime. Update diagrams after consolidation so they match the final code.

### Level 1 - System context

```mermaid
flowchart LR
    Staff[Library lending-desk staff] -->|Requests and corrections| System[Group 66 conversational coordinator]
    System -->|Clarification and actual outcomes| Staff
    System --> Data[(Synthetic equipment and member records)]
    Team[Four student developers] -->|Develop and test| System
    Faculty[Faculty evaluator] -->|Reproduce and inspect| System
    Team --> Evidence[Report, GitHub, Stream, test evidence]
    Faculty -->|Review| Evidence
```

Writes to the prototype SQLite database are actual operations on synthetic data. Physical handover is outside scope. Synthetic data does not automatically make database execution simulated.

### Level 2 - Runtime and deployment

```mermaid
flowchart TB
    subgraph Prayogshala[BITS Prayogshala - required development and testing]
        User[Terminal or HTTP client]
        CLI[Python CLI]
        API[Uvicorn and FastAPI]
        Core[Shared conversation and domain application]
        DB[(SQLite on writable project storage)]
        Tests[Tests and reproducible demo]
        Evidence[Logs, transcripts, screenshots]
        User --> CLI
        User -->|POST /chat or GET /inventory| API
        CLI --> Core
        API --> Core
        Core --> DB
        Tests -->|Isolated test databases| Core
        Tests --> Evidence
    end
    Git[GitHub release snapshot] -->|Fresh checkout and setup| Prayogshala
```

Confirm storage persistence/permissions. Keep automated-test databases isolated from the live demonstration database. Use the platform's approved access mechanism; localhost suffices for local API tests.

### Level 3 - Components and responsibilities

```mermaid
flowchart LR
    Adapter[CLI or API adapter] --> Conversation[Conversation public API]
    Conversation --> Intent[Intent classifier]
    Conversation --> Entities[Entity and date extraction]
    Conversation --> Dialogue[Dialogue manager and slot filling]
    Dialogue <--> Session[Session persistence]
    Dialogue -->|Complete command| Rules[Library domain rules]
    Rules --> Storage[Database access and transactions]
    Session --> Storage
    Storage --> DB[(SQLite)]
    Rules -->|Committed result or error| Response[Response templates]
    Dialogue -->|Clarification or unknown| Response
    Response --> Adapter
```

| Module | Input/output | Responsibility |
| --- | --- | --- |
| Adapter | Text or validated JSON to text/JSON | Transport validation |
| Intent/entities | Message to intent and candidate slots | Parsing without business mutation |
| Dialogue | Session and slots to question/command | Merge/correct fields and manage context |
| Domain | Complete command to committed result/error | Business checks and conflict prevention |
| Storage | Parameterized statements to rows/outcomes | Integrity and transaction lifecycle |
| Response | Known outcome to user reply | Never invent completion |

### Data model

```mermaid
erDiagram
    EQUIPMENT ||--o{ COPIES : has
    COPIES ||--o{ LOANS : loan_history
    MEMBERS ||--o{ LOANS : borrows
    COPIES ||--o{ RESERVATIONS : reservation_history
    MEMBERS ||--o{ RESERVATIONS : reserves
    EQUIPMENT {
        integer equipment_id PK
        string name
        string description
    }
    COPIES {
        string copy_id PK
        integer equipment_id FK
        string condition
    }
    MEMBERS {
        string member_id PK
        string name
    }
    LOANS {
        integer loan_id PK
        string copy_id FK
        string member_id FK
        string checkout_date
        string due_date
        string returned_date
        string return_condition
    }
    RESERVATIONS {
        integer reservation_id PK
        string copy_id FK
        string member_id FK
        string start_date
        string end_date
        string status
    }
    CONVERSATION_SESSIONS {
        string session_id PK
        string state_json
    }
```

Sessions have no member relationship because session IDs are not authenticated identities. Quantity comes from copies. Explain foreign keys, condition/status constraints, partial unique index for one open loan, and transaction-protected overlap checks.

### Reservation sequence

```mermaid
sequenceDiagram
    actor User as Staff
    participant UI as CLI or API
    participant DM as Dialogue manager
    participant State as Session store
    participant Rules as Reservation rules
    participant DB as SQLite
    User->>UI: Reserve P01-1
    UI->>DM: Session ID and message
    DM->>State: Load state and save pending copy
    DM-->>UI: Ask for member ID
    UI-->>User: What is the member ID?
    User->>UI: M001 and requested dates
    UI->>DM: Same session and new message
    DM->>State: Load and merge earlier copy
    DM->>Rules: Complete reservation command
    Rules->>DB: Begin transaction; validate and check conflicts
    alt Valid and available
        Rules->>DB: Insert and commit
        DB-->>Rules: Committed reservation ID
        Rules-->>DM: Confirmed result
        DM->>State: Clear completed request
        DM-->>UI: Actual confirmation and ID
    else Invalid or conflicting
        Rules->>DB: Roll back uncommitted changes
        Rules-->>DM: Failure reason
        DM-->>UI: Failure and correction guidance
    end
    UI-->>User: Accurate outcome
```

Business commit and session cleanup may be separate transactions. If cleanup fails after commit, the response must still acknowledge the committed outcome accurately. This is a reliability review point, not a current guarantee.

### Conversation lifecycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Collecting: Supported action missing fields
    Idle --> Validating: Complete request
    Idle --> Idle: Help or unknown
    Collecting --> Collecting: Merge field and ask next question
    Collecting --> Validating: Required fields complete
    Collecting --> Idle: Explicit reset
    Validating --> RecoverableFailure: Invalid field or conflict
    RecoverableFailure --> Collecting: Correct input using relevant context
    Validating --> Executing: Business checks pass
    Executing --> Completed: Transaction committed
    Executing --> RecoverableFailure: Failure before commit
    Completed --> Idle: Report result and clear request
```

Define repeated intents, intent switching, corrections, and abandonment. Suspension/resumption is optional; claim it only after integration and tests.

### Technology decisions

| Choice | Reason | Tradeoff |
| --- | --- | --- |
| Rule-based intent/slots | Inspectable deterministic workflows | Limited language coverage; needs paraphrase tests |
| SQLite | Local transactions and reproducible seed | Limited fit for distributed deployment |
| Persisted slots | Multi-turn state without extra service | Needs isolation and lifecycle/error semantics |
| CLI | Minimal startup dependencies | Less discoverable interface |
| FastAPI | Callable integration and validation | Additional dependencies/server |
| Fixed-clock tests | Repeatable date behavior | Must be distinguished from live operation |

## 7. Implementation completion and reliability

### Consolidate before extending

1. Choose the intended implementation from `app/` and `app/app/`.
2. Preserve useful work/history and inspect imports before moving or archiving files.
3. Integrate the intended NLP/dialogue modules into one authoritative package.
4. Align CLI, API, demo, tests, documentation, and database paths.
5. Decide whether the notebook imports the application or remains separately maintained.
6. Verify equivalence wherever notebook, CLI, and API are claimed to behave identically.

Recommended authoritative structure:

```text
app/
  database.py
  library.py
  conversation.py
  nlp/
  dialogue/
  responses/
  cli.py
  main.py
  demo.py
tests/
docs/
  discovery/
evidence/
README.md
requirements.txt
.env.example
CONTRIBUTIONS.md
STREAM_LINK.txt
```

The brief's folder structure is suggested; `app/` need not be renamed to `src/`.

### Completion order

1. Inventory and date-specific availability.
2. Reservations and overlap rejection.
3. Lending, double-loan prevention, due dates.
4. Good, damaged, and under-repair returns.
5. Overdue identification and damaged-copy visibility.
6. Multi-turn clarification and context retention.
7. Graceful invalid-input/backend handling.
8. Cancellation if retained in scope.

Blocking damaged copies is useful; also show how staff identify them. A condition-listing feature is a recommended clear implementation of the assigned flagging requirement.

### Focused reliability review

| Risk | Review/test |
| --- | --- |
| Old/new state semantics differ | Distinguish continued request from deliberate replacement |
| Nested actionable intent resets slots | Repeated intent words must not discard needed context |
| Date correction targets wrong slot | Test explicit start/end correction and invalid-date recovery |
| Nested inventory currently queries today | Honor requested future intervals before claiming support |
| Unsupported duration becomes default | Clarify/reject invalid or negative durations |
| Unknown equipment produces broad inventory | Return an honest not-found/unsupported response |
| Session write fails after business commit | Never say no change if the business operation committed |
| Multiple sessions interact | Prove isolation |
| Success message is returned | Check persisted state, not only wording |
| Concurrency safety is claimed | Verify conflict protection under contention |

These are static-review priorities, not claims that every failure was experimentally reproduced.

Distinguish actual success, explicit simulation, failure, and pending approval wherever applicable. Synthetic data does not make a real database write simulated. No artificial approval workflow is needed for ordinary authorized Phase I local operations.

**Done when:** each required behavior has an entry point and traceable verification.

## 8. Prayogshala infrastructure and reproduction

Using BITS Prayogshala for development/testing, with report screenshots, is mandatory.

Start from a fresh checkout. Example Linux-style commands; adapt the Python executable to the real environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m app.demo
python -m app.cli
```

For API tests, use a separate terminal:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Validate dependency installation rather than assuming the existing pins work. Confirm database write permissions and storage persistence. Use temporary databases for automated tests.

Record OS, Python/SQLite/dependency versions, commit SHA, project/database paths, startup/test commands, seed/reset procedure, date/time assumptions, API examples, and measurement procedure. For rule-based execution, mark model ID, quantization, model inference framework, and batch size not applicable with reasons.

Capture readable screenshots of:

1. Identifiable Prayogshala context and checkout.
2. Versions and tested commit SHA.
3. Startup.
4. Successful operations.
5. Conflict rejection.
6. Multi-turn retention.
7. Graceful failure/recovery.
8. Test summary.

Use evidence IDs and captions with scenario/environment/outcome. Close unrelated account menus. Do not fabricate screenshots or treat a proxy hostname alone as provenance.

**Done when:** a teammate can reproduce from a fresh checkout using the README.

## 9. Tests and evaluation

### Mandatory minimum

- At least five scenario tests.
- At least two negative/edge tests.
- At least one multi-turn test correctly reusing earlier information.
- At least one graceful recovery test without crash or false success.
- Expected/actual results, actual outputs, screenshots/logs, limitations.
- Evaluation of ambiguity, clarification, context, repeated questioning, and inability to fulfill requests.

### Recommended test matrix

| ID | Scenario | Required observation |
| --- | --- | --- |
| T01 | Inventory | Correct physical-copy totals |
| T02 | Valid reservation | Persisted row and confirmation ID |
| T03 | Overlap/shared boundary | Rejected; no conflicting row |
| T04 | Valid loan | Correct persisted loan/due date |
| T05 | Second open loan | Rejected |
| T06 | Good return | Closed loan; availability restored |
| T07 | Damaged return | Damage persists; allocation blocked; copy identifiable |
| T08 | Overdue boundary | Not overdue on due date; overdue afterward |
| T09 | Multi-turn reservation | Earlier copy/member retained without repetition |
| T10 | Ambiguous/incomplete input | Appropriate question; no premature write |
| T11 | Invalid date/member/copy | Clear failure; no invalid write |
| T12 | Correction after failure | Corrected action succeeds with useful context retained |
| T13 | Unavailable database | No crash; truthful result |
| T14 | Session isolation | No slot leakage |
| T15 | Future availability | Requested interval honored |
| T16 | API validation | Documented malformed-request behavior |
| T17 | Concurrent conflict, if claimed | At most one conflicting action succeeds |

For each test record requirement, preconditions, inputs/turns, expected response/state, actual response/state, result, and evidence path. Use isolated fixtures and fixed clocks; clearly distinguish these from live dates. Document defects and fixes honestly.

### Metrics and proposed targets

These are recommended targets, not official numerical thresholds.

| Metric | Definition | Proposed target |
| --- | --- | --- |
| Scenario success | Correct response and backend state / executed scenarios | All required scenarios pass |
| Conflict prevention | Correct rejection without invalid writes / conflicts | 100% on documented set |
| Context retention | Correct prior-slot reuse / context cases | All designated cases pass |
| Clarification | Appropriate question without premature action / incomplete or ambiguous cases | All designated cases pass |
| Graceful failure | Accurate noncrashing result without false success / failure cases | All designated cases pass |
| Intent recognition | Correct intent / labeled supported utterances | Set and justify target before measuring |

Use paraphrases beyond README examples and unsupported inputs. Report dataset size, numerator, and denominator. Do not generalize a small passing suite to unrestricted language accuracy.

Latency is optional. If measured, state workload, hardware, sample count, timing boundary, repetitions, and aggregates.

### Evidence traceability

```mermaid
flowchart LR
    Req[Requirement ID] --> UC[Use-case ID]
    UC --> Code[Owned implementation and commit]
    UC --> Test[Test ID and fixture]
    Test --> Result[Actual response and database assertions]
    Result --> Evidence[Logs, transcripts, screenshots]
    Evidence --> Report[Report section and result table]
    Code --> Video[Member execution and timestamp]
    Video --> Report
    Report --> Release[Verified assignment-1 submission]
```

**Done when:** every mandatory behavior has code, actual result, and evidence.

## 10. Technical report

Required name: **`Group_66_A1_PhaseI_Report.pdf`**.

Recommended order:

1. Cover: course, assignment, group, title, four members, coordinator.
2. Abstract.
3. Approved problem, target users, benefits, boundaries.
4. Requirements and measurable objectives.
5. Five use cases: input, expected behavior/output, success criteria.
6. Architecture, annotated data flow, context and database design.
7. Technology decisions and tradeoffs.
8. Source implementation and module interfaces.
9. Prayogshala environment and reproduction.
10. Working conversation transcripts.
11. Tests, metrics, actual results, screenshots.
12. Defects and current limitations.
13. Phase II proposal and approval dependency.
14. Individual contribution matrix and video intervals.
15. GitHub and Microsoft Stream links.
16. Specific AI assistance disclosure and references.
17. Four-member declaration with signatures/dates.

Explain constraints, parameterized queries, transactions, context persistence, and suitability of the conversational method. Label and explain figures/tables/results. Disclose meaningful AI tools, uses/prompts, generated components, and human verification accurately.

Render the PDF and check readability, links, diagrams, tables, code excerpts, and page breaks. Mermaid fences must become visible diagrams in the PDF via a Mermaid-capable renderer/exporter.

**Done when:** report is self-contained, matches the release, and has no unresolved placeholders.

## 11. Individual ownership and Microsoft Stream demonstration

### Named functional capability ownership

Detailed interfaces, acceptance tests, handoffs, and supporting responsibilities are defined in [the four Phase I ownership contracts](Group_66_A1_PhaseI_Module_Ownership_Contracts.md). This revised allocation gives every member a functional library workflow. It supersedes the previous service-only M04 assignment and combined circulation/condition M03 assignment. It does not establish historic authorship or completed contributions.

| Module | Accountable owner | Demonstration |
| --- | --- | --- |
| M01 - Equipment Inventory and Persistence | Choudhury Bhabani Prasad | Copy inventory, date-specific availability, constraints, persistence |
| M02 - Conversational Reservations | Alluri Pramod Kumar Reddy | Multi-turn reservation, context/correction, conflict rejection, cancellation |
| M03 - Lending and Due-Date Management | S Syeed | Checkout, duplicate prevention, reservation compatibility, due dates, overdue |
| M04 - Returns and Equipment Condition Management | Savdesh Soni | Good/damaged/repair return, condition listing, rejected relending and repeated return |

### FDE ownership statements

These statements describe planned delivery commitments for members to acknowledge, not declarations of completed work.

#### Bhabani - Inventory and Persistence

> I own the reliability of the equipment inventory and its persistence foundation. I am accountable for physical-copy identity, database constraints, repeatable seed data, and accurate date-specific availability. I will prove that inventory reflects committed loans, reservations, and equipment conditions, and provide documented database interfaces that preserve integrity. My delivery includes substantive code, state-based tests, documentation, Prayogshala execution, and attributable commits.

#### Pramod - Conversational Reservations

> I own the staff journey from a reservation request to an accurately confirmed, corrected, rejected, or cancelled booking. I am accountable for supported intent and entity handling, focused clarification, retained context, and transaction-safe reservation conflict prevention. I will integrate the lending and return capabilities through a shared dialogue contract while keeping their business decisions with their respective owners. My evidence will prove both conversational behavior and actual reservation state, including failure and recovery.

#### Syeed - Lending and Due-Date Management

> I own the equipment checkout and due-date lifecycle. I am accountable for validating borrowers and loan durations, preventing duplicate or reservation-incompatible loans, calculating due dates, and identifying overdue open loans. I will enforce allocation restrictions using current equipment condition and reservation state, and prove allowed and rejected checkouts against persisted records. My delivery includes tests, documented policies, authentic execution evidence, and an individual demonstration of the lending workflow.

#### Savdesh - Returns and Equipment Condition Management

> I own the equipment return and condition lifecycle. I am accountable for closing active loans and recording return condition atomically, ensuring damaged or under-repair copies remain unavailable, and making their condition visible to staff. I will define the condition eligibility contract used by reservation and lending checks, and prove correct and rejected transitions through persisted database state, automated tests, and a working conversational demonstration. My supporting API work will expose this capability without duplicating business rules.

### Supporting responsibilities and boundaries

- Bhabani: schema, transaction utilities, and session storage adapter.
- Pramod: shared conversation parsing, state schema/transitions, and response integration.
- Syeed: integrated demo/regression coordination and reproduction/dependency documentation.
- Savdesh: FastAPI validation, CLI/API wiring, and integration tests alongside his functional returns module.
- M04 defines condition eligibility; M02/M03 enforce it within allocation transactions; M01 reflects it in availability.
- Each owner supplies substantive code, tests, documentation, actual commits, Prayogshala evidence, and individual execution.

Shared boundaries and acceptance tests are detailed in the linked contracts. Report only actual contributions; all members must understand and defend credited code.

### Recording

Mandatory: **12-20 minutes**, screen and voice, all four members identified with meaningful explanation and execution time.

Suggested 17-minute script:

| Time | Presenter | Content |
| --- | --- | --- |
| 00:00-01:00 | Coordinator | Team, problem, Phase I scope |
| 01:00-04:30 | Bhabani - M01 | Inventory, date-specific availability, schema/persistence |
| 04:30-08:00 | Pramod - M02 | Multi-turn booking, conflict, correction/cancellation |
| 08:00-11:30 | Syeed - M03 | Lending, duplicate prevention, due dates, overdue |
| 11:30-15:00 | Savdesh - M04 | Returns, damage/repair, condition listing, rejected relending/repeated return |
| 15:00-17:00 | Team | Results, limitations, Phase II, release pointers |

Each member identifies their files/functions/classes/APIs/configuration, explains a decision, runs/tests their work, and describes one challenge/resolution. Show startup, repository structure, and working code. Slides-only or one speaker for everyone is insufficient.

Upload to Microsoft Stream. Verify sound, readability, duration, playback, institutional access, and faculty permission. Fill `STREAM_LINK.txt`, report, submission fields, and exact contribution timestamps.

**Done when:** report, video, and repository agree for every member. Prepare for a fresh-run viva.

## 12. Phase I targets and grading boundary

### Phase I - the only current implementation and grading target

**Outcome:** a working, reproducible, context-aware equipment lending/return coordinator with complete Phase I assessment evidence.

| Target | Phase I deliverable | Acceptance |
| --- | --- | --- |
| Domain | Lending, due dates, conditions, reservations, conflict prevention, overdue/damage flags | Required scenarios and database assertions pass |
| Conversation | Supported intent handling, slot extraction, focused clarification, retained multi-turn context, recovery | Successful and unsuccessful conversations demonstrated |
| Interface | Running interface or callable API | Documented startup and representative execution |
| Architecture | Diagrams, data flow, interfaces, technology justification | Matches actual runnable Phase I code |
| Infrastructure | BITS Prayogshala development/testing | Fresh-checkout reproduction and contextual screenshots |
| Evaluation | Five scenarios, two negatives, multi-turn and recovery; justified metrics | Expected/actual table and authentic logs |
| Ownership | Four substantive technical contributions | Files/functions, commits, challenges, timestamps agree |
| Demonstration | 12-20 minute four-member Stream video | Institutional/faculty playback verified |
| Submission | Correct PDF, GitHub, assignment-1 tag, matrix, evidence, reproduction, disclosure/declaration | Taxila upload verified and acknowledgement saved |
| Future-direction documentation | Short proposed extension as requested by the Phase I brief | Clearly labeled as future work, with no claim of implementation |

The marking allocation in Section 1 is exclusively the Phase I rubric. Review the repository against these Phase I targets and that rubric only. Do not deduct readiness or marks for absent Phase II implementation, tests, deployment, video, or approval.

### Phase II - deferred until the future assignment is issued

Phase II is not part of the current implementation or grading scope. Its rubric, deliverables, deadlines, acceptance criteria, and submission process are unknown until the future assignment is received. Do not pre-assign marks, implementation targets, owners, metrics, infrastructure, or release gates for that assessment.

For the current Phase I report, include only a concise proposed future direction based on Appendix A:

- Richer conversational reservation handling beyond the Phase I baseline.
- Usage analytics.
- Maintenance-history retrieval.
- Notification tools.

These are proposal directions, not committed Phase II requirements or present implementation gaps. State that detailed scope will be revisited against the future handout and faculty approval before implementation. Preserve the same project and repository as required by the current brief.

```mermaid
flowchart LR
    P1[Current work: Phase I implementation] --> Evidence[Phase I tests, report, and four-member video]
    Evidence --> Grade[Grade using Phase I rubric only]
    Evidence --> Submit[Submit assignment-1 release]
    P1 --> Proposal[Short future-extension proposal in Phase I report]
    Submit --> Wait[Phase II work deferred]
    Wait --> Handout[Future Phase II assignment issued]
    Handout --> Review[Review actual requirements and obtain approval before implementation]
```

### Current submission boundary checklist

- [ ] Phase I functionality and evidence assessed only against the Phase I brief.
- [ ] No Phase II implementation or assessment requirements added to Phase I grading.
- [ ] Short future-extension proposal included because the Phase I brief requests it.
- [ ] Future proposal clearly separated from delivered functionality.
- [ ] Phase II implementation deferred until its actual assignment and scope review.
- [ ] Same project/repository and Phase I snapshot preserved.

## 13. Release and submission sequence

1. Finish implementation and documentation.
2. Reproduce from a fresh checkout in Prayogshala.
3. Resolve defects and regenerate evidence.
4. Freeze and record the code commit demonstrated in the video.
5. Record and verify Stream access.
6. Finalize timestamps, matrix, report, and links.
7. Commit final submission materials.
8. Create/push `assignment-1` on the verified final commit.
9. Verify evaluator-equivalent repository/tag/Stream access.
10. Submit through the actual Taxila process before the verified deadline.
11. Reopen files/links and retain acknowledgement/time.

If only evidence/report files changed after recording, record demonstrated-code SHA and final-tag SHA and explain the difference. If behavior changes, rerun affected tests and update demonstration as needed.

```mermaid
flowchart LR
    Code[Verified code commit] --> Run[Prayogshala results]
    Code --> Video[Recorded execution]
    Run --> Final[Final report and evidence commit]
    Video --> Final
    Final --> Tag[Push assignment-1]
    Tag --> Access[Verify faculty access]
    Access --> Taxila[Taxila upload]
    Taxila --> Receipt[Reopen and save acknowledgement]
```

| Deliverable | Requirement |
| --- | --- |
| Report | Group_66_A1_PhaseI_Report.pdf |
| Repository | GitHub URL, readable history, accessible source |
| Release | Pushed assignment-1 tag |
| Video | Institutional-access Microsoft Stream URL |
| Ownership | Four-person matrix, commits, challenges, timestamps |
| Evidence | Screenshots, transcripts, test results |
| Reproduction | README, dependencies, commands, prerequisites |
| Environment | Safe .env.example with placeholders |
| Integrity | Accurate disclosure, references, declaration |

README must cover purpose, architecture, prerequisites, setup/install, run commands, expected inputs/outputs, tests, limitations, ownership. A notebook is useful but not explicitly mandatory. Submit a ZIP only if Taxila requests one.

## 14. Final release gate

- [ ] Four registered members and one coordinator.
- [ ] Consistent Group 66 title and approved scope.
- [ ] Taxila deadline, timezone, upload process/limits verified.
- [ ] One authoritative implementation used by documented commands.
- [ ] Lending, dates, reservations, conflicts, conditions, overdue/damage behavior demonstrated.
- [ ] At least five conversational use cases executed.
- [ ] At least two negative/edge cases documented.
- [ ] Multi-turn context and appropriate clarification demonstrated.
- [ ] Graceful recovery without crash or false success.
- [ ] Metrics defined, justified, measured.
- [ ] Final version developed/tested in Prayogshala with contextual screenshots.
- [ ] Fresh-checkout reproduction and dependency installation succeed.
- [ ] Model/API settings documented or accurately not applicable.
- [ ] Report, code, logs, screenshots, notebook claims, video agree.
- [ ] All four have defensible ownership and genuine commit evidence.
- [ ] All four explain and execute work in the 12-20 minute video.
- [ ] Stream playback and faculty permissions verified.
- [ ] Report correctly named, readable, complete, linked.
- [ ] Figures/tables labeled and explained.
- [ ] AI assistance/references accurate.
- [ ] Contribution declaration signed/dated.
- [ ] No credentials or unauthorized datasets committed.
- [ ] assignment-1 pushed and accessible.
- [ ] Short future-extension proposal included; Phase II implementation and grading explicitly deferred.
- [ ] Submission reopened and acknowledgement saved.

## 15. Source map and unresolved facts

### Repository references

- [Assignment brief](../biz/AIMLCZG521_CRB_Assignment_1_Phase_I.docx.pdf)
- [README](../../README.md)
- [Report draft](../phase1_report.md)
- [Design notes](../design.md)
- [Contribution record](../../CONTRIBUTIONS.md)
- [Stream link](../../STREAM_LINK.txt)
- [Dependencies](../../requirements.txt)
- [Outer conversation](../../app/conversation.py)
- [Nested conversation](../../app/app/conversation.py)
- [Nested dialogue](../../app/app/dialogue/dialogue_manager.py)
- [Domain rules](../../app/library.py)
- [Database](../../app/database.py)
- [API](../../app/main.py)
- [Tests](../../tests/test_library.py)
- [Saved test output](../../evidence/test_results.txt)
- [Saved transcripts](../../evidence/phase1_transcripts.txt)
- [Notebook](../../Group_66_Community_Library_Assistant.ipynb)

### Confirm before submission

- Actual Taxila deadline/timezone, uploads, and submission responsibility.
- Faculty scope/approval status and later announcements.
- Official registration numbers and coordinator.
- Final application tree and real technical ownership.
- Actual Prayogshala environment, dependencies, tests, metrics, defects.
- Stream URL and faculty access.
- Demonstrated code SHA, final release SHA, pushed tag.
- Future-only follow-up: review the Phase II handout when issued; this does not block Phase I readiness or submission.

No fresh functional tests, dependency installation, portal verification, recording, release, or submission were performed as part of the initial planning review. Regenerate historical evidence against the final release.




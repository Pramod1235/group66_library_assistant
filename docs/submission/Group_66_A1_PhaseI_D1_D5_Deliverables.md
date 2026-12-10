# Community-library Equipment Lending and Return Coordinator

## Phase I Technical Report - Group 66

**Course:** Conversational AI - S1-26_AIMLCZG521  
**Project:** Community-library equipment lending and return coordinator  
**Prepared:** 10 December 2026  
**Assessment:** Assignment 1 / Phase I - core implementation  
**Document status:** Technical report draft describing the coordinator design, current implementation, and measured local results. Institutional execution and individual demonstration evidence remain incomplete.

## Abstract and Report Scope

The Community-library equipment lending and return coordinator supports lending-desk staff in checking copy-level availability, reserving equipment, issuing loans, calculating due dates, recording return conditions, and finding overdue loans. Its conversational interface combines explicit intent handling and persisted slot context with transactional SQLite domain rules. A CLI and an optional FastAPI adapter access the same application. Local execution verifies ten existing tests and eight demonstration scenarios; supplementary probes expose missing condition listing and limited correction recovery.

This report presents the system problem, architecture, implementation, evaluation, and required member evidence as D1-D5 in Section 4 of the [assignment brief](../biz/AIMLCZG521_CRB_Assignment_1_Phase_I.docx.pdf). Architectural components describe software responsibilities, not team assignments. Current implementation and incomplete design requirements are distinguished explicitly.

- [D1 - Problem definition and use cases](#d1---problem-definition-and-use-cases)
- [D2 - Architecture and design](#d2---architecture-and-design)
- [D3 - Working core implementation](#d3---working-core-implementation)
- [D4 - Initial tests and limitations](#d4---initial-tests-and-limitations)
- [D5 - Member-owned implementation](#d5---member-owned-implementation)
- [Final acceptance register](#final-acceptance-register)

**Evidence labels:** Implemented = observed source behavior; Locally executed = actual run identified in D3/D4; Pending = not yet established; Proposed = target design/change, not delivered functionality. Local execution is not BITS Prayogshala evidence. Expected output is never presented as measured output without a corresponding run.

Phase II implementation and grading are deferred until the future assignment arrives. Only the short future-extension proposal requested for Phase I is included. This Markdown source does not replace the mandatory final report PDF, repository, release tag, or Stream recording.

---
## D1 - Problem Definition and Use Cases

**Group:** 66 | **Course:** S1-26_AIMLCZG521 | **Assessment:** Assignment 1, Phase I  
**Project:** Community-library equipment lending and return coordinator  
**Prepared:** 10 December 2026  
**Status:** Scope and acceptance specification prepared. Faculty scope approval and final release evidence are pending; this is not a claim of approval.

### 1. System purpose

Coordinate the allocation and return of individual equipment copies through a conversational staff interface. The system maintains authoritative inventory, reservation, loan and condition records, and validates each allocation before changing those records. The domain follows Group 66 in Appendix A of the assignment brief.

### 2. Problem and users

A community library lends physical equipment such as projectors, cameras, cleaning robots, drones, and speakers. Staff must know which individual copy is available, who borrowed it, when it is due, and whether its condition permits another allocation. Separate or inconsistent records can permit double booking, hide overdue loans, or make damaged equipment appear usable.

The proposed solution is a conversational staff application backed by transactional copy-level records. It checks allocations before committing them, asks for missing details, retains supplied fields during a request, and returns an outcome based on the actual backend operation.

| Stakeholder | Need | System response |
| --- | --- | --- |
| Lending-desk staff - primary users | Check availability, reserve, issue, receive equipment | Supported conversational workflows and clear validation |
| Library coordinator | Identify overdue/unusable equipment | Due-date lookup and condition visibility |
| Borrowers - represented by fictional member IDs | Correct equipment allocation and return record | Validated member-linked loans/reservations; no borrower authentication claimed |

Expected benefits are fewer conflicting allocations, traceable due dates/conditions, and reduced need to repeat details in multi-turn requests. These are intended benefits, not measured operational improvements at a real library.

### 3. Scope and boundaries

**In scope:** copy inventory, date-specific availability, reservations/cancellation, lending/due dates, returns, condition restrictions/visibility, overdue lookup, supported intent/slot handling, clarification/context, validation, persistence, and accurate failure reporting.

**Out of scope:** physical handover, real personal datasets, payments/fines, authentication/authorization roles, production-scale multi-site operations, unrestricted natural language, real notification sends, analytics and maintenance retrieval. The last two are future proposal directions, not Phase I implementation requirements.

Seed data is synthetic: five equipment types, two copies per type, and members M001/M002. Actual SQLite writes are real prototype operations; synthetic data does not mean simulated execution.

### 4. Business policies

| Policy | Definition / rationale |
| --- | --- |
| Identity | Equipment type and physical copy are distinct; quantity is derived from copy rows |
| Condition | Good is allocatable; Damaged and Under repair are unavailable |
| Loan | One open loan per copy; default 7 days; accepted duration 1-30 days |
| Reservation | Copy/member must exist; start cannot be past; end must be on/after start |
| Dates | Inclusive endpoints: an ending date shared with another start conflicts |
| Open loans | Block new reservations until actual return, even if a proposed booking starts after due date; conservative against late return |
| Checkout vs booking | Reject incompatible bookings; an eligible same-member booking covering the loan may be fulfilled atomically |
| Return | Close active loan and update condition in the same transaction |
| Overdue | Open loan is overdue when due_date is earlier than the clock; not on due date itself |
| Conversation | Ask for missing fields; use same session for continuation; explicit reset abandons pending request |
| Success | Confirm only committed actions; preserve truthful outcome if later session cleanup fails |

These specify intended acceptance. Current limitations, including missing condition-listing interface and cleanup-failure risk, must remain visible in D3/D4 until resolved.

### 5. Measurable objectives and requirements

Targets below are project acceptance targets, not additional official grading thresholds. Verify them using actual results in D4.

| ID | Requirement | Measurable acceptance | System capability |
| --- | --- | --- | --- |
| FR01 | Inventory | Correct total/available counts for all five seeded types | Inventory and persistence |
| FR02 | Date-specific availability | Correct counts for before/during/after booking and inclusive boundaries | Inventory and persistence |
| FR03 | Loan and due date | Valid checkout persists exactly one open loan with calculated due date | Lending and due dates |
| FR04 | Duplicate prevention | Every designated second-open-loan attempt rejected without extra row | Lending and due dates |
| FR05 | Reservation lifecycle | Valid creation/cancellation persists correct record/status | Reservations and dialogue |
| FR06 | Conflict prevention | All designated overlapping/incompatible allocations rejected without invalid write | Reservation and checkout transactions |
| FR07 | Return | Loan closure and condition update both persist or both roll back | Returns and conditions |
| FR08 | Conditions | Damaged/repair copies identifiable and rejected by allocation workflows | Condition policy and allocation checks |
| FR09 | Overdue | Correct before/on/after due-date results; returned loans excluded | Lending and due dates |
| FR10 | Conversation | Multi-turn fixture reuses supplied copy/member without repeated questions | Dialogue state and session persistence |
| FR11 | Failure/recovery | Designated invalid/backend cases do not crash or falsely confirm; correction path documented | Domain errors and response generation |

FR05 includes cancellation as selected project scope; cancellation is not individually named in Appendix A. All required scenarios must pass against backend state, not reply wording alone.

### 6. Conversational use-case table

The following are expected outputs, not newly measured results. Use a fresh synthetic database and fixed clock 2026-01-10. Scenario ordering/preconditions are explicit. For live operation use dates in the future.

| ID | Preconditions | Example user input | Expected behavior and output | Success criteria |
| --- | --- | --- | --- | --- |
| UC01 Inventory | Fresh seed | How many projectors are available? | Projector: 2 available out of 2 total for 2026-01-10 to 2026-01-10. | Count agrees with two Good unallocated copies |
| UC02 Reservation | P01-1 free | Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22 | Confirm reservation ID, copy, member, dates | Exactly one active row; interval availability decreases |
| UC03 Conflict | UC02 booking exists | Reserve P01-1 for M002 from 2026-01-21 to 2026-01-23 | Could not complete the request: P01-1 already has a reservation in that period. | Existing booking unchanged; no conflicting row |
| UC04 Lending | C01-1 free/Good | Lend C01-1 to M001 for 2 days | Confirm loan ID and due 2026-01-12 | Exactly one open loan; correct member/due date |
| UC05 Overdue | UC04 loan remains open; clock 2026-01-13 | Show overdue loans | C01-1 lent to M001, due 2026-01-12 | Loan listed after, not on, due date |
| UC06 Damaged return | UC04 loan open; clock 2026-01-13 | Return C01-1 damaged | Return recorded for C01-1. Condition: Damaged. | Loan closes and copy condition changes atomically |
| UC07 Restricted relending | UC06 complete | Lend C01-1 to M002 | Could not complete the request: C01-1 is damaged and cannot be lent. | No new loan; damage remains recorded |
| UC08 Multi-turn | R01-1 free; same session | Reserve R01-1 / M001 / 2026-01-24 / 2026-01-26 | Ask member, start, end; then confirm R01-1/M001/date range | Earlier fields reused correctly with no repetition |
| UC09 Cancellation | UC02 booking ID known | Cancel reservation 1 | Reservation 1 cancelled. | Status cancelled; dates available absent other restrictions |
| UC10 Invalid member | Fresh free P01-2 | Lend P01-2 to M999 | Could not complete the request: Member M999 does not exist. | No loan created; no false success |

IDs in examples assume the stated fresh database/order. Do not assume ID 1 against a reused database. UC09 is separate from the demo transcript until actually executed. Condition listing is required under FR08 but no working conversational listing is claimed; D3/D4 record this gap.

### 7. Scope flow and future direction

```mermaid
flowchart LR
    Request[Staff request] --> Clarify[Identify intent and collect missing fields]
    Clarify --> Validate[Validate identity, dates, conditions, conflicts]
    Validate -->|Valid| Commit[Commit actual operation]
    Validate -->|Invalid| Failure[Explain failure or request correction]
    Commit --> Outcome[Reply with confirmed result]
    Failure --> Clarify
```

**Future-extension proposal:** richer reservation conversations, usage analytics, maintenance-history retrieval, and notification tools. These are future product directions; detailed Phase II requirements await the future assignment and faculty approval.

### 8. Approval and evidence register

| Item | Current status | Required closure |
| --- | --- | --- |
| Assigned domain | Verified in supplied Appendix A | Preserve source reference |
| Team scope approval | Not verified | Add faculty/Taxila approval reference and approved date/scope |
| Use-case specification | Prepared here | Reconcile any faculty changes and final actual outputs |
| Execution evidence | See D3/D4 | Fresh final-release Prayogshala run and screenshots |
| Ownership | Agreed functional split | D5 authentic contribution evidence |


---

## D2 - Architecture and Design

### 1. Architectural scope and design principles

The coordinator is a conversational transactional application for library staff. Its core decisions are whether a physical copy may be reserved or lent, which information is missing from a request, what changes a return makes, and whether an open loan is overdue.

The design uses a **modular monolith**: interface adapters, dialogue handling, domain capabilities, and persistence run in one Python application. The component boundaries below are logical responsibilities. In the current implementation several share `app/conversation.py` and `app/library.py`; they are not independently deployed services. The `app/app/` tree is an alternate implementation that the documented outer entry points do not invoke.

Design principles:

- Physical-copy records are authoritative; quantities and availability are derived.
- Intent recognition prepares a command; domain rules decide whether it is valid.
- Missing fields trigger clarification before a domain write.
- Allocation checks and their writes belong to the same transaction.
- Return closure and condition update commit together.
- User-facing completion must reflect the actual committed outcome.

The architecture defines the intended Phase I product. The implementation-status table identifies incomplete requirements; a design diagram is not a claim that a missing function has been delivered.

### 2. Level 1 - System context

```mermaid
flowchart LR
    Staff["Library lending-desk staff"] -->|"Check availability; reserve; lend; record returns; find overdue items"| Coordinator["Community-library equipment lending and return coordinator"]
    Coordinator -->|"Availability, clarification questions, confirmations, due dates, condition and failure information"| Staff
```

**Figure D2-1. System context.** Lending-desk staff are the direct software users. A library coordinator may perform these same staff operations; no separate privileged role is implemented. Borrowers are represented in records and interact with staff, rather than with an authenticated borrower portal. There is no external system dependency in the Phase I runtime. SQLite is internal and is introduced at Level 2. The boundary contains the equipment coordination product; its internal storage appears in the next view.

### 3. Level 2 - Runtime containers and technology boundaries

```mermaid
flowchart TB
    Staff["Library staff"]
    Terminal["Terminal client"]
    HTTP["HTTP client"]
    Staff --> Terminal
    Staff --> HTTP
    subgraph System["Community-library equipment lending and return coordinator"]
        CLI["Interactive CLI adapter - Python"]
        API["HTTP adapter - FastAPI on Uvicorn"]
        Application["Coordinator application - dialogue and domain functions"]
        DB[("SQLite - equipment, copies, members, reservations, loans, sessions")]
        CLI -->|"Session ID and message"| Application
        API -->|"POST /chat: session ID and message"| Application
        API -->|"GET /inventory: date interval"| Application
        Application <-->|"Parameterized reads and transactional writes"| DB
    end
    Terminal <-->|"Text input and reply"| CLI
    HTTP <-->|"HTTP JSON requests and responses"| API
```

**Figure D2-2. Container view.** Terminal and HTTP clients are access channels. The CLI adapter or Uvicorn-hosted API loads the shared Python application; the application box is an in-process code boundary, not an additional network service. SQLite is an embedded persistent store accessed by that process. No browser UI, model server, message broker, notification provider or separate analytics platform is claimed.

Deployment requires Python, writable database storage, and FastAPI/Uvicorn only when HTTP access is used. The same architecture can run in a local environment or BITS Prayogshala. Environment/version verification is reported in D3/D4 rather than modeled as application behavior.

### 4. Level 3 - Application components

```mermaid
flowchart TB
    Adapter["CLI or HTTP adapter"] --> Conversation["Conversation controller"]
    Conversation --> Intent["Intent recognition"]
    Conversation --> Extract["Entity and date extraction"]
    Conversation <-->|"Load and persist pending intent and slots"| Session["Session state access"]
    Intent --> Dialogue["Dialogue policy and slot completion"]
    Extract --> Dialogue
    Dialogue -->|"Missing required fields"| Response["Response generation"]
    Dialogue -->|"Complete command"| Dispatch["Domain dispatcher"]
    Dispatch --> Inventory["Inventory and availability"]
    Dispatch --> Reservation["Reservation lifecycle"]
    Dispatch --> Lending["Lending and overdue queries"]
    Dispatch --> Returns["Returns and condition validation"]
    Inventory --> Store["SQLite access and transaction handling"]
    Reservation --> Store
    Lending --> Store
    Returns --> Store
    Session --> Store
    Store --> DB[("Coordinator records")]
    Inventory --> Response
    Reservation --> Response
    Lending --> Response
    Returns --> Response
    Response --> Reply["Reply returned to staff"]
```

**Figure D2-3. Component view.** Domain components are actual coordinator capabilities. The session component stores context, not a complete chat history. Response generation consumes a known result or error and formats staff-facing text. The direct inventory HTTP endpoint bypasses dialogue and calls the same inventory capability. Damaged-copy listing is part of the required condition capability but remains absent from the current interface, as recorded below and in D4.

### 5. User-to-response pipeline and data contract

```mermaid
flowchart TD
    Input["Staff message and session ID"] --> Boundary["Check input type and nonempty content"]
    Boundary --> Load["Load this session's pending request"]
    Load --> Parse["Recognize intent and extract IDs, dates, duration, condition"]
    Parse --> Merge["Apply intent policy and merge supplied fields"]
    Merge --> Complete{"Required fields complete?"}
    Complete -->|"No"| Save["Persist fields already supplied"]
    Save --> Ask["Ask for the next missing field"]
    Complete -->|"Yes"| Validate["Validate domain records and business constraints"]
    Validate -->|"Read request"| Query["Query inventory or overdue records"]
    Validate -->|"Valid write request"| Write["Perform operation in one domain transaction"]
    Validate -->|"Invalid or conflicting"| Error["Return a specific domain error"]
    Write --> Outcome["Return committed operation identifier and state"]
    Query --> Format["Format result"]
    Outcome --> Format
    Error --> Format
    Format --> Finish["Finish request and manage session state"]
    Finish --> Reply["Reply to staff"]
```

**Figure D2-4. Request-processing pipeline.** Domain validation for an allocation is performed using state read inside its write transaction. Parsing does not authorize an allocation. For incomplete requests only session fields are saved; no reservation or loan is created. The current controller clears state after a domain error and may lose correction context. Domain commit and session clearing are separate writes; the post-commit reporting limitation is documented in D4.

| Intent | Required fields | Default / validation | Result |
| --- | --- | --- | --- |
| inventory | Optional equipment type, start/end | Today if absent; end on/after start | Counts per equipment type |
| reserve | copy_id, member_id, start, end | Existing records, future/nonpast start, Good condition, no conflict | Reservation ID and interval |
| lend | copy_id, member_id | Default 7 days; 1-30; Good condition, no open loan/incompatible reservation | Loan ID and due date |
| return | copy_id, condition | Active loan; Good/Damaged/Under repair | Closed loan and return condition |
| overdue | No user field | Compare against application clock | Open overdue loans |
| cancel_reservation | reservation_id | Active reservation required | Cancelled status |
| reset | No field | Clear pending request | Acknowledgement without a domain allocation |

Current extraction supports explicit IDs and ISO dates using regular expressions. It normalizes ID case and recognized condition text. Semantic dates and domain rules are validated separately. Broad natural-language understanding or a statistical intent classifier is not claimed.

### 6. Inventory and reservation algorithm

For requested inclusive interval `[start, end]`, a copy is available when:

`condition == Good AND no open loan AND no active reservation where reservation.start <= end AND reservation.end >= start`.

Total equipment quantity is the number of its copy rows, independent of availability. An open loan blocks a new reservation until actual return, even for a later requested period; this is the prototype's conservative late-return policy.

```mermaid
flowchart TD
    Request["Reservation: copy, member, start, end"] --> Dates{"Valid dates; start not past; end >= start?"}
    Dates -->|"No"| Reject["Reject without booking"]
    Dates -->|"Yes"| Begin["Begin immediate transaction"]
    Begin --> Identity{"Copy and member exist?"}
    Identity -->|"No"| Rollback["Rollback and return specific failure"]
    Identity -->|"Yes"| Condition{"Copy condition is Good?"}
    Condition -->|"No"| Rollback
    Condition -->|"Yes"| OpenLoan{"Any open loan for this copy?"}
    OpenLoan -->|"Yes"| Rollback
    OpenLoan -->|"No"| Overlap{"Inclusive overlap with active reservation?"}
    Overlap -->|"Yes"| Rollback
    Overlap -->|"No"| Insert["Insert active reservation"]
    Insert --> Commit["Commit then confirm reservation ID"]
```

**Figure D2-5. Reservation decision flow.** Validation failures before a transaction create no booking. Failures within the transaction roll back. Cancellation updates an active reservation to cancelled; availability then ignores it. Booking does not itself create a loan or perform checkout.

### 7. Lending, due dates and overdue behavior

```mermaid
flowchart TD
    Request["Checkout: copy, member, duration"] --> Duration{"Whole days within 1-30?"}
    Duration -->|"No"| Error["Reject with duration error"]
    Duration -->|"Yes"| Due["due_date = checkout_date + duration"]
    Due --> Begin["Begin immediate transaction"]
    Begin --> Validate{"Existing member and Good copy; no open loan?"}
    Validate -->|"No"| Rollback["Rollback and explain rejection"]
    Validate -->|"Yes"| Bookings{"Overlapping active reservations?"}
    Bookings -->|"None"| Loan["Insert one open loan"]
    Bookings -->|"All compatible with member and full loan interval"| Fulfill["Insert loan and fulfill eligible booking"]
    Bookings -->|"Any incompatible booking"| Rollback
    Loan --> Commit["Commit then confirm ID and due date"]
    Fulfill --> Commit
```

**Figure D2-6. Checkout flow.** A compatible own booking belongs to the same member and covers the complete inclusive loan interval. The partial unique index also prevents a second open loan per copy. Overdue is a derived query: `returned_date IS NULL AND due_date < today`. A due loan is not overdue on the due date and a returned loan is excluded.

### 8. Return and condition transaction

```mermaid
sequenceDiagram
    actor Staff
    participant Dialogue as Conversation controller
    participant Return as Return and condition logic
    participant DB as SQLite
    Staff->>Dialogue: Return C01-1 damaged
    Dialogue->>Return: copy_id, condition, return date
    Return->>Return: Validate supported condition
    Return->>DB: BEGIN IMMEDIATE and find open loan
    alt No open loan
        DB-->>Return: No matching row
        Return->>DB: Rollback
        Return-->>Dialogue: No active loan error
        Dialogue-->>Staff: Return rejected
    else Open loan exists
        Return->>DB: Set returned_date and return_condition
        Return->>DB: Update copy condition to Damaged
        alt Both writes succeed
            Return->>DB: COMMIT
            Return-->>Dialogue: Closed loan ID and Damaged condition
            Dialogue-->>Staff: Return recorded with condition
        else Storage failure before commit
            Return->>DB: ROLLBACK
            Return-->>Dialogue: Return failed
            Dialogue-->>Staff: Failure without false confirmation
        end
    end
```

**Figure D2-7. Atomic return sequence.** Loan closure and current copy condition change together. A damaged or under-repair copy remains in inventory but is excluded from allocation. The current code implements the transaction; failure-injection proof and staff-facing condition listing remain incomplete. Repair completion is outside the implemented workflow.

### 9. Equipment state: condition and allocation are separate

```mermaid
stateDiagram-v2
    state "Copy condition" as Condition {
        [*] --> Good
        Good --> Good: Return in good condition
        Good --> Damaged: Return damaged
        Good --> UnderRepair: Return under repair
    }
    state "Derived allocation for a requested interval" as Allocation {
        [*] --> Available
        Available --> Reserved: Create overlapping booking
        Reserved --> Available: Cancel booking when no other restriction
        Available --> OnLoan: Checkout
        Reserved --> OnLoan: Eligible own booking fulfilled
        OnLoan --> Available: Good return with no other restriction
        OnLoan --> UnavailableCondition: Damaged or repair return
    }
```

**Figure D2-8. Equipment state model.** Copy condition is persisted; allocation states are derived from condition, open loans, and the requested reservation interval, not stored as a single status column. These views are orthogonal: a Good copy may still be reserved or on loan. Existing future reservations may remain active after a damaged return, but condition restrictions still prevent checkout. No implemented transition from Damaged/Under repair back to Good is claimed.

### 10. Data model and integrity

```mermaid
erDiagram
    EQUIPMENT ||--o{ COPIES : has
    COPIES ||--o{ LOANS : loan_history
    MEMBERS ||--o{ LOANS : borrows
    COPIES ||--o{ RESERVATIONS : reservation_history
    MEMBERS ||--o{ RESERVATIONS : books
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

**Figure D2-9. Entity relationships.** Sessions are not authenticated member identities and have no fabricated member foreign key. Equipment names are unique; copy IDs identify individual units. Foreign keys are enabled per connection. Condition and reservation status checks restrict stored values. Dates are stored as ISO text for ordered comparison. Reservation date ordering is checked in schema/domain; not every application date rule is a database constraint.

The `connect` context manager commits successful operations and rolls back exceptions. Mutation functions use `BEGIN IMMEDIATE` before state-dependent allocation/return checks. This prevents two writers from independently passing the same conflict check. It does not prove production load performance or eliminate all application error paths.

### 11. Dialogue state and multi-turn behavior

Example persisted pending state:

```json
{"intent":"reserve","slots":{"copy_id":"R01-1","member_id":"M001","start":"2026-01-24"}}
```

The next missing field is `end`; the staff member should not need to repeat the copy, member or start. Session IDs isolate pending requests, not authenticated people. Full transcript memory is not stored.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Collecting: Recognized request lacks fields
    Idle --> Executing: Complete request
    Idle --> Idle: Unsupported request returns help
    Collecting --> Collecting: Merge next field and ask next question
    Collecting --> Collecting: Different intent replaces pending request
    Collecting --> Executing: Required fields complete
    Collecting --> Idle: Reset
    Executing --> Idle: Return result or domain error and clear state
```

**Figure D2-10. Current dialogue lifecycle.** Earlier fields survive ordinary clarification turns. The existing controller clears them after a domain error, so a date-only correction then fails to resume. Retaining valid slots through correction is an intended usability improvement, not a verified current behavior. The controller also writes session cleanup separately after a domain commit; the false-no-change risk remains disclosed in D4.

### 12. Module interfaces and implementation mapping

| Product component | Public contract / output | Current implementation | Failure semantics |
| --- | --- | --- | --- |
| Conversation controller | reply(session_id, message, path, today) -> text | app/conversation.py | Clarification, domain failure, or formatted result; SQLite catch has documented limitation |
| Intent and entity handling | Message -> intent and typed candidate slots | _intent, _extract, _equipment_name | Unknown action returns help; semantic validation is downstream |
| Session access | session_id -> JSON intent/slots; save/clear | _save and session query in conversation.py | Per-session persistence; malformed state policy not fully hardened |
| Inventory | list_inventory(path, start, end) -> counts | app/library.py | Invalid interval raises LibraryError |
| Reservations | reserve -> ID; cancel_reservation -> completion | app/library.py | Invalid identity/date/condition/conflict raises LibraryError |
| Lending | lend -> loan_id, due_date | app/library.py | Invalid identity/duration, open loan, condition or booking conflict rejected |
| Overdue | overdue(path, today) -> open overdue rows | app/library.py | Strict due-date boundary |
| Returns | return_copy -> loan_id, condition | app/library.py | No active loan or invalid condition rejected; transactional writes |
| Persistence | connect, initialize, seed_demo | app/database.py | Commit/rollback, foreign keys, schema and synthetic records |
| Condition issue query | Intended: copy ID/type/condition for unusable copies | Not implemented | No working listing endpoint/intent claimed |

These are software interfaces, not ownership assignments. D5 separately maps individual responsibilities to the functions.

### 13. External interface contracts

| Interface | Input | Response | Boundary validation |
| --- | --- | --- | --- |
| CLI | Staff text; quit/exit; reset | Reply text | Empty request handled by conversation; EOF/interrupt handled by CLI |
| POST /chat | JSON session_id and message | JSON reply string | session_id length 1-100; message length 1-1000 through Pydantic |
| GET /inventory | Optional ISO start/end query parameters | Counts, or error object on domain validation failure | Domain interval parsing; no redesigned HTTP status policy claimed |

No separate reserve/lend/return HTTP routes are currently exposed; these actions use `/chat`. Each incomplete turn uses the same session ID. Business errors can be conveyed inside the reply, so an HTTP 200 alone is not proof that a requested allocation succeeded. Verify the reply and persisted domain state.

### 14. Technology selection and tradeoffs

| Choice | Why it suits this coordinator | Tradeoff |
| --- | --- | --- |
| Python | Shared implementation for text interaction, date rules, SQLite and tests | Record supported versions and dependencies |
| Explicit intent/slot rules | Inspectable, bounded transactional requests without generated action arguments | Limited phrasing; ambiguity/correction must be tested |
| Deterministic response templates | IDs/dates/results come from known backend outcomes | Less fluent than unrestricted generation |
| SQLite | Local durability, constraints and atomic allocation/return operations | Single-file writer constraints; no distributed scale claim |
| Persisted JSON slots | Continue incomplete requests across turns | One pending intent; no transcript memory or authentication |
| CLI and FastAPI | Minimal interactive access plus callable service | API requires verified installed packages/server setup |
| Copy-level inventory | Accurate physical-unit allocation and condition history | More records and joins than a quantity-only counter |

No model, embeddings, retrieval index, quantization or model inference batch is used. Model configuration fields are not applicable. Input normalization, regex intent/entity handling, dialogue state, domain logic, storage and response generation collectively implement the conversational pipeline.

### 15. Design-to-implementation status

| Design capability | Status at measured baseline |
| --- | --- |
| Inventory, reservations/cancellation, lending/due dates, returns/condition restriction, overdue | Implemented in outer application; selected paths locally executed in D3/D4 |
| Basic clarification and retained context across ordinary turns | Implemented and locally executed |
| Standalone damaged/repair copy listing | Intended Phase I capability; not implemented |
| Context-preserving correction after validation failure | Intended improvement; currently fails diagnostic probe |
| Commit-aware outcome after session cleanup failure | Required reliability property; current risk unresolved |
| Shared helper/module extraction and canonical tree consolidation | Internal implementation improvements, not extra user capabilities |

The diagrams describe the coordinator and its data/behavior. Measured results and open limitations are reported in D3/D4; neither the design narrative nor a diagram substitutes for execution evidence.


---

## D3 - Working Core Implementation

**D3 acceptance evidence:** executable source, startup command, integrated components, at least five working use-case transcripts, substantive original implementation explanation, and demonstration. Source: assignment Section 4, page 2.

### 1. Execution baseline and provenance

A fresh local run was collected for this document using the outer `app/` implementation. Source under `app/` and `tests/` had no tracked differences from HEAD during collection. This establishes source/version association, not member authorship or final submission readiness.

| Field | Actual local value |
| --- | --- |
| Evidence date | 10 December 2026, Asia/Calcutta; machine UTC timestamp preserved in manifest |
| Baseline commit | cc942b76f6512d0c3bfb65555c6a3cef64d6093e |
| Platform | Windows 11, build 26200 |
| Python | 3.12.0 |
| SQLite | 3.42.0 |
| Installed FastAPI / Uvicorn | 0.139.2 / 0.51.0; presence only, HTTP server not exercised in this run |
| Fixture clock | 2026-01-10; overdue/return fixture advances to 2026-01-13 |
| Data isolation | Fresh temporary databases; live community_lib.db not used by evidence collection |
| Existing suite | 10 tests passed, exit 0, one run; 2.220 seconds reported by unittest |
| Demo | app.demo completed, exit 0; 11 user-message events |

Raw provenance, commands, source SHA-256 values and results: [environment manifest](evidence/environment_local.json), [unit-test output](evidence/unittest_local.txt), [demo output](evidence/demo_local.txt), [supplementary probe output](evidence/conversation_probes_local.json).

This is local evidence, not BITS Prayogshala evidence. Dependency pins were not installed/verified as part of this run. The installed versions differ from requirements.txt; do not label this a clean dependency reproduction.

### 2. Executable source and implementation responsibilities

| Source | Substantive behavior | Assigned capability |
| --- | --- | --- |
| [database.py](../../app/database.py) | Schema, foreign keys, partial loan index, transactional context manager, synthetic idempotent seed | M01 |
| [library.py](../../app/library.py) | Availability joins; atomic reservation/loan conflict checks; return/condition writes; overdue and cancellation | M01-M04 by function |
| [conversation.py](../../app/conversation.py) | Intent patterns, slot extraction, missing-field questions, SQLite session state, deterministic responses | M02 |
| [cli.py](../../app/cli.py) | Seed and interactive text loop with quit/reset behavior | Supporting integration |
| [main.py](../../app/main.py) | FastAPI/Pydantic request adapter and inventory endpoint | M04 supporting |
| [demo.py](../../app/demo.py) | Fixed-clock synthetic end-to-end transcripts using temporary storage | All owners; M03 coordination |
| [test_library.py](../../tests/test_library.py) | Functional/negative tests and persisted-state assertions | Actual attribution to be verified in D5 |

The project implements database and dialogue logic rather than only configuring a hosted chatbot. This describes source contents; human authorship, AI assistance, and individual credit require the separate D5 evidence.

### 3. Setup, startup, and inputs

Run commands from repository root. Use the installed Python executable (`python` or `python3`) consistently.

```bash
# Standard-library interface and verification
python -B -m app.cli
python -B -m unittest discover -s tests -v
python -B -m app.demo

# Optional HTTP interface; first validate dependency installation
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Regenerate the supplementary local evidence bundle
python -B docs/submission/evidence/collect_local_evidence.py
```

`app.cli` seeds community_lib.db and provides the interactive interface. It uses the current system date for live operation. Use future dates for live reservation examples, such as 2027-01-20 to 2027-01-22, and reassess them at demonstration time. Fixed historical dates below are valid only because the demo injects its test clock.

Example HTTP request, not a new measured HTTP result:

```http
POST /chat
Content-Type: application/json

{"session_id":"demo-1","message":"How many projectors are available?"}
```

Expected response shape is `{"reply":"..."}`. `GET /inventory?start=2027-01-20&end=2027-01-22` supplies ISO date parameters. FastAPI interactive documentation is available at `/docs` when the service is running. No external API keys or model prerequisites are required.

Do not delete or overwrite a populated live database for setup. Use the temp-backed demo/test harness for repeatable cases. If a live demonstration reset is needed, prepare a dedicated disposable database and document its lifecycle.

### 4. Demonstrated equipment workflow

```mermaid
flowchart LR
    Free["Copy is Good and available"] --> Reserve["Reserve projector for a date interval"]
    Reserve --> Conflict["Reject overlapping request for the same projector"]
    Free --> Checkout["Lend a free camera for two days"]
    Checkout --> Due["Camera remains unreturned after due date"]
    Due --> Overdue["Identify the overdue camera loan"]
    Overdue --> Return["Record damaged camera return"]
    Return --> Block["Reject another checkout of the damaged camera"]
```

**Figure D3-1. Working coordinator scenarios.** The projector reservation and camera loan are separate copy histories in the actual transcript. A reservation prevents overlap; an unreturned camera becomes overdue; its damaged return closes the loan but prevents relending. The demonstration also includes a four-turn booking that reuses supplied fields. Exact fixture dates and messages are preserved below.

### 5. Actual working conversation transcripts

The following is copied from the newly collected [raw demo output](evidence/demo_local.txt). It supplies more than five use cases and the required multi-turn context example. IDs are local to this fresh demo fixture; they are not globally stable.

```text
[inventory; clock=2026-01-10] User: How many projectors are available?
Assistant: Projector: 2 available out of 2 total for 2026-01-10 to 2026-01-10.

[reservation; clock=2026-01-10] User: Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22
Assistant: Reservation 1 confirmed: P01-1 for M001 from 2026-01-20 to 2026-01-22.

[conflict; clock=2026-01-10] User: Reserve P01-1 for M002 from 2026-01-21 to 2026-01-23
Assistant: Could not complete the request: P01-1 already has a reservation in that period.

[lending; clock=2026-01-10] User: Lend C01-1 to M001 for 2 days
Assistant: Loan 1 recorded: C01-1 lent to M001. Due 2026-01-12.

[overdue; clock=2026-01-13] User: Show overdue loans
Assistant: C01-1 lent to M001, due 2026-01-12

[return; clock=2026-01-13] User: Return C01-1 damaged
Assistant: Return recorded for C01-1. Condition: Damaged.

[damage check; clock=2026-01-13] User: Lend C01-1 to M002
Assistant: Could not complete the request: C01-1 is damaged and cannot be lent.

[multi-turn; clock=2026-01-10] User: Reserve R01-1
Assistant: What is the member ID?

[multi-turn; clock=2026-01-10] User: M001
Assistant: What start date? Use YYYY-MM-DD.

[multi-turn; clock=2026-01-10] User: 2026-01-24
Assistant: What end date? Use YYYY-MM-DD.

[multi-turn; clock=2026-01-10] User: 2026-01-26
Assistant: Reservation 2 confirmed: R01-1 for M001 from 2026-01-24 to 2026-01-26.


```

### 6. Current functional coverage and implementation gaps

| Capability | Current evidence | Remaining work |
| --- | --- | --- |
| Inventory/reservation/lending/return/overdue | Fresh demo and existing tests execute locally | Final Prayogshala run/screenshots |
| Cancellation | Existing unit test passes; no separate demo transcript claimed | Owner execution in video |
| Multi-turn context | Earlier copy/member reused in demo/test | Broader correction/intent tests |
| Condition restrictions | Damage recorded; relending rejected | Staff-facing damaged/repair listing is absent |
| Invalid member and restart recovery | Supplementary actual replies in D4 | Recovery without repeating whole request is limited |
| HTTP/interactive startup | Source and commands documented | Fresh server smoke test and real startup capture pending |
| Nested conversation modules | Present in repository | Consolidation/integration pending; no new-path evidence claimed |
| Commit after cleanup failure | Static risk | Preserve commit outcome and add failure-injection verification |

### 7. Prayogshala and demonstration evidence still required

| Evidence ID | Capture | Status |
| --- | --- | --- |
| P01 | Identifiable Prayogshala environment, versions, checkout SHA | Pending |
| P02 | Application/server startup with exact command | Pending |
| P03 | Five or more scenarios with actual output | Local baseline available; Prayogshala capture pending |
| P04 | Multi-turn and graceful failure/recovery | Local baseline available; Prayogshala capture pending |
| P05 | Tests and persisted-state checks | Local baseline available; Prayogshala capture pending |
| V01 | Institutional-access Stream demonstration with four presenters | Pending |

The existing screenshot in docs/img.png is not relabeled as fresh verified Prayogshala evidence. Retain only evidence whose environment and execution the team can establish.


---

## D4 - Initial Tests and Limitations

**D4 acceptance evidence:** expected/actual functional results, five or more scenario tests, two or more negative/edge tests, logs/screenshots, ambiguity/clarification/context evaluation, one multi-turn reuse case, graceful recovery, truthful action status, defects, and constraints. Source: assignment Section 4, page 2.

### 1. Method and reproducibility

Tests use temporary SQLite databases seeded with synthetic records and an injected clock of 2026-01-10. Existing test methods start with a fresh fixture each time. The supplementary conversation probe uses a separate fresh fixture and interleaves sessions deliberately. The demo advances its clock for overdue/return cases. No production database, external action, or model inference is involved.

Run the [evidence collector](evidence/collect_local_evidence.py) from repository root as shown in D3. It invokes the existing suite/demo, captures stdout/stderr, records versions/commit/source hashes, and saves supplementary conversation replies and database rows. It does not modify application code. Its two gap booleans are diagnostic indicators, not acceptance tests proving general support. Inspect actual replies and records when interpreting them.

**Measured environment and date:** D3 provenance table and [manifest](evidence/environment_local.json). One local run, not repeated performance measurement. The current run is not a clean dependency install and not a Prayogshala run.

### 2. Existing test table - expected versus actual

All rows below were executed in the fresh local suite. Exact names map to [test_library.py](../../tests/test_library.py) and [raw output](evidence/unittest_local.txt). Passing means the existing assertions passed; it does not imply untested dimensions were covered.

| ID / method suffix | Requirement / scenario | Expected | Actual local result |
| --- | --- | --- | --- |
| T01 inventory_counts_physical_copies | FR01 / UC01 | Projector total/available 2/2; five types | Pass; assertions matched |
| T02 lending_blocks_second_loan_then_return_releases_copy | FR03/04/07 | Due 2026-01-17 for 7 days; duplicate rejected; Good return restores 2 available | Pass |
| T03 damaged_return_cannot_be_lent | FR07/08 / UC06-07 | Damage persists; relending rejected; camera availability 1 | Pass |
| T04 reservation_conflict_and_nonoverlapping_dates | FR02/05/06 / UC02-03 | Shared-endpoint overlap rejected; next-day booking accepted; interval availability 1 | Pass |
| T05 reservation_blocks_conflicting_loan | FR06 | Incompatible loan rejected; loan count stays zero | Pass |
| T06 cancelled_reservation_releases_dates | FR05 / UC09 | Cancellation reply; same dates can be reserved again | Pass |
| T07 overdue_and_not_yet_overdue | FR09 / UC05 | No overdue on Jan 12; S01-1 overdue Jan 13 | Pass |
| T08 multiturn_reservation_remembers_details | FR10 / UC08 | Ask member/start/end; confirm without repeating copy/member | Pass |
| T09 invalid_requests_do_not_claim_success | FR11 / UC10 | Empty input prompts; M999 and invalid date fail; zero loans/reservations | Pass |
| T10 unavailable_database_is_reported | FR11 | Missing parent directory yields failure, no crash | Pass |

Negative/edge evidence includes T03/T04/T05/T09/T10, exceeding the minimum two cases. T08 explicitly uses earlier supplied information. T10 does not prove the distinct post-commit cleanup-failure case; that risk remains open.

Raw suite output:

```text
test_cancelled_reservation_releases_dates (test_library.LibraryTests.test_cancelled_reservation_releases_dates) ... ok
test_damaged_return_cannot_be_lent (test_library.LibraryTests.test_damaged_return_cannot_be_lent) ... ok
test_invalid_requests_do_not_claim_success (test_library.LibraryTests.test_invalid_requests_do_not_claim_success) ... ok
test_inventory_counts_physical_copies (test_library.LibraryTests.test_inventory_counts_physical_copies) ... ok
test_lending_blocks_second_loan_then_return_releases_copy (test_library.LibraryTests.test_lending_blocks_second_loan_then_return_releases_copy) ... ok
test_multiturn_reservation_remembers_details (test_library.LibraryTests.test_multiturn_reservation_remembers_details) ... ok
test_overdue_and_not_yet_overdue (test_library.LibraryTests.test_overdue_and_not_yet_overdue) ... ok
test_reservation_blocks_conflicting_loan (test_library.LibraryTests.test_reservation_blocks_conflicting_loan) ... ok
test_reservation_conflict_and_nonoverlapping_dates (test_library.LibraryTests.test_reservation_conflict_and_nonoverlapping_dates) ... ok
test_unavailable_database_is_reported (test_library.LibraryTests.test_unavailable_database_is_reported) ... ok

----------------------------------------------------------------------
Ran 10 tests in 2.220s

OK

```

### 3. Conversational quality and graceful recovery

The following actual outputs come from [supplementary probe records](evidence/conversation_probes_local.json).

| ID | Input / method | Actual observation | Interpretation |
| --- | --- | --- | --- |
| CQ01 | Reserve a projector | Which copy ID do you want to reserve? | Appropriate clarification rather than guessing a physical copy; only this bounded ambiguity is evaluated |
| CQ02a | Lend P01-2 to M999 | Could not complete the request: Member M999 does not exist. | Invalid operation rejected without success claim |
| CQ02b | Then: Lend P01-2 to M001 for 2 days | Loan 1 recorded: P01-2 lent to M001. Due 2026-01-12. | Graceful recovery with a complete replacement request; one correct loan row exists |
| CQ03 | Interleave sessions A/B across copy, member, start, end | A confirms R01-1/M001; B confirms D01-1/M002; persisted rows match | Two pending workflows remain isolated and reuse their own context |
| GAP01 | Show damaged equipment | Generic help listing supported actions | Requested condition-listing capability absent; not counted as success |
| GAP02 | Past-date S01-1 booking, then date-only correction | First rejected; corrected dates receive generic help | Context cleared after domain failure; correction does not complete |

Actual recovery transcript:

```text
User: Lend P01-2 to M999
Assistant: Could not complete the request: Member M999 does not exist.
User: Lend P01-2 to M001 for 2 days
Assistant: Loan 1 recorded: P01-2 lent to M001. Due 2026-01-12.
```

This is a valid limited failure-to-success recovery, not evidence of context-preserving field correction. The latter is explicitly unsupported in GAP02. The demo/T08 is the positive multi-turn example: the user never repeats R01-1 or M001 while supplying dates.

### 4. Metrics and measured limits

Metrics are selected for allocation correctness and conversational behavior. Targets are project choices, not official numerical grade thresholds.

| Metric | Definition | Current evidence/result | Limit |
| --- | --- | --- | --- |
| Existing suite completion | Passing existing test methods / executed methods | 10/10 | Small functional suite, not all FR acceptance criteria |
| Supported core demo coverage | Observed scenario groups in demo | 8 groups, 11 turns | Includes correct rejection scenarios; not a statistical task-success benchmark |
| Basic multi-turn retention | Designated complete-context unit fixture succeeds | 1/1 fixture | No general memory/intent-switch claim |
| Supplementary clarification | CQ01 asks a needed copy question | 1/1 designated probe | No broad ambiguity benchmark |
| Restart recovery | CQ02 invalid operation followed by valid full request | 1/1 designated sequence | Requires repeated full request |
| Interleaved session integrity | CQ03 creates both correct copy/member bookings | 1/1 two-session sequence | Not load/stress/security testing |
| Condition listing | GAP01 returns requested listing | 0/1 diagnostic | Functional gap |
| Context-preserving correction | GAP02 corrected dates complete earlier booking | 0/1 diagnostic | Recovery limitation |
| General intent accuracy | Correct intents over held-out labeled utterances | Not measured | Do not claim unrestricted NLP accuracy |
| Response latency | Repeated timed requests on stated workload | Not measured | Unittest duration is suite runtime, not response latency |

The four affirmative booleans across CQ01-CQ03 and the two negative diagnostics must not be collapsed into a broad quality percentage: they mix different properties and small selected cases. Do not infer missing criteria pass merely because 10/10 existing tests passed.

### 5. Action status semantics

| Status | Phase I meaning | Required wording/evidence |
| --- | --- | --- |
| Successful execution | Real committed SQLite operation | Confirm actual identifiers and state; verify persistence |
| Failed execution | Validation/conflict/storage failure | Explain failure; no false success; check rollback where applicable |
| Simulated execution | Explicit hypothetical action only | Must label simulation; seeded synthetic data alone is not simulation |
| Pending approval | Only an action actually awaiting a required authorization | Report pending and do not claim execution; current local prototype has no such workflow |

No external tool send or approval flow is invented for Phase I. If a domain write commits but later session cleanup fails, the application must retain the committed outcome; current generic database handling does not prove this and may misreport it.

### 6. Defects, gaps, and constraints

| ID | Finding and evidence | Impact / owner | Closure and verification |
| --- | --- | --- | --- |
| DF01 | Condition listing absent, reproduced GAP01 | Staff cannot explicitly list damaged/repair copies; M04, M02 exposure | Add copy-level listing; verify Good/Damaged/repair/empty cases |
| DF02 | Date-only correction loses context, reproduced GAP02 | Requires a new full request; M02 | Preserve valid slots with clear correction semantics; retest invalid-to-correct dates |
| DF03 | Two application trees; documented commands use outer version | Newer work bypassed; all owners, M04 adapter support | Consolidate; rerun complete suite/demo against one path |
| DF04 | Business commit precedes separate session save; generic error says no change | Possible false failure after real commit; static review, not reproduced | Domain outcome propagation and controlled cleanup-failure test; M02/M04, M01 storage |
| DF05 | No clean dependency install or fresh HTTP smoke test in this evidence run | HTTP reproducibility unverified; M04 with M03 setup support | Install verified pins in fresh environment; record valid/invalid HTTP results |
| DF06 | Return atomicity is implemented but rollback fault injection not in existing suite | Incomplete FR07 evidence; M04 | Inject failure between return writes in temp DB; assert both rolled back |
| DF07 | No proof of own-booking fulfillment/under-repair/return-repeat boundaries in current suite | Specific domain gaps; M03/M04 | Add targeted state-based tests |
| DF08 | No actual Prayogshala provenance capture for this release | Required institutional evidence incomplete; all owners | Run and capture P01-P05 |
| DF09 | No verified contribution/video/tag/scope approval | Submission evidence incomplete; D1/D5 | Complete final acceptance register |

Current architectural limits: bounded regex phrasing and ISO date support; one pending intent per session; no authenticated identity or role enforcement; conservative open-loan reservation blocking; no automated repair-completion workflow; no production-scale/concurrency load proof; no external notifications. Do not describe these future enhancements as Phase II grading requirements.

### 7. Evaluation conclusion

The measured coordinator correctly executes the selected inventory, allocation, return, overdue, clarification, and failure cases on synthetic fixtures. The unit suite passes, and the supplementary two-session case retains separate copy/member context. The measurements establish bounded behavior on the stated workload, not general conversational intelligence or deployment-scale reliability.

Two product behaviors remain incomplete: a staff-facing damaged/repair list and correction of an invalid reservation using only revised dates. Post-commit error reporting also needs targeted verification. These gaps are material to interpreting the results and remain visible rather than being counted as successful tests. Required Prayogshala evidence is not established by this local run.

---

## D5 - Member-Owned Implementation

**D5 acceptance evidence:** four real technical modules; files/functions, genuine commits, actual challenge/resolution; each member explains and runs their module in Microsoft Stream; a four-person matrix, time-coded video, and matching repository evidence. Source: assignment Section 4, page 3. The individual two-mark component is assessed separately for each member.

### 1. Team identification and evidence status

| Member named in existing report | Assigned module | Registration number | Coordinator |
| --- | --- | --- | --- |
| Choudhury Bhabani Prasad | M01 Equipment Inventory and Persistence | Pending official verification | Pending team confirmation |
| Alluri Pramod Kumar Reddy | M02 Conversational Reservations | Pending official verification | Pending team confirmation |
| S Syeed | M03 Lending and Due-Date Management | Pending official verification | Pending team confirmation |
| Savdesh Soni | M04 Returns and Equipment Condition Management | Pending official verification | Pending team confirmation |

Verify official numbers rather than treating institutional email addresses as verified registration records. The older report currently marks all four as coordinator; identify the actual coordinator before final export.

**Observed evidence:** visible HEAD history has five commits under one Git author identity, `pramod1235`. That observation does not prove or disprove other members' work, but it does not verify four separate contributions. The root contribution file contains placeholders, Stream link file contains instructions rather than a URL, and no local phase tag was found during this review. None is silently treated as completed evidence here.

### 2. Functional ownership statements

These statements assign planned delivery accountability. They are not signed assertions of historical authorship or proof of completed work. See [detailed contracts](../discovery/Group_66_A1_PhaseI_Module_Ownership_Contracts.md) for interfaces, exclusions, tests, and review responsibilities.

#### M01 - Bhabani: Equipment Inventory and Persistence

> I own the reliability of the equipment inventory and its persistence foundation. I am accountable for physical-copy identity, database constraints, repeatable seed data, and accurate date-specific availability. I will prove that inventory reflects committed loans, reservations, and equipment conditions, and provide documented database interfaces that preserve integrity. My delivery includes substantive code, state-based tests, documentation, Prayogshala execution, and attributable commits.

#### M02 - Pramod: Conversational Reservations

> I own the staff journey from a reservation request to an accurately confirmed, corrected, rejected, or cancelled booking. I am accountable for supported intent and entity handling, focused clarification, retained context, and transaction-safe reservation conflict prevention. I will integrate the lending and return capabilities through a shared dialogue contract while keeping their business decisions with their respective owners. My evidence will prove both conversational behavior and actual reservation state, including failure and recovery.

#### M03 - Syeed: Lending and Due-Date Management

> I own the equipment checkout and due-date lifecycle. I am accountable for validating borrowers and loan durations, preventing duplicate or reservation-incompatible loans, calculating due dates, and identifying overdue open loans. I will enforce allocation restrictions using current equipment condition and reservation state, and prove allowed and rejected checkouts against persisted records. My delivery includes tests, documented policies, authentic execution evidence, and an individual demonstration of the lending workflow.

#### M04 - Savdesh: Returns and Equipment Condition Management

> I own the equipment return and condition lifecycle. I am accountable for closing active loans and recording return condition atomically, ensuring damaged or under-repair copies remain unavailable, and making their condition visible to staff. I will define the condition eligibility contract used by reservation and lending checks, and prove correct and rejected transitions through persisted database state, automated tests, and a working conversational demonstration. My supporting API work will expose this capability without duplicating business rules.

### 3. Four-person implementation and evidence matrix

Function ownership below is the agreed assignment, not retrospective credit. References to proposed helpers/queries are explicitly future completion tasks within Phase I. Preserve existing history and record actual member work without manufactured commits.

| Member / module | Assigned files/functions | Tests and technical explanation | Actual commit evidence | Actual challenge/resolution | Actual video interval |
| --- | --- | --- | --- | --- | --- |
| Bhabani / M01 | database.py: connect, initialize, seed_demo; library.py: list_inventory; supporting session storage | Copy identity, derived counts, interval availability, constraints, persistence; M01 acceptance cases | Pending member-attributable verification; baseline SHA alone is insufficient | Pending actual member account backed by code/test evidence | Pending recording |
| Pramod / M02 | conversation.py: reply, _intent, _extract, _save; library.py: reserve, cancel_reservation; selected canonical dialogue modules after consolidation | Slot retention, clarification, correction policy, overlap transactions; M02 cases | Pending function/commit verification; observed author identity alone is insufficient | Pending actual member account | Pending recording |
| Syeed / M03 | library.py: lend, overdue, loan validation/own-booking fulfillment; supporting demo/regression workflow | Duration/due boundary, duplicate prevention, booking compatibility; M03 cases | Pending member-attributable verification | Pending actual member account | Pending recording |
| Savdesh / M04 | library.py: return_copy; proposed copy-level condition listing/eligibility contract; main.py/adapter support | Atomic close/condition, damage visibility, repeat rejection, rollback; M04 cases | Pending member-attributable verification | Pending actual member account | Pending recording |

Individual technical challenges and resolutions have not yet been supplied by the members. They are therefore unverified in this report; the measured system defects in D4 are not automatically attributed as any member's completed contribution.

### 4. Supporting responsibility and handoff table

| Work | Accountable owner | Required handoff |
| --- | --- | --- |
| Database/session persistence foundation | Bhabani | Connection/error semantics and session load/save/clear; Pramod supplies state schema |
| Shared dialogue and response integration | Pramod | Domain command/response contracts from all owners |
| Loan versus reservation eligibility | Syeed for checkout; Pramod for reservation policy | Read reservation state under the existing loan transaction |
| Condition eligibility and return lifecycle | Savdesh | M01 availability and M02/M03 allocation checks honor current condition |
| API validation and CLI/API wiring | Savdesh, supporting | One canonical conversation path; no duplicate domain SQL |
| Reproduction/demo/regression coordination | Syeed, supporting | Every owner supplies and executes their own cases |
| Final report and evidence reconciliation | Each owner for own module | All four verify matrix, source, commits and video agree |

Shared files require function-level evidence, not exclusive whole-file ownership claims.

### 5. Individual demonstration evidence

The required Microsoft Stream recording is not yet available. Actual presenter intervals, executed functions, technical challenges/resolutions and faculty playback verification therefore remain pending. The recording must be 12-20 minutes with all four members individually identified, explaining their decisions and running/testing their own implementation. No actual presenter timestamps or playback evidence are claimed.

| Member | Functional execution to evidence | Actual interval | Recording/evidence status |
| --- | --- | --- | --- |
| Bhabani | Inventory, requested dates, copy records and persistence constraints | Pending | No verified member execution supplied |
| Pramod | Multi-turn reservation, overlap rejection, cancellation and context behavior | Pending | No verified member execution supplied |
| Syeed | Checkout, duplicate prevention, due dates and overdue result | Pending | No verified member execution supplied |
| Savdesh | Return, condition persistence, allocation restriction and condition visibility | Pending | No verified member execution supplied; condition listing currently absent |

### 6. Repository and recording references

| Evidence | Current record |
| --- | --- |
| Repository | [Group 66 repository](https://github.com/Pramod1235/group66_library_assistant); origin observed, faculty access not verified |
| Measured source | cc942b76f6512d0c3bfb65555c6a3cef64d6093e; raw source hashes in local manifest |
| Phase snapshot | assignment-1 required; no local tag observed during review |
| Stream recording | Pending recording/upload and institutional/faculty playback verification |
| Contribution record | Assigned functions identified; actual commits and timestamps not yet verified |

### 7. Integrity declaration and AI assistance

The supplied brief permits AI assistance subject to course rules and accurate disclosure. Existing materials disclose AI drafting/review of initial implementation, tests, design and report. This combined document, diagrams and supplementary evidence collector were also prepared with AI assistance. The local execution outputs were actually captured; the documentary review is AI-assisted, not independent faculty/human approval.

Members must record meaningful tools, uses/prompts, generated components, human revisions and verification accurately. Document assistance without claiming human authorship of work they did not do. All credited code must be understood, tested and defensible.

Before final submission, all four members complete the contribution declaration requested by the brief:

| Member | Official registration number | Actual owned tasks/files | Verified commits/evidence | Signature/date |
| --- | --- | --- | --- | --- |
| Bhabani | Pending official verification | Final actual record pending | Pending | Pending member signature |
| Pramod | Pending official verification | Final actual record pending | Pending | Pending member signature |
| Syeed | Pending official verification | Final actual record pending | Pending | Pending member signature |
| Savdesh | Pending official verification | Final actual record pending | Pending | Pending member signature |

This table is intentionally unsigned. Do not sign on behalf of members or imply their acknowledgement has been obtained.


---

## Final Acceptance Register

### 1. Product and evidence status

| Area | System work described or measured | Evidence boundary |
| --- | --- | --- |
| Problem/use cases | Equipment coordination problem, rules, eleven requirements, ten scenarios | Scope approval reference not supplied |
| Architecture | Product context, runtime containers, logical components, domain algorithms, data/state and transaction sequences | Designed responsibilities mapped to code; incomplete capabilities labeled |
| Implementation | Shared CLI/API application; local tests and working transcripts | Clean install, interactive/API startup and institutional capture not established by this run |
| Evaluation | Ten passing tests and selected clarification/context/failure probes | Condition listing/correction gaps; targeted reliability cases remain unverified |
| Member implementation | Four functional modules and named responsibilities | Actual individual contributions/video evidence not yet certified |

### 2. Outstanding evidence and limitations

This report remains a technical draft rather than a completed submission claim. Required institutional screenshots, approved-scope reference, verified registration/coordinator, attributable member contributions, time-coded recording, playback access and final phase snapshot are not yet supplied. Product limitations are enumerated in D4. The final report PDF must contain rendered, readable diagrams and accurate evidence references.

The final required report filename is `Group_66_A1_PhaseI_Report.pdf`. The checklist for preparing that package is maintained in discovery; it is not part of the coordinator's runtime architecture.

### 3. Evidence files and safe regeneration

| File | Purpose |
| --- | --- |
| [collect_local_evidence.py](evidence/collect_local_evidence.py) | Repeatable local collection harness, not application implementation |
| [environment_local.json](evidence/environment_local.json) | Timestamp, versions, source SHA/hashes, commands, exit codes |
| [unittest_local.txt](evidence/unittest_local.txt) | Fresh raw suite output |
| [demo_local.txt](evidence/demo_local.txt) | Fresh raw working transcripts |
| [conversation_probes_local.json](evidence/conversation_probes_local.json) | Actual replies, checks, and persisted rows from selected probes |

Regeneration overwrites these local evidence files. Preserve a reviewed bundle/version before rerunning; reconcile embedded transcripts, runtime/commit values and results if outputs change. Do not relabel the local bundle as Prayogshala evidence; capture a separately identified institutional run.

### 4. Sources and references

1. BITS Pilani WILP, supplied Assignment 1 Phase I brief, Section 4 pages 2-3; guidelines page 1; report/submission/integrity pages 3-4; Group 66 Appendix A page 7. [Local source](../biz/AIMLCZG521_CRB_Assignment_1_Phase_I.docx.pdf).
2. Group 66 repository, baseline cc942b76f6512d0c3bfb65555c6a3cef64d6093e, source/test paths in D3 and raw local evidence captured for this document.
3. [Agreed Phase I module ownership contracts](../discovery/Group_66_A1_PhaseI_Module_Ownership_Contracts.md), used only for the D5 responsibility mapping; not a source of runtime claims.

Technical statements here are based on inspected implementation and actual local evidence, not an external literature review. Add sources for any new borrowed implementation or final-report material and disclose their use accurately. Phase II assessment requirements remain unknown and are not included in the current grading.

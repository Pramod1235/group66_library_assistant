# Group 66 - Phase I Module Ownership Contracts

**Course:** Conversational AI, S1-26_AIMLCZG521  
**Assessment scope:** Assignment 1 / Phase I only  
**Revised:** 10 December 2026  
**Status:** Agreed assignment of planned responsibilities. Actual contributions, test results, commits, and video evidence remain to be verified.

## 1. Ownership model

Each member owns a functional library capability from requirement through code, tests, documentation, Prayogshala execution, and demonstration. Supporting infrastructure has explicit owners but is not a substitute for functional ownership. Preserve genuine history and credit existing work accurately.

This revision supersedes the previous allocation of all circulation/conditions to Syeed and service/session reliability as Savdesh's primary module. Savdesh now owns returns and equipment conditions; Syeed owns lending, due dates, and overdue detection.

Phase II implementation and grading are deferred until its assignment arrives. Only the short future-extension proposal requested by the Phase I brief belongs in this submission.

Sources: [assignment brief](../biz/AIMLCZG521_CRB_Assignment_1_Phase_I.docx.pdf) and [execution/submission plan](Group_66_A1_PhaseI_Execution_and_Submission_Plan.md). Names follow the report draft; verify official registration numbers and coordinator separately.

## 2. Four functional modules

| ID | Module | Accountable owner | Functional outcome | Reviewer |
| --- | --- | --- | --- | --- |
| M01 | Equipment Inventory and Persistence | Choudhury Bhabani Prasad | Accurate copy-level inventory, date-specific availability, durable records | S Syeed |
| M02 | Conversational Reservations | Alluri Pramod Kumar Reddy | Complete/correct/cancel reservations conversationally without double booking | Savdesh Soni |
| M03 | Lending and Due-Date Management | S Syeed | Safe checkout, correct due dates, reservation-compatible lending, overdue identification | Choudhury Bhabani Prasad |
| M04 | Returns and Equipment Condition Management | Savdesh Soni | Correct check-in, atomic loan closure/condition update, damaged-equipment visibility | Alluri Pramod Kumar Reddy |

Reviewers verify behavior; the named owner remains accountable. Proposed file extractions below are planning recommendations, not claims that files or functions already exist.

## 3. FDE ownership statements - all four members

These first-person statements express the planned commitment for each member to acknowledge. They are not signed declarations of completed work.

### M01 - Bhabani: Equipment Inventory and Persistence

> I own the reliability of the equipment inventory and its persistence foundation. I am accountable for physical-copy identity, database constraints, repeatable seed data, and accurate date-specific availability. I will prove that inventory reflects committed loans, reservations, and equipment conditions, and provide documented database interfaces that preserve integrity. My delivery includes substantive code, state-based tests, documentation, Prayogshala execution, and attributable commits.

### M02 - Pramod: Conversational Reservations

> I own the staff journey from a reservation request to an accurately confirmed, corrected, rejected, or cancelled booking. I am accountable for supported intent and entity handling, focused clarification, retained context, and transaction-safe reservation conflict prevention. I will integrate the lending and return capabilities through a shared dialogue contract while keeping their business decisions with their respective owners. My evidence will prove both conversational behavior and actual reservation state, including failure and recovery.

### M03 - Syeed: Lending and Due-Date Management

> I own the equipment checkout and due-date lifecycle. I am accountable for validating borrowers and loan durations, preventing duplicate or reservation-incompatible loans, calculating due dates, and identifying overdue open loans. I will enforce allocation restrictions using current equipment condition and reservation state, and prove allowed and rejected checkouts against persisted records. My delivery includes tests, documented policies, authentic execution evidence, and an individual demonstration of the lending workflow.

### M04 - Savdesh: Returns and Equipment Condition Management

> I own the equipment return and condition lifecycle. I am accountable for closing active loans and recording return condition atomically, ensuring damaged or under-repair copies remain unavailable, and making their condition visible to staff. I will define the condition eligibility contract used by reservation and lending checks, and prove correct and rejected transitions through persisted database state, automated tests, and a working conversational demonstration. My supporting API work will expose this capability without duplicating business rules.

## 4. Architecture and common contracts

```mermaid
flowchart TB
    Staff[Library staff] --> Adapter[Shared CLI and API adapters]
    Adapter --> Dialogue[M02 Pramod: conversation and clarification]
    Dialogue --> Inventory[M01 Bhabani: inventory queries]
    Dialogue --> Reservation[M02 Pramod: reservation lifecycle]
    Dialogue --> Lending[M03 Syeed: lending, due dates, overdue]
    Dialogue --> Returns[M04 Savdesh: returns and conditions]
    Reservation -->|Check condition eligibility| Conditions[M04 condition policy]
    Lending -->|Check condition eligibility| Conditions
    Inventory --> Store[M01 persistence foundation]
    Reservation --> Store
    Lending --> Store
    Returns --> Store
    Store --> DB[(SQLite)]
```

The diagram represents responsibility; M04's condition policy must be evaluated against state read inside the allocation transaction. Do not add an independent database transaction between eligibility checks and reservation/loan writes.

### Shared invariants and interfaces

- Consolidate `app/` and `app/app/` into one canonical release path.
- Preserve `reply(session_id, message, path=..., today=...) -> str` unless all callers and documentation are deliberately updated.
- Use documented ISO dates, inclusive reservation endpoints, and a fixed clock in date-sensitive tests.
- No overlapping active reservations; no more than one open loan per copy.
- M04 defines allocation-eligible conditions. M02/M03 enforce that contract within their reservation/lending transactions. M01 reflects it in availability.
- A return closes the open loan and updates copy condition in one transaction.
- Confirm success only after commit. A later session-cleanup failure must not produce a false no-change claim.
- Use parameterized SQL, synthetic/authorized data, and isolated test databases.
- Every owner verifies replies and persisted state, documents limitations, and demonstrates their own work.

## 5. M01 contract - Equipment Inventory and Persistence

**Owner:** Choudhury Bhabani Prasad. **Reviewer:** S Syeed.  
**Requirements:** FR01/FR02 and persistence support for other Phase I requirements.

### Scope and decisions

- Schema, foreign keys, condition/status constraints, one-open-loan index, connection lifecycle, initialization, seed, and safe reset documentation.
- Physical-copy identity and derived inventory totals.
- Date-specific availability using current loans, active reservations, and M04 condition policy.
- Database path/storage documentation and session persistence adapter as a supporting responsibility.
- Review schema changes without claiming teammates' domain-query authorship.

### Files and interfaces

| Location | Assigned responsibility |
| --- | --- |
| Existing `app/database.py` | `connect`, `initialize`, `seed_demo`, schema/constraints |
| Existing `app/library.py` | `list_inventory` |
| Proposed `app/inventory.py` | Optional inventory extraction |
| Canonical session manager after consolidation | Supporting load/save/clear persistence adapter |
| Proposed `tests/test_inventory.py`, `tests/test_sessions.py` | Inventory/integrity/session persistence verification |

`list_inventory(path, start=None, end=None)` returns equipment totals/available counts. Invalid ranges produce documented domain errors. `connect(path)` supplies the transaction lifecycle; domain owners perform their own atomic checks/writes. Session adapter load/save/clear uses M02's state schema and never implements dialogue transitions.

### Acceptance tests

| ID | Case | Required observation |
| --- | --- | --- |
| M01-A01 | Seed twice | No duplicate types/copies/members |
| M01-A02 | Baseline totals | Correct copy totals across five seeded types |
| M01-A03 | Date interval | Reservation affects the relevant interval; inclusive boundary respected |
| M01-A04 | Loans and condition | Open-loan/damaged/repair copies unavailable |
| M01-A05 | Invalid range | Clear error, no unintended mutation |
| M01-A06 | Integrity/reopen | Constraints work; committed state persists |
| M01-S01 | Session storage support | Load/save/clear and session isolation follow documented policy |

### Handoff and demonstration

Provide schema/ER documentation, seed fixtures, transaction semantics, interfaces, actual test output, and commits. Demonstrate inventory before/after allocation and return, date-specific availability, and persistence. Do not claim ownership of the allocation/return code merely because it changes inventory.

**Exclusions:** reservation policy, lending decisions, return/condition lifecycle, generic dialogue transitions. **Acceptance status:** pending authentic execution and review.

## 6. M02 contract - Conversational Reservations

**Owner:** Alluri Pramod Kumar Reddy. **Reviewer:** Savdesh Soni.  
**Requirements:** FR05/FR06/FR10/FR12 and dialogue integration of the other capabilities.

### Scope and decisions

- Canonical conversation facade, supported intents, entity/date extraction, slot merge/correction, clarification, reset, and intent-switching semantics.
- Session state schema/transitions; M01 supplies storage. Cross-session isolation is jointly tested.
- Reservation creation/cancellation and inclusive overlap policy.
- Integrate M01 inventory, M03 lending/overdue, and M04 returns/condition queries without duplicating their rules.
- Validate eligibility against M04 condition policy within the reservation transaction.
- Keep natural-language scope bounded. Natural dates and suspension/resumption are optional unless explicitly selected and tested.

### Files and interfaces

| Location | Assigned responsibility |
| --- | --- |
| `app/conversation.py` | Canonical conversation facade |
| Existing nested NLP/dialogue/response modules | Review/migrate into one authoritative package |
| Proposed canonical `app/nlp/`, `app/dialogue/`, `app/responses/` | Parsing, dialogue policy, response composition |
| `app/library.py` | `reserve`, `cancel_reservation`, reservation conflict policy |
| Proposed `app/reservations.py` | Optional reservation extraction |
| Proposed `tests/test_conversation.py`, `tests/test_reservations.py` | Domain/context/recovery tests |

Interfaces: public `reply(...)`; `reserve(copy_id, member_id, start, end, path=..., today=...) -> reservation_id` after commit; `cancel_reservation(reservation_id, path=...)` with success or documented error. Shared reservation-read/conflict helpers, if extracted, accept the caller's existing connection and never commit independently. Agree final helper signatures with M03.

### Acceptance tests

| ID | Case | Required observation |
| --- | --- | --- |
| M02-A01 | Complete booking | Persisted row and accurate confirmation ID |
| M02-A02 | Multi-turn booking | Earlier copy/member reused without repetition |
| M02-A03 | Overlap/shared boundary | Rejected with no conflicting row |
| M02-A04 | Invalid/past/reversed dates | Clear failure or clarification; no invalid booking |
| M02-A05 | Correction/repeated intent | Documented field update without unintended context loss |
| M02-A06 | Cancellation | Status changes and dates released |
| M02-A07 | Unknown/ambiguous input | Appropriate response; no unintended action |
| M02-A08 | Damaged/repair allocation | Reservation rejected using M04 policy |
| M02-A09 | Contention, if claimed safe | At most one conflicting reservation succeeds |

### Handoff and demonstration

Provide state schema, reservation APIs, examples, tests, actual commits, and limitations. Demonstrate multi-turn booking, overlap rejection, correction, and cancellation with persisted-state evidence.

**Exclusions:** lending/due-date rules, return/condition business logic, independent duplicate session store. **Acceptance status:** pending authentic execution and review.

## 7. M03 contract - Lending and Due-Date Management

**Owner:** S Syeed. **Reviewer:** Choudhury Bhabani Prasad.  
**Requirements:** FR03/FR04/FR09; lending compatibility with FR06/FR08.

### Scope and decisions

- Borrower/copy validation, duration bounds/default, checkout date, due-date calculation.
- Duplicate-loan prevention and authoritative checkout transaction.
- Reservation-compatible lending and eligible own-reservation fulfillment within the loan transaction.
- Enforce M04 condition eligibility using current state inside the transaction.
- Overdue identification: open loan with due date earlier than the supplied clock; exclude returned loans.
- Supporting integrated demo/regression coordination and dependency/startup documentation.

### Files and interfaces

| Location | Assigned responsibility |
| --- | --- |
| `app/library.py` | `lend`, `overdue`, lending validation and booking fulfillment |
| Proposed `app/lending.py` | Optional lending/overdue extraction |
| Proposed `tests/test_lending.py` | Checkout, date, reservation-compatibility, overdue tests |
| `app/demo.py` | Supporting scenario coordination; each owner supplies their cases |
| README/dependencies | Supporting reproduction coordination |

`lend(copy_id, member_id, days=7, path=..., today=...)` returns committed loan ID and due date. `overdue(path=..., today=...)` returns open overdue records. Domain errors distinguish invalid identity/duration, existing loan, condition restriction, and reservation conflict.

### Acceptance tests

| ID | Case | Required observation |
| --- | --- | --- |
| M03-A01 | Valid checkout | One open loan and correct due date |
| M03-A02 | Duplicate checkout | Rejection; no second open loan |
| M03-A03 | Invalid ID/duration | Explicit failure; no invalid loan |
| M03-A04 | Reservation conflict | Conflicting loan rejected |
| M03-A05 | Eligible own reservation | Loan and booking fulfillment commit together |
| M03-A06 | Condition restriction | Damaged/repair checkout rejected using M04 policy |
| M03-A07 | Overdue boundary | Not overdue on due date; overdue afterward |
| M03-A08 | Returned loan | Excluded from overdue after M04 return |
| M03-S01 | Integrated regression support | Required scenarios reproducible at the identified SHA |

### Handoff and demonstration

Provide loan/overdue APIs, duration/due-date policy, errors, fixtures, actual commits and tests. Demonstrate valid checkout, duplicate rejection, reservation-compatible lending, and overdue boundary with a fixed clock. Coordinate cross-module return fixtures with Savdesh without claiming authorship of his return implementation.

**Exclusions:** return_copy implementation, condition updates/listing, reservation creation/cancellation, notifications and Phase II analytics. **Acceptance status:** pending authentic execution and review.

## 8. M04 contract - Returns and Equipment Condition Management

**Owner:** Savdesh Soni. **Reviewer:** Alluri Pramod Kumar Reddy.  
**Requirements:** FR07/FR08; return failure handling under FR11.

### Scope and decisions

- Validate that the copy has an active loan and that the supplied return condition is supported.
- Close the open loan and update equipment condition in one transaction; persist return date and condition.
- Define allocation eligibility: only Good is allocatable; Damaged and Under repair remain unavailable.
- Provide staff-visible copy-level damaged/repair reporting, not only rejection messages.
- Define behavior for nonexistent copy, no active loan, repeated return, invalid condition, and transaction failure.
- Expose return/condition capabilities through M02 dialogue and the shared interface.
- Supporting FastAPI request validation, adapter wiring, and API integration tests. These supplement the functional module.
- A repair-completion workflow is not added by this contract. If absent, document the limitation; returning a damaged copy must not silently restore Good.

### Files and interfaces

| Location | Assigned responsibility |
| --- | --- |
| `app/library.py` | `return_copy`; return/condition rules |
| Proposed `app/returns.py` | Optional return/condition extraction |
| Proposed `list_condition_issues(path=...)` | New staff-visible copy/condition query; final signature agreed before coding |
| Shared condition policy helper | Eligibility rule consumed by M01/M02/M03 without independent transaction |
| Proposed `tests/test_returns.py`, `tests/test_conditions.py` | Return/condition/rollback tests |
| `app/main.py`, CLI adapter wiring, proposed `tests/test_api.py` | Supporting API/integration responsibility |

Existing `return_copy(copy_id, condition, path=..., today=...)` returns committed loan/condition details. Condition issue query should return copy ID, equipment name, and current condition for Damaged/Under repair; an empty set is an explicit no-issues outcome. Unsupported condition must not default silently to Good. M02 owns parsing; M04 owns domain validation.

### Acceptance tests

| ID | Case | Required observation |
| --- | --- | --- |
| M04-A01 | Good return | Loan closed, return date/condition persisted, availability restored where no other restriction applies |
| M04-A02 | Damaged return | Loan closed and damage persisted together |
| M04-A03 | Under-repair return | Repair condition persists; allocation remains blocked |
| M04-A04 | Repeated/no-loan return | Clear rejection; original history unchanged |
| M04-A05 | Invalid copy/condition | Clear error; no mutation |
| M04-A06 | Failure during return transaction | Neither partial loan closure nor partial condition update persists |
| M04-A07 | Damage/repair listing | Correct copies/conditions visible; empty result handled clearly |
| M04-A08 | Cross-module allocation | M02 reservations and M03 loans reject damaged/repair copies |
| M04-A09 | Good return and overdue | Returned loan disappears from M03 overdue results |
| M04-S01 | API support | Valid/invalid requests execute canonical code with accurate outcomes |

For M04-A06 use controlled failure injection on a temporary database and assert rollback; do not corrupt live evidence data.

### Handoff and demonstration

Provide return/condition interfaces, eligibility contract, errors, state-transition documentation, actual commits, tests, and a real challenge/resolution. Demonstrate:

1. Good return and restored availability.
2. Damaged return and persisted condition.
3. Rejected relending of the damaged copy.
4. Copy-level damaged/repair listing.
5. Repeated/no-active-loan rejection.

M03 supplies checkout setup; M01 supplies inventory observation; Savdesh explains and executes his own return/condition code.

**Exclusions:** loan creation/due-date/overdue algorithms, reservation lifecycle, dialogue state policy, Phase II notifications. **Acceptance status:** pending authentic execution and review.

## 9. Supporting responsibilities and shared boundaries

Supporting work remains assigned to a named owner. It does not replace the functional modules above.

| Supporting responsibility | Accountable owner | Collaboration |
| --- | --- | --- |
| Schema, connection lifecycle, session storage adapter | Bhabani (M01) | Pramod defines state schema and transitions |
| Shared conversation/parser/state transitions | Pramod (M02) | All owners supply their domain contracts and cases |
| Demo/regression coordination, dependency/reproduction documentation | Syeed (M03) | Every owner runs own tests and contributes evidence |
| FastAPI validation, CLI/API wiring, integration tests | Savdesh (M04) | M02 facade and all domain owners |
| Accurate outcome after ancillary cleanup failure | Savdesh for adapter propagation; Pramod for dialogue orchestration | Domain owner exposes known commit status; Bhabani supplies storage-error behavior |
| Final report and contribution evidence | Each owner for own capability | All four reconcile and verify |

| Domain boundary | Decision authority |
| --- | --- |
| Inventory availability query | M01, reflecting M02 reservations, M03 loans, M04 conditions |
| Reservation overlap/cancellation | M02; check and write atomically |
| Loan compatibility and booking fulfillment | M03; read reservation state within loan transaction |
| Return loan closure and condition update | M04; both writes in one transaction |
| Condition eligibility policy | M04 defines; M01 reflects; M02/M03 enforce atomically |
| Overdue computation | M03; excludes loans closed by M04 |

Never check availability separately and then write without transaction protection. Shared helpers accept the operation's existing connection rather than opening/committing independent transactions.

```mermaid
sequenceDiagram
    actor Staff
    participant Dialogue as M02 dialogue
    participant Returns as M04 return rules
    participant Storage as M01 persistence
    participant Inventory as M01 inventory
    participant Lending as M03 lending
    Staff->>Dialogue: Return C01-1 damaged
    Dialogue->>Returns: Validated copy, condition, date
    Returns->>Storage: Begin; find active loan; close loan; set condition
    alt Return transaction succeeds
        Storage-->>Returns: Commit succeeded
        Returns-->>Dialogue: Actual return and Damaged condition
        Dialogue-->>Staff: Confirm return
        Staff->>Dialogue: Show damaged equipment
        Dialogue->>Returns: Query condition issues
        Returns-->>Dialogue: C01-1 Damaged
        Dialogue-->>Staff: Copy-level condition report
        Staff->>Dialogue: Lend C01-1 to M002
        Dialogue->>Lending: Checkout request
        Lending->>Storage: Read condition inside checkout transaction
        Storage-->>Lending: Damaged
        Lending-->>Dialogue: Allocation rejected
        Dialogue-->>Staff: Accurate rejection
    else Failure before commit
        Storage-->>Returns: Rollback both changes
        Returns-->>Dialogue: Return failed
        Dialogue-->>Staff: No false success
    end
```

## 10. Delivery sequence and demonstration

1. All members acknowledge scope and review genuine existing authorship.
2. Agree M01 storage, M02 reservation/dialogue, M03 loan, and M04 return/condition interfaces.
3. Consolidate one canonical package; Savdesh coordinates adapter wiring, Pramod dialogue migration, and Bhabani storage integration. Each owner reviews their moved functions.
4. Implement each functional capability and its fixture-based tests.
5. Test shared boundaries: availability, reservation-compatible checkout, return-to-availability, condition-blocked allocation, session isolation, and truthful outcomes.
6. Reproduce fresh checkout in Prayogshala with environment, SHA, actual logs, and screenshots.
7. Reviewer executes acceptance cases; owner fixes defects and documents limitations.
8. Write owner-specific report sections and actual contribution evidence.
9. Freeze demonstrated code; record all four members; finalize actual timestamps and submission artifacts.

Suggested 17-minute recording:

| Time | Presenter | Execution |
| --- | --- | --- |
| 00:00-01:00 | Coordinator | Team, problem, scope |
| 01:00-04:30 | Bhabani | Inventory, dates, schema/persistence |
| 04:30-08:00 | Pramod | Multi-turn booking, conflict, correction/cancellation |
| 08:00-11:30 | Syeed | Lending, duplicate prevention, due dates, overdue |
| 11:30-15:00 | Savdesh | Returns, damage/repair, listing, rejected relending/repeated return |
| 15:00-17:00 | Team | Integrated tests, results, limitations, brief future proposal |

Use setup fixtures to keep execution within time. Every member identifies files/functions, explains a decision, executes their code, and describes a genuine technical challenge/resolution. Target time ranges are recommendations; final timestamps must match the recording.

Suggested evidence directories, created only when evidence exists:

```text
evidence/
  M01_inventory_persistence/
  M02_conversational_reservations/
  M03_lending_due_dates/
  M04_returns_conditions/
```

## 11. Acceptance record and definition of done

| Module | Owner | Required evidence | Current status |
| --- | --- | --- | --- |
| M01 | Bhabani | Actual functions/commits, tests, Prayogshala output, challenge/resolution, video interval | Assigned; verification pending |
| M02 | Pramod | Actual functions/commits, tests, Prayogshala output, challenge/resolution, video interval | Assigned; verification pending |
| M03 | Syeed | Actual functions/commits, tests, Prayogshala output, challenge/resolution, video interval | Assigned; verification pending |
| M04 | Savdesh | Actual functions/commits, tests, Prayogshala output, challenge/resolution, video interval | Assigned; verification pending |

For each module:

- [ ] Owner acknowledges the statement in Section 3 and can explain interfaces, policy, code, and persisted effects.
- [ ] Functional capability executes through the canonical application.
- [ ] Positive, negative, boundary, and relevant integration cases pass with database assertions.
- [ ] Reviewer executes acceptance cases and defects are resolved/documented.
- [ ] Authentic Prayogshala evidence identifies environment and tested SHA.
- [ ] Genuine commits and a real challenge/resolution are recorded.
- [ ] Report and contribution matrix agree with actual work.
- [ ] Owner personally explains and runs/tests the capability in the video.
- [ ] Actual timestamps and release snapshot match the evidence.

Faculty grades actual Phase I evidence, not this allocation. Keep [CONTRIBUTIONS.md](../../CONTRIBUTIONS.md), report, code, and video consistent as work is completed. Sign the separate academic declaration only when its statements accurately describe contributions.

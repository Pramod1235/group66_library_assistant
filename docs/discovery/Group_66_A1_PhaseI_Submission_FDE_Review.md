# Phase I Submission - FDE Review Notes

Reviewed: 10 December 2026. AI-assisted review; not faculty approval.

## Correction applied

The submission is the technical report for the Community-library equipment lending and return coordinator. System architecture must show the product and its runtime responsibilities. Developers, faculty, marks, GitHub, Stream, contribution ownership, review gates and report preparation are not runtime actors or components. These belong in discovery or the required D5 evidence section.

D2 is rewritten at context, container, component, data, state and sequence levels. Domain algorithms, interfaces and actual implementation mapping are explicit. D1 describes product users; D3 describes working implementation; D4 reports product evaluation; D5 retains required ownership evidence. Existing local logs and unresolved defects remain unchanged.

## Prior sequential section reviews

### 9. FDE self-review - D1

**Review method:** requirement-by-requirement comparison with D1 and Group 66 scope; consistency check against current code policies and agreed ownership. This is an AI-assisted document review, not faculty approval or independent human sign-off.

| Check | Review outcome |
| --- | --- |
| Title/domain/problem/users/benefits/boundaries | Explicit and application-specific |
| Measurable objectives and requirements | FR01-FR11 map to owners and state-based acceptance |
| At least five scenarios with input/behavior/output/success | Ten specified with preconditions and clock |
| No fabricated execution/approval | Expectations distinguished; approval pending |
| Phase I grading boundary | Preserved; future work only a proposal |

**Document-review disposition:** content prepared for acceptance-evidence completion. **D1 acceptance remains open** until approved scope is attached and final evidence agrees with it.



### 10. FDE self-review - D2

| Review check | Outcome |
| --- | --- |
| High-level/component/pipeline/data diagrams | Figures D2-1 through D2-7 supplied with captions |
| Current versus target architecture | Outer runtime identified; nested implementation and condition-query gap disclosed |
| Intent/preprocessing/state/logic/response | Explicit responsibilities and flow |
| Module interfaces and decisions | Inputs, outputs, state, errors, ownership, tradeoffs included |
| Technical accuracy | Inclusive dates, real transactions, separate session writes and scope limits explained |

**Disposition:** design narrative prepared; diagram rendering and final-release reconciliation remain pending. A current-state diagram is not evidence that every acceptance target is already implemented.


### 8. FDE self-review - D3

| Check | Review outcome |
| --- | --- |
| Executable integrated source and startup | Paths and entry points documented; tests/demo actually executed |
| Five working transcripts | Eight scenario groups/11 turns included verbatim from raw run |
| Source/version/clock association | Manifest includes commit, no tracked app/test diff, hashes and versions |
| No false execution claims | Local, HTTP-not-run, dependency-not-installed and Prayogshala-pending labels explicit |
| Actual limitations | Missing condition listing and correction/cleanup risks carried into D4 |

**Disposition:** local implementation evidence prepared. **D3 acceptance remains open** for required-environment verification, missing functionality, and the recorded demonstration. No application code was changed in preparing this document.


### 8. FDE self-review - D4

| Check | Review outcome |
| --- | --- |
| Five scenarios/two negatives | Existing suite and demo exceed minimum count; actual output linked/included |
| Clarification, context, recovery | Positive cases and limits explicitly evaluated |
| Expected versus actual | Method-level assertions and supplementary verbatim replies recorded |
| Metrics | Definitions, counts, workload limits, unmeasured items identified |
| No hidden failures | Two reproduced diagnostics and static/untested gaps remain open |
| Screenshots | Required Prayogshala captures pending; none fabricated |

**Disposition:** initial local evaluation documented honestly. **D4 acceptance remains open** for missing behavior, targeted verification, and final Prayogshala logs/screenshots. This section does not assign marks or claim general conversational reliability.


### 8. FDE self-review - D5

| Check | Review outcome |
| --- | --- |
| Four substantive modules | Each member has a functional library outcome; Savdesh owns returns/conditions |
| Ownership statements | All four explicit and aligned with discovery contracts |
| File/function and evidence matrix | Named functions, test obligations, actual evidence fields supplied |
| Actual vs planned | Historic authorship, real challenges, actual video intervals and approval remain pending |
| Required video/access | 12-20 minutes, four explanations/executions, faculty playback checks specified |
| Integrity | No fabricated commits, signatures, approval or recordings |

**Disposition:** ownership specification and evidence matrix prepared. **D5 acceptance remains open** until actual individual work, commits, challenges/resolutions, registration records, and time-coded Stream evidence are verified.


## Demonstration preparation - discovery only

### 5. Screen-and-voice demonstration plan

**Mandatory format:** 12-20 minutes total; four individually identified presenters; meaningful technical explanation and execution by each. Slides-only or a single presenter speaking for all is insufficient.

| Proposed time | Presenter | Required execution and explanation |
| --- | --- | --- |
| 00:00-01:00 | Coordinator | Team identity, problem, scope, tested snapshot |
| 01:00-04:30 | Bhabani | Startup/schema, inventory and dates, persistence/constraint; decision and real challenge |
| 04:30-08:00 | Pramod | Multi-turn booking, overlap, cancellation/correction policy; owned functions and challenge |
| 08:00-11:30 | Syeed | Valid checkout, duplicate rejection, due date/overdue; reservation compatibility and challenge |
| 11:30-15:00 | Savdesh | Good/damaged return, condition listing once implemented, rejected relending/repeat return; transaction decision and challenge |
| 15:00-17:00 | Team | Test results, limitations, short future proposal, repository/Stream evidence pointers |

These intervals are a script, not actual timestamps. Replace them with measured intervals only after recording. If condition listing/correction remains incomplete, disclose the limitation; do not stage or fabricate successful output.

Each member must identify their files/functions/classes/APIs/configuration, explain decisions, and personally run/test their work. Prepare for a fresh-run viva. Use fixtures to avoid spending the video debugging setup or historic-date rejection.



## Submission preparation - discovery only

### 2. Submission completion gate

- [ ] Faculty/Taxila scope approval reference attached and coordinator/registration verified.
- [ ] DF01 condition listing and DF02 correction behavior resolved or accurately documented against approved acceptance.
- [ ] Duplicate runtime paths consolidated and tested against the final release.
- [ ] Post-commit failure reporting and missing domain boundaries verified.
- [ ] Dependency installation, CLI/server startup and HTTP behavior reproduced cleanly.
- [ ] BITS Prayogshala development/testing and readable P01-P05 screenshots supplied.
- [ ] Actual four-member contributions and genuine commit evidence completed.
- [ ] Actual technical challenges/resolutions and video intervals recorded.
- [ ] 12-20 minute Microsoft Stream video works for faculty.
- [ ] Root contribution record, Stream file, report, repository and video reconciled.
- [ ] Final PDF exported as Group_66_A1_PhaseI_Report.pdf; all figures/tables visible and labeled.
- [ ] GitHub access verified and final assignment-1 tag pushed.
- [ ] Taxila deadline/timezone/upload procedure verified; uploaded files/links reopened; acknowledgement retained.

D1-D5 are source sections for the final report. Its complete packaging must also include cover/four-member identification, abstract, references, AI disclosure, links, declaration and required evidence. Do not submit Markdown instead of the required PDF. A notebook/ZIP is only an additional artifact if the actual portal instructions require it.



## Product-architecture revision review

- Context: staff and equipment coordinator only; no developer, faculty, GitHub, Stream or internal database as external actors.
- Container: actual access channels, Python adapters/application and embedded SQLite; no invented microservices or external provider.
- Component: intent/entities, dialogue, session access, inventory/reservation/lending/return functions, storage and response responsibilities.
- Domain: inclusive booking conflict, checkout compatibility/due date, atomic return and equipment condition/allocation views.
- Data/state: schema matches inspected source; persisted condition and derived availability separated; current dialogue failure limitations disclosed.
- Interfaces: current Python and HTTP contracts mapped to real files; no condition-query endpoint falsely claimed.
- Submission prose: abstract and product problem retained; review gates, sample recording schedule and submission task checklist relocated to discovery. D5 retains the required ownership and actual-evidence fields.
- Evidence integrity: embedded demo/unit logs match saved outputs; source hashes unchanged; no new test result or fixed defect claimed.
- Static document checks: all twelve Mermaid blocks are product views/flows, all local links resolve, fences balance, four statements match agreed contracts. Diagrams have not been visually rendered or validated by a Mermaid parser.

This is an AI-assisted technical document review. Faculty approval, actual individual contributions, institutional evidence, and recording verification remain pending as stated in the submission.

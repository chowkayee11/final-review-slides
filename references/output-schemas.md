# Output schemas

## final-review

1. Course and source scope
2. Assessment evidence and Revision/Review priorities
3. Course map derived from `course-map.json` (Mermaid rendering or PDF-native fallback)
4. Chapters in strict lecture order
5. Per-chapter recap and source references
6. Cross-lecture dependency index

Each chapter follows the source sequence. For substantive concepts use supported fields: definition/original wording, intuition, purpose, mechanism or derivation, assumptions, boundary conditions, example/application, failure or attack mode, distinctions, assessment links, and citations. End with a recap. `comprehensive` is the default depth; headings or one-line mentions do not count as explanation.

## mock-exam

The question paper contains instructions, time/marks only when evidenced or clearly labeled as simulated, questions, and no solutions or source citations that reveal answers. The separate solution paper contains for each question: model answer, working/reasoning, marking points, common errors, difficulty, assessed concept IDs, and tight source citations.

`mock-exam-blueprint.md` records evidence, assumptions, topic/type/difficulty/marks matrix, coverage, answerability checks, single-choice uniqueness checks, total-mark arithmetic, and final verdict.

## quick-reference

Use compact tables organized for lookup. Suggested columns:

`item | definition/formula | symbols | assumptions/conditions | when to use | common trap | source`

For non-mathematical courses replace formulas with frameworks, cases, vocabulary, dates, arguments, or comparison criteria.

## mistakes-and-distinctions

Suggested sections:

- easily confused concept pairs
- invalid shortcuts and boundary conditions
- notation and terminology traps
- diagram/table interpretation errors
- recurring mistakes evidenced by assignments or assessments

Suggested columns:

`confusion | incorrect belief | correct distinction | diagnostic cue | counterexample | source`

## coverage-report

Include:

- source inventory and resolved order
- active harness and capability inventory
- missing/duplicate/ambiguous source findings
- Revision/Review topics and where covered
- page/slide ledger summary by file and lecture
- visual-inspection counts and findings
- exclusions with reasons
- unresolved uncertainties
- citation spot-check results
- build and visual-QA results for each PDF
- build-preflight result, selected backend, template mode, missing dependencies, and fallback attempts
- resolved language and depth modes
- mock-exam blueprint and validation results when applicable
- map renderer used and fallback reason when applicable
- final gate table with PASS/PARTIAL/FAIL and evidence

## M1 evidence files (local UTF-8 JSON Lines)

Keep the V2 manifest and coverage.csv. In concept-coverage.jsonl use one row per (concept_id, source_id, page); keep chapter, importance, scope and revision flag consistent across rows. Scope is published, internal (selective delivery only, reason required), or excluded (explicit source reason required). Use internal claims for deferred concepts. In claims.jsonl use stable unique claim_id, one concept_id, exact artifact-relative path and verbatim text substring, physical evidence pairs, kind (fact, formula, number, chart, solution), verdict, evidence finding and history. Split files and claims by delivery scope. History is an ordered array of previous claim snapshots with text, pages, failed verdict and finding. For visual evidence record visual_checked=true only after inspecting the image. Unreviewed records may omit finding. Example:

```json
{"concept_id":"C1","source_id":"L.pdf","page":1,"chapter":"L","importance":"A","revision":false,"scope":"published"}
{"claim_id":"K1","concept_id":"C1","artifact":"notes.md","text":"The mean is 4.","pages":[["L.pdf",1]],"kind":"number","verdict":"supported","finding":"Page 1: (2+4+6)/3 = 4.","visual_checked":true,"history":[]}
```

In coverage-report.md include seed, review method, inventory changes, unique concepts by scope, required and reviewed counts, unreviewed IDs, first/final verdict counts, outstanding locations and repair outcomes. Distinguish checklist completion from independent recall.

## M2 private state

learner-state.json schema 1 stores course_id, events, pending and plan separately from progress.json. Manifest source IDs map to SHA-256 values. Use one JSON object per invocation. A fresh attempt needs a new ID. A correction retains the original attempt time. Status omits the rubric. Topic IDs and estimates come from verified course content. Omit minutes for an untimed plan.

```jsonl
{"action":"status"}
{"action":"ask","question_id":"Q1","concept_id":"C","source_ids":["L.pdf"],"prompt":"Find the mean of 2 and 4.","rubric":"3 by sum/count, L.pdf p.1"}
{"action":"hint","question_id":"Q1"}
{"action":"answer","question_id":"Q1","attempt_id":"A1","result":"wrong","error":"calculation"}
{"action":"correct","attempt_id":"A1","replacement_id":"A2","result":"correct"}
{"action":"plan","minutes":12,"topics":[{"id":"B","importance":"B","minutes":4},{"id":"C","importance":"A","minutes":8,"requires":["B"]}]}
{"action":"reset"}
```

Results: correct, wrong, skip, unclear. Optional error: concept, calculation, prerequisite, reading, unknown. Read tasks in insertion order. Replan after source changes, answers or corrections. Never run reset as part of an example.

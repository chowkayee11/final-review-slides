# M1 evidence review

Before writing, independently inventory each teachable concept, explicit revision item, condition and exclusion. Freeze concept-coverage.jsonl (schema in output-schemas.md) before looking at the draft. Link every covered CSV concept to its source page. Add as many concepts as needed per page; repeat an ID for supporting pages. Distinguish an explicit exclusion from a deferred publication. Report internal and published coverage separately. Never infer recall from the draft itself.

After drafting, map each in-scope concept to atomic statements in claims.jsonl. Verify definitions, conditions, examples and distinctions where applicable; headings alone fail. Independently re-read one source passage and one draft passage per chapter for missing concepts or unextracted claims. Correct extraction gaps before scoring, recording inventory amendments.

Run from the output directory with the Skill script path:
```
python /path/to/skill/scripts/validate_claims.py . --seed 42
```
An initial run with unreviewed records lists required IDs. Check every A, formula, number, chart, solution and explicit revision claim, plus the first ceil(10%) by seeded SHA-256 rank per chapter among remaining IDs, minimum one when available. Keep IDs and seed stable. Recheck edited claims, even outside the sample.

Reopen the actual cited physical pages. Compare subject, direction, units, sign, boundary conditions, and time period. Inspect original images for visual evidence. Recompute values and read legends, not just nearby text. For a supplied assertion, decide against its cited pages first: a true fact with a wrong citation lacks support there. A direct counterexample contradicts; missing information is insufficient. Incompatible authoritative sources with no resolution or unreadable images are uncertain. Apply explicit errata within their stated scope. Never infer a missing premise from general knowledge. Distinguish simultaneous support from alternative sources. Preserve both sides of conflicts. State whether review was isolated or same-context.

For a failed claim save its prior text, evidence, verdict and reason in history. Repair only the affected passage and dependent solutions, reopen evidence and revalidate. Limit to two repair rounds per claim; quarantine unresolved questions, retaining failed records. Never hide a failure by dropping an inventory entry or relabeling it deferred. Rerun coverage, evidence checks, builds and visual QA after edits. Existing PASS/PARTIAL/FAIL rules apply. A deliberate abstention may be a supported statement about a gap only when the scope and search basis are documented.

For response-only tasks apply the same inventory, page comparison and repair discipline within the requested output format. Do not print private reasoning. Do not manufacture a file audit or imply independent review.

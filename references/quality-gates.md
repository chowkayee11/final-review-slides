# Quality gates

All applicable blocking gates must pass. Mark out-of-scope artifact checks N/A with a reason. For selective modes verify internal coverage separately and map Revision points to verified notes. Check all self-test IDs, corresponding answers, evidence and lookup links where included.

| Gate | Blocking test |
|---|---|
| Inventory | Every supplied file is classified; ambiguous roles are disclosed. |
| Harness capabilities | Input reading, validation, generation, rendering, and image-inspection capabilities are recorded before deep drafting; missing visual capability cannot pass silently. |
| Build preflight | Before deep drafting, the Chinese/English/math smoke test selects a working backend, or the task stops for an explicit source-only decision. |
| Ordering | Lecture order has evidence; missing and duplicate identifiers are reported. |
| Page coverage | Every page/slide has exactly one valid disposition; none remain uncovered or uncertain. |
| Sequence | Main review follows lecture and intra-lecture source order. |
| Review alignment | Every explicit Revision/Review point maps to a final-review location. |
| Answer usability | For essays check the evidence-to-judgment link. For engineering check conditions, units, validity and missing inputs. Check preview consistency and report resolved depth. |
| Explanation depth | Every A/B or explicit Revision concept has definition, explanation/mechanism, conditions, example/application, distinctions or failure modes where applicable, and citations; headings alone do not pass. |
| Assessment fidelity | Exam priorities use Explicit/Observed/Inferred labels with sources. |
| Visual evidence | Every page requiring visual inspection is marked checked with findings. |
| Concept and claim evidence | Check the frozen inventory against the source, resolve all required anchors, run validate_claims.py for file workflows, and review semantic decisions and repair history per verification.md. A sampled PASS is never a full semantic audit. |
| Formula fidelity | Sampled formulas match symbols, operators, assumptions, and conditions. |
| Citation fidelity | Sample citations resolve to pages that directly support their claims. |
| Terminology | Core terms are consistent and comply with the selected language mode. |
| Derived documents | Every quick-reference and misconception entry is traceable to verified source evidence. |
| Course map | Canonical JSON and Mermaid source exist; a consistent Mermaid rendering or PDF-native fallback is embedded. |
| Mock exam | When triggered, every question is supported and answerable; keys, calculations/protocols, mark totals, balance, separation of answers, and citations in solutions pass. |
| Build | All requested PDFs exist; the selected backend and any fallback attempts are recorded. LaTeX sources are preserved even when a direct-PDF fallback is used. |
| Visual QA | Rendered PDFs have no missing glyphs, clipping, overlap, broken math, or unusable layout. |

Record counts, samples, commands, artifact paths, selected backend, template mode, missing dependencies, and fallback attempts in `coverage-report.md`. Do not mark a gate PASS solely because the draft looks plausible. A user-approved source-only delivery is `PARTIAL`, never `PASS`.

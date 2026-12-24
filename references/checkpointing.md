# Resume and incremental processing

Run from the skill directory with absolute data paths:
`python scripts/build_manifest.py source-manifest.json L01.pdf L02.pptx`
Pass the complete set every time. Use unique filenames as source_id. The manifest is local, contains hashes and defaults to requiring visual inspection everywhere. After triage remove only confirmed text-only pages from visual_required. If pdfinfo is unavailable, obtain physical counts independently from the viewer, record SHA-256 with a local tool and use the same schema. Never infer counts from ledger rows.

Use the local M3 checkpoint helper with the course output directory, resolved language, depth and mode. Rebuild legacy checkpoints lacking batch fingerprints. Preserve old drafts separately.

```sh
python scripts/resume.py /path/to/course zh deep learn
python scripts/resume.py /path/to/course zh deep learn --record '{"source":"L01.pdf","first":1,"last":20,"ledger":"L01/01.csv","files":["L01/01.tex","L01/01-concepts.json"]}'
```

Record only after verifying the contiguous batch against the source. Supply immutable per-batch files relative to the output directory. Include every extraction dependency in files. Use unique paths per batch and one writer. The helper fingerprints the artifacts and ledger, returns the first gap (null when complete) and indexes primary CSV concepts by physical page. Keep the full many-to-many concept mapping beside the batch. For each turn bring in only relevant excerpts, adjacent definitions and prerequisite pages. Expand conflicting evidence and all supporting images before judging claims. A change to shared definitions or extraction rules requires invalidating affected batches; rebuild when uncertain. Never reuse a checkpoint as a final quality verdict.

- Process contiguous batches sized to context. Save notes, ledger rows and concept IDs with exact citations, verify against the source, then use --record for atomic progress.json replacement. A failed batch leaves the prior checkpoint intact.
- Resume only if hashes and settings agree, files exist, and verified ranges match validated rows. Resume at the first gap. Recheck prior output if any file is inconsistent. Never skip solely on the command's unchanged label.
- Reprocess changed inputs. Exclude absent sources from merging and disclose them. Preserve prior drafts separately. Recompute global ordering, terminology, dependencies and assessment evidence on every run. Changes to syllabus, Revision, exams or assignments invalidate affected priorities and exercises even for unchanged lectures.
- Merge in teaching order, regenerate all derived artifacts and revalidate the entire ledger. Keep checkpoints private.

For an initial scope summary, read workload from resume.py after triage. Save the initial verified_pages as the reuse baseline. At later boundaries compare only with the same manifest and settings, separating newly verified pages from previously verified pages. Restart the baseline after invalidation. complete_files means extraction only. No time or subscription estimates follow from page counts. Keep depth=auto in settings while recording resolved depth on each CSV row. On feedback changing the requested depth, recheck affected notes and dependent exercises.

# Resume and incremental processing

Run from the skill directory with absolute data paths:
`python scripts/build_manifest.py source-manifest.json L01.pdf L02.pptx`
Pass the complete set every time. Use unique filenames as source_id. The manifest is local, contains hashes and defaults to requiring visual inspection everywhere. After triage remove only confirmed text-only pages from visual_required. If pdfinfo is unavailable, obtain physical counts independently from the viewer, record SHA-256 with a local tool and use the same schema. Never infer counts from ledger rows.

Maintain a local progress.json keyed by source_id. Example entry:
```json
{"L01.pdf":{"sha256":"copy actual hash","settings":["zh","deep","learn"],"verified_ranges":[[1,20]],"next_page":21,"files":["L01/notes.tex","L01/coverage.csv","L01/concepts.json"]}}
```
- Process contiguous batches sized to context. Save notes, ledger rows and concept IDs with exact citations, verify against the source, then atomically replace progress.json via a sibling temporary file. A failed batch leaves the prior checkpoint intact.
- Resume only if hashes and settings agree, files exist, and verified ranges match validated rows. Resume at the first gap. Recheck prior output if any file is inconsistent. Never skip solely on the command's unchanged label.
- Reprocess changed inputs. Exclude absent sources from merging and disclose them. Preserve prior drafts separately. Recompute global ordering, terminology, dependencies and assessment evidence on every run. Changes to syllabus, Revision, exams or assignments invalidate affected priorities and exercises even for unchanged lectures.
- Merge in teaching order, regenerate all derived artifacts and revalidate the entire ledger. Keep checkpoints private.

# Interactive practice and study planning

## Route the request

Use the learner's language. A direct request for notes, drills or a paper goes straight to the selected deliverables. Offer an optional five-question diagnostic for personalized study only when useful. Ask at most two decision-changing questions per turn. Never require a target score or invent available time. If diagnosis is declined, plan immediately from course evidence. With very little time give a usable priority list first.

## Turn loop

1. Select different high-priority concepts across chapters for the diagnostic, one question per turn, normally five total. Ground each question in verified materials and keep a private marking rubric with source pages. Use a stable question ID for the same problem, a new ID for a genuine variant, and one primary concept. Check the answer and citations before asking. If evidence is absent, ask for material. Show only the question, never its key or a revealing heading. Offer hints, skip and stop. In mock mode give no hints, grading, answer or revealing evidence before submission.
2. Wait for the student's answer. Mark objective items against the key and open responses against stated criteria. If unclear, ask one targeted clarification without grading. Skip records participation only. When grading give the verdict, specific missed criterion, concise reasoning and physical citation. If the cause is ambiguous, ask, don't guess. For confusion contrast cases, for arithmetic retrace the first error, for missing prerequisites revisit the dependency, for misreading highlight the condition. Follow with a changed-condition question. Never show its answer. Pause immediately on stop.
3. Record one event per attempt. Only an explicit wrong answer moves the concept to reinforce. First independent success or any hinted success gives retest. Two consecutive independent successes on different questions give provisional mastery. Repeating an ID never supplies a second success. A hint breaks the independent streak. A later wrong result returns to reinforce. Skip and unclear leave the state unchanged. No valid evidence means untested. Correct a disputed mark only after rechecking; replace in chronological position and replay. Do not predict grades.
4. Replan with remaining minutes after each task. Respect prerequisites before dependents. Within A, then B, then C order reinforce, untested, retest, provisional. Reserve time for at least one feasible untested A, including prerequisites. Skip an oversized task or shrink to a real short exercise and re-estimate. Explain selection with evidence, status, next action and estimated minutes. List deferred tasks and why. Without a budget give order only. Preserve original lecture order in notes.

## Persistence boundary

Only use the file interface after explicit consent to save or resume this course. Explain that learner-state.json in the course directory stores question, private rubric, source versions, result tags and plan locally. Do not store raw answers. Do not commit, attach, include in public outputs, or read from another course. Use a stable course ID and a separate private directory per course outside source control. Without consent or file access apply the rules in conversation only, no state reads or writes. Never claim persistence when unavailable. Reset only on explicit request. For export give only a requested, sanitized progress summary without rubric or pending solution.

Refresh source-manifest.json from the complete current sources before resuming. Ignore old attempts and pending questions if any supporting file changed or disappeared. Report the stale count, verify sources, ask a fresh variant. If versions match, resume the pending prompt before issuing another. Check rubric privately. Only one writer per course at a time. On failure keep original files and continue in session only.

## File interface

Send one [JSON request](output-schemas.md#m2-private-state) via stdin to
`python /path/to/skill/scripts/study_state.py /path/to/course COURSE_ID --saved`.
Use status before resuming, ask before presenting, hint before giving a hint, answer after grading or skipping, correct after review, plan when priorities change. Reuse the same attempt ID for retries. Never copy private file contents to chat. Report progress, not a full document PASS.

# final-review-slides

[简体中文](README.zh-CN.md)

`final-review-slides` is an agent skill for Codex and DeepSeek Harness that turns PDF and PowerPoint lecture materials into source-cited final-exam review packs and mock exams. It supports English, Chinese, and mixed-language courses while preserving lecture order, technical terminology, formulas, and traceable page or slide references.

## First run

Attach a PDF or PPTX and say `$final-review-slides Help me study this course`. Try one lecture first. Multi-lecture reviews show a verified excerpt and continue without waiting. Say “preview only” to pause, or ask for a full essay argument or a step-by-step circuit derivation.

The workflow reports source and visual page counts plus verified progress. These do not predict subscription usage. Ask for a quick reference only if time is short. [Evaluation and limits](evals/m35/README.md)

## M3 · Context and recovery

Interactive turns load the tutoring guide. Full packs follow the [document workflow](references/document-workflow.md). The [checkpoint helper](references/checkpointing.md) checks saved batch fingerprints and locates the first gap. XeLaTeX templates try local fallback fonts. See the [paired results](evals/m3/README.md) for the scope and timing limits.

## M2 · Optional tutoring

Try “Quiz me one question at a time. I have 20 minutes. Keep this session only.” For a saved course try “Resume yesterday’s unfinished question.” The tutor checks source versions before using prior attempts. It prioritizes prerequisites and weak concepts within the remaining time. A hint or a repeat of the same question cannot establish mastery.

Practice defaults to session only. With explicit consent, use a private course directory outside Git for learner-state.json, which includes a private marking rubric. Never share this file. See [tutoring](references/tutoring.md) and [M2 evaluation](evals/m2/README.md).

## M1 · Evidence checks

The six modes still work as before. The Skill now lists expected concepts before drafting and reviews claims against physical source pages. It checks high-risk items in full and samples other claims by chapter. Missing or conflicting evidence stays visible after at most two targeted repairs.

For a file-based run, keep the two [JSONL evidence files](references/output-schemas.md) beside the manifest, CSV and drafts. After the page check, run `python scripts/validate_claims.py /path/to/output --seed 42`. A nonzero exit blocks full completion. The script checks records and anchors; the host must [read the evidence](references/verification.md). Legacy page ledgers alone cannot certify M1. See [paired experiments](evals/m1/README.md).

## quick start

After installation, attach PDF or PPTX decks and use this prompt in Codex. In DeepSeek Harness, replace the invocation with `/final-review-slides`.

```text
$final-review-slides Prepare a bilingual exam review from these lectures.
mode: cram
exam_in: 2 days
language: bilingual
depth: auto
flashcards: true
```

| Mode | Best for | Default materials |
|---|---|---|
| `review` (default) | Systematic revision | Full notes, quick reference, mistakes guide, course map and an exam when supported |
| `learn` | First pass | Standard pack with prerequisites, worked examples and independent tasks |
| `cram` | Last-minute study | Prioritized plan, quick reference, mistakes and deferred topics |
| `open-book` | Fast lookup | Reference sheet indexed by terms, formulas and pages |
| `practice` | Targeted drills | Chapter and mixed exercises with separate solutions |
| `mock` | Exam simulation | Paper, separate solutions and blueprint |

Mode selects artifacts. Depth controls explanation detail. Optional `flashcards: true` exports UTF-8 `flashcards.tsv`. Every mode retains verification records. Selective outputs distinguish internal coverage from published content. See [study modes and recall](references/review-modes.md).

## Features

- Accepts one or more `.pdf` and `.pptx` lecture decks.
- Reads optional Revision/Review decks, syllabi, assignments, quizzes, midterms, past exams, answer keys, and course outlines.
- Automatically resolves the output language when the user does not specify one.
- Uses Chinese explanations by default while retaining important English definitions, technical terms, proper nouns, abbreviations, formula variables, and exam-relevant original wording.
- Supports `auto`, `zh`, `en`, and `bilingual` language modes.
- Defaults to `auto` with manual `concise`, `comprehensive` and `deep` overrides.
- Builds a global course map before writing lecture-by-lecture summaries.
- Preserves the original lecture and slide sequence in the main review.
- Adds tight citations such as `[Lecture 04, p.17]` and `[Quiz 2, Q3]`.
- Requires visual inspection for formulas, derivations, charts, tables, diagrams, and layout-dependent content.
- Generates source-grounded mock exams with separate solutions when assessment evidence is available or the user requests one.
- Applies blocking quality gates for coverage, depth, ordering, citations, formulas, visual evidence, rendering, and assessment fidelity.
- Runs a small multilingual build preflight before processing the full course and selects a verified PDF backend or stops early.

## Inputs

Required:

- One or more lecture decks in `.pdf` or `.pptx` format.

Optional:

- Revision, Review, Final Review, recap, or summary decks
- syllabus or course outline
- assignments and homework
- quizzes and midterms
- past exams and answer keys

## Default outputs

The skill generates the following core artifacts:

```text
final-review.tex
final-review.pdf
quick-reference.tex
quick-reference.pdf
mistakes-and-distinctions.tex
mistakes-and-distinctions.pdf
coverage-report.md
course-map.json
course-map.mmd
```

When mock-exam generation is triggered, it also produces:

```text
mock-exam.tex
mock-exam.pdf
mock-exam-solutions.tex
mock-exam-solutions.pdf
mock-exam-blueprint.md
```

The generated LaTeX sources are retained so users can revise typography, content, or page layout later.

## Installation

### Codex

Clone the repository into your personal Codex skills directory:

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/chowkayee11/final-review-slides.git \
  ~/.codex/skills/final-review-slides
```

Restart Codex or begin a new task so the skill can be discovered.

### DeepSeek Harness

Install it in a user-level skill root:

```bash
mkdir -p ~/.dsh/skills
git clone https://github.com/chowkayee11/final-review-slides.git \
  ~/.dsh/skills/final-review-slides
```

Or install it for one repository:

```bash
mkdir -p .dsh/skills
git clone https://github.com/chowkayee11/final-review-slides.git \
  .dsh/skills/final-review-slides
```

DeepSeek Harness also scans `.agents/skills` and `~/.agents/skills`. Keep `SKILL.md` directly inside the `final-review-slides` directory; deeper nesting is not discovered.

## Usage

Invoke the skill by name and provide the course-material path:

```text
Use $final-review-slides to read all lecture materials in
/path/to/course/lectures and generate a comprehensive final-review pack.
```

Specify language and depth when needed:

```text
Use $final-review-slides with language=bilingual and depth=deep.
Include the Revision deck, quizzes, and past exams, and generate a mock exam
with a separate solution booklet.
```

A Chinese request works as well:

```text
使用 $final-review-slides 读取这个目录中的全部讲义。
采用中文讲解并保留重要英文术语，生成完整复习资料和一套模拟题。
```

In DeepSeek Harness, invoke it explicitly with:

```text
/final-review-slides Read all lecture materials in /path/to/course and create a comprehensive review pack.
```

## Language behavior

| Mode | Behavior |
|---|---|
| `auto` | Chinese explanations with important English source wording retained; follows the source language only when explicitly requested. |
| `zh` | Chinese primary text with English technical terminology preserved where useful. |
| `en` | Natural academic English with source-language terminology retained when necessary. |
| `bilingual` | A selected primary language for explanations and a secondary language for terminology, concise definitions, and exam wording. |

The skill does not translate variables, standard abbreviations, theorem names, algorithm names, or formal notation.

## Explanation depth

| Level | Intended use |
|---|---|
| `auto` | Default. Deep treatment for priority topics, derivations and essays. |
| `concise` | Faster review with compact explanations; source coverage is still mandatory. |
| `comprehensive` | Teaching-oriented review with definitions, intuition, mechanisms, conditions, examples, distinctions, and citations. |
| `deep` | More detailed derivations, protocol traces, worked applications, and boundary-case analysis. |

Mentioning a topic title or keyword does not count as explaining it. Explicit Revision topics and high-importance concepts must receive complete explanations.

## Mock-exam generation

The skill builds an exam blueprint before writing questions. Evidence is prioritized as follows:

1. Explicit Revision/Review and syllabus statements
2. Past exams
3. Quizzes and assignments
4. Lecture examples

Questions are newly written or meaningfully varied by default. The question paper does not contain answers or revealing citations. The separate solution booklet includes model answers, working or reasoning, marking points, common errors, difficulty, assessed concepts, and source citations.

The validator checks answerability, topic and difficulty balance, total marks, single-choice answer uniqueness, formula and protocol correctness, and unsupported content.

## Course-map rendering

`course-map.json` is the canonical course structure. The skill derives `course-map.mmd` from it and uses a privacy-safe rendering ladder:

1. Render Mermaid locally when a trusted browser runtime is permitted.
2. If local browser execution is blocked, generate a PDF-native LaTeX hierarchy from the same JSON and embed it in `final-review.pdf`.
3. Use a remote Mermaid renderer only with explicit user consent, because remote rendering transmits the course structure to a third party.

The Mermaid source is always preserved. The skill never attempts to bypass the execution sandbox.

## PDF build fallback

Before deep drafting, the skill compiles a one-page Chinese/English/math smoke test. It prefers a harness-native LaTeX compiler, then an installed LaTeX engine, a reduced template, and finally a supported direct-PDF backend while retaining `.tex` sources. If no PDF path works, it asks before continuing with source-only delivery instead of revealing the blocker after the full course has been processed.

## Quality gates

Completion requires, as applicable:

- every supplied source is inventoried and classified;
- lecture ordering is supported by evidence;
- every page or slide has a valid coverage disposition;
- the main review follows lecture and intra-lecture order;
- every explicit Revision topic maps to a complete explanation;
- formulas and visually dependent content are verified against rendered source pages;
- sampled citations resolve to directly supporting pages;
- derived reference sheets remain traceable to source evidence;
- all requested PDFs build with the selected backend and retain TeX sources;
- every generated PDF passes visual inspection;
- mock-exam questions and solutions pass assessment-specific validation.

The skill reports verified coverage numerically and discloses exclusions or unresolved uncertainty instead of claiming unsupported perfection.

## Resuming work and migrating older ledgers

The agent maintains `progress.json` using the [checkpoint workflow](references/checkpointing.md). The script detects changes with SHA-256. Pass the full input set with unique filenames every time. For legacy CSVs, generate an independent manifest and populate `visual_check` with `checked` plus findings in `notes`, or `not_required` for confirmed nonvisual pages.

Run these maintenance commands from the repository root with Python 3.9+ and, for automatic PDF counts, `pdfinfo`. The first command flags every page for inspection. Triage pages and complete the CSV before running the second command.

```sh
python scripts/build_manifest.py source-manifest.json L01.pdf L02.pptx
python scripts/validate_coverage.py coverage.csv --manifest source-manifest.json
python -m unittest discover -s tests
```

The script checks structure only. Overall `PASS` requires every applicable gate. Use `PARTIAL` only for explicitly accepted limitations and `FAIL` for other blockers.

## Repository structure

```text
final-review-slides/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── assets/
│   ├── build-smoke-test.tex
│   └── review-template.tex
├── references/
│   ├── adaptive-review.md
│   ├── document-workflow.md
│   ├── tutoring.md
│   ├── verification.md
│   ├── checkpointing.md
│   ├── document-design.md
│   ├── review-modes.md
│   ├── bilingual-writing.md
│   ├── build-and-render.md
│   ├── mock-exam.md
│   ├── output-schemas.md
│   ├── quality-gates.md
│   └── source-and-priority.md
├── tests/
└── scripts/
    ├── resume.py
    ├── study_state.py
    ├── build_manifest.py
    ├── validate_claims.py
    └── validate_coverage.py
```

## Limitations

- Output quality depends on source readability and completeness.
- Image-only or low-quality scans may require OCR and additional visual verification.
- Animation sequences in PowerPoint may need slide-by-slide reconstruction.
- The skill does not treat inferred exam priorities as instructor-confirmed facts.
- Remote Mermaid rendering is disabled unless the user explicitly authorizes it.

## Contributing

Issues and pull requests are welcome. Changes to workflow or output requirements should preserve source traceability, strict lecture order, visual verification, and blocking quality gates.


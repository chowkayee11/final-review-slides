# Final Review Slides

[简体中文](README.zh-CN.md)

Turn PDF or PPTX lectures into study notes with original page references in Codex or DeepSeek Harness. You can also request a lookup sheet, take a mock exam or practice one question at a time.

**Already installed?** Attach your slides in Codex and send this prompt. In DeepSeek Harness, replace the first word with `/final-review-slides`.

```text
$final-review-slides Help me study this course in English. Follow lecture order, explain the key ideas and cite the original pages. Save the files in a folder called Final Review.
```

## 1. Install

Run the command for your app once in a terminal.

**Codex**

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/chowkayee11/final-review-slides.git ~/.codex/skills/final-review-slides
```

**DeepSeek Harness**

```bash
mkdir -p ~/.dsh/skills
git clone https://github.com/chowkayee11/final-review-slides.git ~/.dsh/skills/final-review-slides
```

Alternatively, select **Code → Download ZIP** on GitHub. Extract the archive, rename the folder containing `SKILL.md` to `final-review-slides`, and place it in the corresponding `skills` directory above. Start a new chat. If the skill is missing, restart the app and check that `SKILL.md` sits directly inside `final-review-slides`.

## 2. Add your lectures

Attach at least one PDF or PPTX, or point the app to a course folder it can read. Keep courses separate and use unique filenames. Include any revision slides, syllabus, assignments, quizzes, past papers and answer keys to help identify exam priorities and question formats.

Try one lecture first. Once you like the result, ask the assistant to continue with the remaining lectures at the same level of detail.

```text
$final-review-slides Read the Lectures folder in this workspace. In English, explain one key idea from the first lecture and give me a worked example. Stop after the sample.
```

For a full multi-lecture review, the assistant previews a representative passage and keeps going. You can ask for changes such as “Write the essay answer in full paragraphs” or “Show how you checked the transistor operating region and units.”

## 3. Choose how to study

Add a request after the skill name. You can skip the mode labels. Ask for English explicitly if needed.

| Goal | Mode | Example request |
|---|---|---|
| Start from scratch | `learn` | Explain the prerequisites, walk me through an example, then give me a problem to try. |
| Review the course | `review` (default) | Make notes in lecture order, a quick reference and a mistakes guide. Highlight topics the instructor emphasized. |
| Study under time pressure | `cram` | I have 90 minutes left. Prioritize topics and tell me what to defer. |
| Prepare for an open-book exam | `open-book` | Index terms and formulas with conditions of use and slide numbers. |
| Practice specific topics | `practice` | Give me drills for lectures 3 and 4, then mixed problems. Keep solutions separate. |
| Simulate the exam | `mock` | Match the format and marks of the past paper using new questions. Put marking points in a separate answer key. |

**For interactive practice**, try this prompt.

```text
$final-review-slides Give me a five-question diagnostic in English. Ask one question at a time. Wait for my answer before explaining mistakes and citing the relevant slide.
```

Practice stays in the current chat by default. To resume later, explicitly ask to save progress in a private course directory. Reopen that directory and ask to continue the unfinished question. Keep `learner-state.json` private because it contains pending questions and marking criteria.

### Optional settings

The default language is Chinese with important English wording retained. Depth adapts to each topic. You can specify preferences in plain language or use these settings.

```text
$final-review-slides
mode: cram
exam_in: 2 days
language: en
depth: deep
flashcards: true
```

- Choose `auto`, `zh`, `en` or `bilingual` for language.
- Choose `auto`, `concise`, `comprehensive` or `deep` for depth.

## 4. Find your files

Open your chosen output folder. The files depend on what you requested.

| To find | Open |
|---|---|
| Full notes and course map | `final-review.pdf` |
| Quick reference and common mistakes | `quick-reference.pdf`, `mistakes-and-distinctions.pdf` |
| Drills and worked solutions | `practice.pdf`, `practice-solutions.pdf` |
| Mock exam and marking guide | `mock-exam.pdf`, `mock-exam-solutions.pdf` |
| Importable flashcards | `flashcards.tsv` |
| Page coverage, unresolved points and build issues | `coverage-report.md` |

**Large course?** Start with a quick reference or selected lectures. After an interruption, keep the original sources and output directory, provide the complete file list and ask to resume from the first unverified page. Time and usage depend on page count, visual content and requested outputs.

**Missing PDF?** Check the coverage report or chat for errors. PDF delivery requires working build and rendering tools. Ask the assistant to check fonts and dependencies, or explicitly request editable `.tex` sources first.

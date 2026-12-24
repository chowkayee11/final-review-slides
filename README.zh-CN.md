# Final Review Slides

[English](README.md)

把 PDF 或 PPTX 课件交给 Codex 或 DeepSeek Harness，按授课顺序整理成带原始页码的复习笔记。你也可以只做一张速查表、生成模拟卷，或让它一次考你一道题。

**已经安装？** 在 Codex 中附上课件，直接发送下面这句话。使用 DeepSeek Harness 时，把开头换成 `/final-review-slides`。

```text
$final-review-slides 帮我复习这门课。按课件顺序讲清重点，保留英文术语，标出原始页码。把结果放到“期末复习”文件夹。
```

## 1. 安装

选择你正在使用的工具。在终端运行对应命令，安装一次即可。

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

也可以在 GitHub 点击 **Code → Download ZIP**。解压后把包含 `SKILL.md` 的文件夹改名为 `final-review-slides`，放入上面对应的 `skills` 目录。新建对话；如果找不到技能，重启应用并检查目录中有没有多套一层文件夹。

## 2. 准备课件

上传至少一份 PDF 或 PPTX，或在对话里指定工具能读取的课程文件夹。建议每门课单独放一个文件夹，文件名不要重复。老师的复习提纲、课程大纲、作业、测验、往年卷和答案也可以一起提供，方便判断范围和题型。

第一次用，建议先试一讲。满意后，在同一对话里说“按这个详细程度继续整理剩下的课件”。

```text
$final-review-slides 读取当前目录下的“课件”文件夹。先只做第一讲，给我看一个重点的完整讲解和一道带解析的例题，做完先停。
```

直接要求整理多讲时，默认会先展示代表性片段并继续处理。想中途调整，可以说“论述题写成考场上能直接作答的段落”或“电路题补上工作区判断、公式代入和单位检验”。

## 3. 按复习目标提问

在技能名后加上右侧的要求即可。模式名可省略。

| 目标 | 模式 | 可以直接说 |
|---|---|---|
| 从零开始 | `learn` | 我基础薄弱。先补前置知识，再带我做一道例题，最后留一道题让我自己做。 |
| 系统复习 | `review`（默认） | 按讲次整理笔记、速查表和易错点，标出老师明确强调的内容。 |
| 考前冲刺 | `cram` | 明天考试，只剩 90 分钟。按优先级安排复习，列出时间不够时可以暂缓的内容。 |
| 开卷查找 | `open-book` | 做一份可检索的中英文术语和公式索引，写明适用条件与课件页码。 |
| 专项练习 | `practice` | 针对第 3、4 讲先出章节题，再出综合题，答案和解析单独放。 |
| 模拟考试 | `mock` | 参考往年卷的题型和分值出一套新卷，试卷与答案分开，解析列出得分点。 |

**想一题一题练**，可以这样开始：

```text
$final-review-slides 先用 5 道题帮我查漏补缺。一次只问一道，等我回答后再批改，指出错因和对应课件页码。
```

默认只在当前对话练习。想跨天继续，请明确说“把进度保存在本课程的私人目录里”，下次打开同一目录说“继续上次没答完的题”。本地的 `learner-state.json` 包含待答题和评分要点，请勿分享。

### 可选设置

不填参数时，默认用中文讲解、保留重要英文原文，并按知识点自动选择深度。需要全英文、深度推导或闪卡时，可以直接说明，也可以这样写：

```text
$final-review-slides
mode: cram
exam_in: 2 days
language: bilingual
depth: deep
flashcards: true
```

- 语言：`auto` 自动、`zh` 中文、`en` 英文、`bilingual` 双语。
- 深度：`auto` 按考点调整、`concise` 精简、`comprehensive` 完整、`deep` 深入推导。

## 4. 查看结果

打开指定的输出文件夹。生成哪些文件取决于你选择的任务。

| 想看什么 | 打开哪个文件 |
|---|---|
| 完整笔记与课程知识图 | `final-review.pdf` |
| 考前速查与易错辨析 | `quick-reference.pdf`、`mistakes-and-distinctions.pdf` |
| 专项练习与解析 | `practice.pdf`、`practice-solutions.pdf` |
| 模拟卷与评分点 | `mock-exam.pdf`、`mock-exam-solutions.pdf` |
| 可导入的闪卡 | `flashcards.tsv` |
| 已覆盖的页码、待确认内容和生成问题 | `coverage-report.md` |

**课件很多？** 可以先要一份速查表，或指定只做某几讲。中断后保留原课件和输出目录，提供完整文件列表并说“核对已有进度，从第一个缺口继续”。处理时间和额度消耗会受页数、图表和输出要求影响。

**没有生成 PDF？** 查看核验报告或对话中的报错。PDF 输出需要可用的编译与渲染工具。可以让助手检查缺失的字体和依赖，或明确要求先交付可编辑的 `.tex` 源文件。

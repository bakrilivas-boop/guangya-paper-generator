---
name: guangya-paper-generator
description: Generate or update a Word DOCX paper for the Guangya Wisdom course using the exact local template format. Use when the user asks to create a new 《广亚智慧》课程论文, reuse the existing cover template, change student fields such as name/class/student ID/teacher, produce a fresh paper with similar requirements, or package the workflow for repeated use.
---

# Guangya Paper Generator

Use this skill to generate a new `.docx` course paper that follows the local 《广亚智慧》论文模板 and the attached format rules. The output must be a new paper each time: keep the same template and requirements, but rewrite the body content with new wording, structure, and emphasis.

## Required Inputs

Collect or infer these fields:

- `name`: student name
- `student_id`: student ID
- `class_name`: class name
- `teacher`: course teacher
- `college`: default `信息工程学院` unless user says otherwise
- optional: `birth_year`, `gender`, `native_place`, `email` for the first-page author-profile footnote

If optional footnote values are missing, use `未提供` rather than inventing facts.

## Workflow

1. Read `references/format_requirements.md`, `references/knowledge_points.md`, and `references/founder_books.md`.
2. Create a fresh paper concept grounded in the template sample and Guangya Wisdom course materials. Do not reuse the previous essay verbatim. Select at least 4 relevant knowledge points from `knowledge_points.md` and 3-6 appropriate references from `founder_books.md`.
   - Treat the template sample as the content model: the paper should mainly analyze 王广亚先生、王广亚精神/广亚智慧, and related ideas such as 劳动教育、养成教育、应用型教育、升达精神, or “伦理·创新·品质·绩效”.
   - Do not invent a generic professional-development or computer-major essay. The student's major may be used only as an application lens after the Wang Guangya/Guangya Wisdom concept has been explained.
   - Build every main section from a named course knowledge point first, then connect it to the student major, campus learning, or practice path.
   - Prefer a short Chinese title: 12-16 Chinese characters is ideal; never exceed 20 Chinese characters.
   - Avoid long title strings on the cover because they can break the underline alignment.
3. Draft content in this order:
   - Chinese title
   - author name
   - Chinese unit
   - Chinese abstract
   - Chinese keywords
   - English title
   - English author in pinyin
   - English unit
   - English abstract
   - English keywords
   - CLC number
   - body
   - references
4. Write a content JSON matching `references/content_schema.md`.
5. Run `scripts/generate_guangya_paper.py` with the local template in `assets/guangya_template.docx`.
   - This is mandatory. Do not reconstruct the cover manually in another editor/model using tabs, arrows, full-width spaces, square placeholders, or typed underline characters.
   - Other software should only draft the content JSON and call this script. The cover must be produced by the script's fixed table-border routine.
   - The script must strip any placeholder footnotes inherited from the template before adding the current author-profile footnote.
   - The script must finish with `WordLayoutOK`; if it raises a layout error, fix the content or script before delivering the DOCX.
6. Validate with Word automation when available:
   - file opens without repair
   - cover stays on page 1
   - cover date `2026 年 6 月` remains on page 1; it must not move to page 2
   - body title starts on page 2
   - no old template body text remains
   - teacher and student fields are correct
   - printed cover underline fields are the same fixed width and aligned
   - the author-profile footnote exists on the article author name, not on the cover `姓名` field
   - Chinese body is at least 3000 Chinese characters before references
   - English title/author/unit/abstract/keywords and CLC number exist
7. If LibreOffice/soffice rendering is available, render and visually inspect. If not available, state that Word open/layout checks were used.

## Cover Requirements

Preserve the template cover rather than redesigning it.

- Keep the top school banner from the template.
- Keep A4 page geometry and margins from the template.
- Keep the cover as page 1, keep the date visible on page 1, and force a page break immediately after the date.
- `学院` row: 黑体, 26 pt, bold. The label text must match the template exactly as `学 院：` with one internal half-width space; the value is centered on a fixed-width bottom border.
- `题目/班级/姓名/学号/授课教师` rows: 黑体, 18 pt. Labels share one fixed column; values share one fixed-width bottom-border column.
- The two-character labels must keep the template's internal spacing: `题    目`, `班    级`, `姓    名`, `学    号`. These labels should visually align with the four-character `授课教师` label.
- Underline fields must be table-cell bottom borders or an equivalent fixed border line, not underlined spaces, tabs, or underlining only the typed words. This is required because printed output can shift when spaces are underlined.
- Cover table cells must be vertically centered so the `学 院：` row and lower field rows sit at the same visual height as the original template paragraphs, not at the top of the cell.
- Cover field tables must not add extra left indentation beyond the original template text boundary; their left edge starts at the page text boundary so the `学 院：` / `题    目` labels are not shifted right.
- Cover labels should be ordinary Chinese label text in the left table column. Do not insert placeholder squares, arrows, tab characters, or full-width padding between label characters. The only intentional internal spacing is the template's `学 院：` and the lower two-character labels `题    目` / `班    级` / `姓    名` / `学    号`.
- Capture and preserve the date paragraph before replacing cover fields. After replacing the cover, keep exactly four blank returns between the `授课教师` row and `2026 年 6 月`, while keeping the date on page 1.
- Use the teacher name provided by the user.

## Content Rules

Every generation should create a new paper, not a light edit of the prior one. Vary at least:

- title or subtitle wording, while keeping the title centered on 王广亚/广亚智慧/升达精神/劳动教育/养成教育/应用型教育 rather than a generic major topic
- section headings
- examples from student/professional learning
- paragraph ordering and emphasis
- wording of abstract and conclusion

Strictly keep the topic related to 王广亚先生、广亚智慧、升达文化、劳动教育、应用型教育、养成教育、升达精神、伦理创新品质绩效. Connect it to the student's major only where appropriate; the major must not replace the Guangya/Wang Guangya main line.

Content grounding gate:

- Before drafting, identify the course-source anchors that will drive the paper, such as 王广亚求学创业经历、艰苦办学、应用型高校、劳动教育、养成教育、升达精神、“伦理·创新·品质·绩效”、做人第一、立志持志守志、勤俭朴实.
- The title, abstract, opening section, and conclusion must visibly point back to 王广亚先生 or 广亚智慧/升达精神.
- Each body section should first discuss a Guangya/Wang Guangya concept, then discuss its practice path or connection to student learning. Avoid starting from unrelated technology trends, job-market claims, or unsupported outside facts.
- If a paragraph could fit any ordinary computer-major essay after deleting “广亚智慧” or “王广亚”, rewrite it with a concrete course concept from `knowledge_points.md`.

Title style:

- Prefer concise titles such as `王广亚精神与成长`, `广亚智慧与养成教育`, `升达精神与专业学习`, `劳动教育与广亚智慧`.
- The cover title must fit on one line. Keep `title_cn` within 16 Chinese-character visual width; if more detail is needed, put it in `subtitle_cn` after the article title, not in the cover title field.

Before drafting, explicitly ground the paper in the source references:

- Use `references/knowledge_points.md` for course concepts and section ideas.
- Use `references/founder_books.md` for reference-list candidates.
- The original source files are also stored in `assets/source_materials/knowledge_points.docx` and `assets/source_materials/founder_books.doc` for tools that prefer original Word files.

## Script Usage

Use the bundled script:

```powershell
& "C:\Users\1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" `
  "C:\Users\1\.codex\skills\guangya-paper-generator\scripts\generate_guangya_paper.py" `
  --content-json "C:\path\to\content.json" `
  --output "C:\path\to\202505050226梁嘉文.docx" `
  --name "梁嘉文" `
  --student-id "202505050226" `
  --class-name "计算机科学与技术本科二班" `
  --teacher "宋凤霞"
```

If `--template` is omitted, the script uses `assets/guangya_template.docx`.

The script tries to add a real Word footnote using Word COM on Windows. If Word COM is unavailable, add the author-profile footnote manually or disclose that the real footnote could not be inserted.

## Validation Notes

Do not trust DOCX generation by structure alone. At minimum, run Word automation to open the document, count pages, inspect key paragraphs, and verify footnotes. A correct final document should show:

- cover fields on page 1
- cover field lines implemented as fixed table/border lines, with matching start and end positions after printing
- date paragraph on page 1, followed by a page break
- exactly four blank returns between the `授课教师` row and the date
- article title on page 2
- English front matter before正文
- references after正文
- one author-profile footnote on the article author name
- footnote reference page is page 2 or later; it must not attach to the cover `姓名` field
- no leftover placeholder footnotes from the template
- no leftover template article such as `新时代王广亚劳动教育思想...`

# Guangya Wisdom Paper Format Requirements

Use these requirements for every generated paper.

## Template And Cover

- Use `assets/guangya_template.docx` unless the user gives a newer template.
- Preserve the template's school banner and cover page rhythm.
- Cover fields:
  - 学院: 黑体 26 pt bold; label text must be exactly `学 院：` with one internal half-width space.
  - The `学 院：` label must start at the same page text-boundary coordinate as the template and be vertically aligned with the original template baseline.
  - 题目、班级、姓名、学号、授课教师: 黑体 18 pt.
  - Two-character labels must keep the template spacing: `题    目`, `班    级`, `姓    名`, `学    号`, aligned with `授课教师`.
  - Use aligned fixed-width underlined fields, not short underlines under only the text.
  - For print reliability, implement the underlines as fixed-width table-cell bottom borders or equivalent fixed border lines. Do not use underlined spaces, tabs, or font-dependent padding as the final method.
  - Do not use tab arrows, placeholder squares, full-width padding, or typed underline runs on the cover.
  - The lower cover rows must use the same label column width and the same value-line width so every underline starts and ends at the same horizontal position.
  - The lower cover field table must also start at the template text boundary; do not add extra left indentation that shifts `题    目` and following labels to the right.
  - Keep all cover fields on page 1.
  - Keep exactly four blank returns between the `授课教师` row and the date, matching the template.
  - Keep the cover date on page 1, preferably near the bottom as in the template.
  - Insert/keep a page break immediately after the date so the article starts on page 2.

## Article Order

The paper must include, in this order:

1. 题名
2. 作者姓名
3. 作者单位
4. 摘要
5. 关键词, 1-3 items
6. 英文题名
7. 英文作者, pinyin
8. 单位英译名
9. 英文摘要
10. 英文关键词
11. 中图分类号
12. 正文
13. 参考文献

## Length And Content

- The paper body should be at least 3000 Chinese characters before references.
- Chinese title should be concise: 12-16 Chinese characters is ideal. The cover `title_cn` should not exceed 16 Chinese-character visual width; longer explanations belong in `subtitle_cn`.
- Keep the cover title short enough to stay on one line and preserve underline alignment.
- English title should correspond to the Chinese title and usually not exceed 10 content words.
- Chinese abstract should be report-style, 100-300 Chinese characters, covering purpose, method, result, and conclusion.
- English abstract should correspond to the Chinese abstract.
- Headings may use: 一、（一）、1、（1）.
- The body must match the title and avoid 文不对题.
- The template sample centers on 王广亚思想 and its 内涵、特征、实践路径. Generated papers must likewise center on 王广亚先生、广亚智慧、王广亚精神、升达精神, or related course concepts such as 劳动教育、养成教育、应用型教育、“伦理·创新·品质·绩效”.
- A student major may appear as an application perspective, but it must not become the primary thesis. Avoid generic computer-major essays that only mention 广亚智慧 in passing.
- The title, abstract, first body section, and conclusion should all visibly connect to Wang Guangya/Guangya Wisdom source material.
- Each major section should be grounded in at least one point from `knowledge_points.md`; unsupported outside claims or invented topic expansions should be avoided.

## References

- Use important references and keep the list under 15 items.
- Avoid random non-authoritative web sources.
- Book format: `[编号] 作者.书名[M].出版地：出版者，出版年.`
- Journal format: `[编号] 作者.题名[J].刊名，出版年，卷（期）：起讫页码.`
- For this course, 王广亚先生相关著作 are acceptable course-specific references even if not within 3-5 years.

## First-Page Footnote

Add a real Word footnote on the first page article author name:

`作者简历：姓名（出生年－），性别，籍贯，学位，研究方向；E-mail地址。`

If values are unknown, use `未提供`.

## Printing

The template requirement says black-and-white printing, double-sided printing, left binding.

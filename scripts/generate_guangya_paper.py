import argparse
import json
import os
import subprocess
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Pt
from lxml import etree


SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE = SKILL_DIR / "assets" / "guangya_template.docx"


def set_run_font(run, font_name="宋体", size=12, bold=None):
    run.font.name = font_name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size)
    run.bold = bold


def add_run(p, text, font="宋体", size=12, bold=None):
    r = p.add_run(text)
    set_run_font(r, font, size, bold)
    return r


def clear_paragraph(p):
    p._p.clear_content()


def fmt_para(p, align=None, line=1.5, first=None):
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    if line is not None:
        pf.line_spacing = line
    if first is not None:
        pf.first_line_indent = Pt(first)


def remove_paragraph(p):
    p._element.getparent().remove(p._element)


def remove_paragraphs_after(doc, anchor_paragraph):
    remove_tail = False
    for p in list(doc.paragraphs):
        if p._element is anchor_paragraph._element:
            remove_tail = True
            continue
        if remove_tail:
            remove_paragraph(p)


def remove_blank_paragraphs_before(anchor_paragraph, max_remove=2):
    body = anchor_paragraph._element.getparent()
    children = list(body)
    anchor_index = children.index(anchor_paragraph._element)
    removed = 0
    index = anchor_index - 1
    while index >= 0 and removed < max_remove:
        el = children[index]
        text = "".join(el.xpath(".//w:t/text()")).strip()
        has_break = bool(el.xpath(".//w:br"))
        if el.tag == qn("w:p") and not text and not has_break:
            body.remove(el)
            removed += 1
        elif el.tag != qn("w:p"):
            index -= 1
            continue
        else:
            break
        index -= 1


def visual_units(text):
    return sum(0.5 if ord(ch) < 128 else 1 for ch in text)


def validate_cover_title(title):
    if visual_units(title) > 16:
        raise ValueError(
            "封面题目过长，容易换行破坏模板。请把 title_cn 控制在 16 个汉字宽度以内，"
            "更长说明放到 subtitle_cn 或正文标题下。"
        )


def validate_content_grounding(content):
    title = content.get("title_cn", "") + content.get("subtitle_cn", "")
    abstract = content.get("abstract_cn", "")
    keywords = "；".join(content.get("keywords_cn", []))
    paragraphs = "".join(item.get("text", "") for item in content.get("paragraphs", []))
    full_text = title + abstract + keywords + paragraphs

    title_anchors = [
        "王广亚",
        "广亚",
        "升达",
        "劳动教育",
        "养成教育",
        "应用型",
        "伦理",
        "创新",
        "品质",
        "绩效",
    ]
    if not any(term in title for term in title_anchors):
        raise ValueError(
            "题目必须围绕王广亚、广亚智慧、升达精神、劳动教育、养成教育、应用型教育或"
            "伦理创新品质绩效等课程主题，不能写成泛泛的专业题目。"
        )

    if "王广亚" not in full_text and "广亚智慧" not in full_text and "升达精神" not in full_text:
        raise ValueError("正文必须明确围绕王广亚先生、广亚智慧或升达精神展开。")

    course_terms = [
        "王广亚",
        "广亚智慧",
        "升达精神",
        "劳动教育",
        "养成教育",
        "应用型",
        "伦理",
        "创新",
        "品质",
        "绩效",
        "做人第一",
        "勤俭",
        "艰苦",
        "立志",
        "持志",
        "守志",
        "升达文化",
    ]
    used_terms = [term for term in course_terms if term in full_text]
    if len(used_terms) < 5:
        raise ValueError(
            "内容与课程知识点结合不够。至少应明显使用王广亚精神、劳动教育、养成教育、"
            "应用型教育、升达精神、伦理创新品质绩效等多个来源概念。"
        )


def set_table_fixed_layout(table):
    tbl_pr = table._tbl.tblPr
    layout = tbl_pr.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = etree.SubElement(tbl_pr, qn("w:tblLayout"))
    layout.set(qn("w:type"), "fixed")


def set_table_borders_nil(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = etree.SubElement(tbl_pr, qn("w:tblBorders"))
    for edge in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = etree.SubElement(borders, qn(f"w:{edge}"))
        el.set(qn("w:val"), "nil")


def set_cell_border(cell, bottom=False):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = etree.SubElement(tc_pr, qn("w:tcBorders"))
    for edge in ["top", "left", "right"]:
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = etree.SubElement(borders, qn(f"w:{edge}"))
        el.set(qn("w:val"), "nil")
    el = borders.find(qn("w:bottom"))
    if el is None:
        el = etree.SubElement(borders, qn("w:bottom"))
    if bottom:
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
    else:
        el.set(qn("w:val"), "nil")


def set_cell_margins(cell, top=0, left=0, bottom=0, right=0):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = etree.SubElement(tc_pr, qn("w:tcMar"))
    for edge, value in [("top", top), ("left", left), ("bottom", bottom), ("right", right)]:
        el = tc_mar.find(qn(f"w:{edge}"))
        if el is None:
            el = etree.SubElement(tc_mar, qn(f"w:{edge}"))
        el.set(qn("w:w"), str(int(value * 20)))
        el.set(qn("w:type"), "dxa")


def set_cell_no_wrap(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    if tc_pr.first_child_found_in("w:noWrap") is None:
        etree.SubElement(tc_pr, qn("w:noWrap"))


def set_cell_width(cell, width_pt):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.first_child_found_in("w:tcW")
    if tc_w is None:
        tc_w = etree.SubElement(tc_pr, qn("w:tcW"))
    tc_w.set(qn("w:w"), str(int(width_pt * 20)))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, indent_pt, label_w_pt, field_w_pt):
    set_table_fixed_layout(table)
    set_table_borders_nil(table)
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = etree.SubElement(tbl_pr, qn("w:tblW"))
    tbl_w.set(qn("w:w"), str(int((label_w_pt + field_w_pt) * 20)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = etree.SubElement(tbl_pr, qn("w:tblInd"))
    tbl_ind.set(qn("w:w"), str(int(indent_pt * 20)))
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    if grid is None:
        grid = etree.SubElement(table._tbl, qn("w:tblGrid"))
    for child in list(grid):
        grid.remove(child)
    for width_pt in (label_w_pt, field_w_pt):
        col = etree.SubElement(grid, qn("w:gridCol"))
        col.set(qn("w:w"), str(int(width_pt * 20)))

    for row in table.rows:
        set_cell_width(row.cells[0], label_w_pt)
        set_cell_width(row.cells[1], field_w_pt)


def set_row_exact_height(row, height_pt):
    row.height = Pt(height_pt)
    row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    tr_pr = row._tr.get_or_add_trPr()
    tr_height = tr_pr.first_child_found_in("w:trHeight")
    if tr_height is None:
        tr_height = etree.SubElement(tr_pr, qn("w:trHeight"))
    tr_height.set(qn("w:val"), str(int(height_pt * 20)))
    tr_height.set(qn("w:hRule"), "exact")
    if tr_pr.first_child_found_in("w:cantSplit") is None:
        etree.SubElement(tr_pr, qn("w:cantSplit"))


def cover_field_table(
    doc,
    anchor_paragraph,
    rows,
    indent_pt=54,
    label_w_pt=90,
    field_w_pt=270,
    label_size=18,
    value_size=18,
    bold=None,
    row_height_pt=34,
    text_space_before_pt=0,
):
    table = doc.add_table(rows=len(rows), cols=2)
    table.autofit = False
    set_table_geometry(table, indent_pt, label_w_pt, field_w_pt)

    for row, (label, value) in zip(table.rows, rows):
        set_row_exact_height(row, row_height_pt)
        label_cell, field_cell = row.cells
        for cell in row.cells:
            set_cell_margins(cell, top=0, left=0, bottom=0, right=0)
            set_cell_no_wrap(cell)
            set_cell_border(cell, bottom=False)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_border(field_cell, bottom=True)

        lp = label_cell.paragraphs[0]
        fp = field_cell.paragraphs[0]
        fmt_para(lp, align=WD_ALIGN_PARAGRAPH.RIGHT, line=None, first=None)
        fmt_para(fp, align=WD_ALIGN_PARAGRAPH.CENTER, line=None, first=None)
        for p in (lp, fp):
            p.paragraph_format.space_before = Pt(text_space_before_pt)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
        add_run(lp, label, "黑体", label_size, bold)
        add_run(fp, value, "黑体", value_size, bold)

    anchor_paragraph._p.addnext(table._tbl)
    anchor_paragraph._element.getparent().remove(anchor_paragraph._element)
    return table


def add_body_para(doc, text="", bold=False, first=24.0, align=None):
    p = doc.add_paragraph()
    fmt_para(p, align=align, line=1.5, first=first)
    if text:
        add_run(p, text, "宋体", 12, True if bold else None)
    return p


def add_labeled_para(doc, label, text, first=24.1):
    p = doc.add_paragraph()
    fmt_para(p, line=1.5, first=first)
    add_run(p, label, "宋体", 12, True)
    add_run(p, text, "宋体", 12, None)
    return p


def strip_existing_footnotes(docx_path):
    w_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    rel_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    ct_ns = "http://schemas.openxmlformats.org/package/2006/content-types"
    ns = {"w": w_ns}
    qn_w = lambda tag: f"{{{w_ns}}}{tag}"

    path = Path(docx_path)
    tmp = path.with_suffix(".strip.tmp.docx")
    with zipfile.ZipFile(path, "r") as zin:
        files = {name: zin.read(name) for name in zin.namelist()}

    document = etree.fromstring(files["word/document.xml"])
    for ref in list(document.xpath("//w:footnoteReference", namespaces=ns)):
        run = ref.getparent()
        run.remove(ref)
        if run.tag == qn_w("r"):
            non_props = [child for child in run if child.tag != qn_w("rPr")]
            if not non_props and run.getparent() is not None:
                run.getparent().remove(run)
    files["word/document.xml"] = etree.tostring(document, xml_declaration=True, encoding="UTF-8", standalone="yes")

    footnotes = etree.Element(qn_w("footnotes"), nsmap={"w": w_ns})
    sep = etree.SubElement(footnotes, qn_w("footnote"))
    sep.set(qn_w("type"), "separator")
    sep.set(qn_w("id"), "0")
    p = etree.SubElement(sep, qn_w("p"))
    r = etree.SubElement(p, qn_w("r"))
    etree.SubElement(r, qn_w("separator"))
    cont = etree.SubElement(footnotes, qn_w("footnote"))
    cont.set(qn_w("type"), "continuationSeparator")
    cont.set(qn_w("id"), "1")
    p = etree.SubElement(cont, qn_w("p"))
    r = etree.SubElement(p, qn_w("r"))
    etree.SubElement(r, qn_w("continuationSeparator"))
    files["word/footnotes.xml"] = etree.tostring(footnotes, xml_declaration=True, encoding="UTF-8", standalone="yes")

    rels_name = "word/_rels/document.xml.rels"
    if rels_name in files:
        rels = etree.fromstring(files[rels_name])
        has_footnotes_rel = any(rel.get("Type", "").endswith("/footnotes") for rel in rels)
        if not has_footnotes_rel:
            ids = []
            for rel in rels:
                rid = rel.get("Id", "")
                if rid.startswith("rId") and rid[3:].isdigit():
                    ids.append(int(rid[3:]))
            new_rel = etree.SubElement(rels, f"{{{rel_ns}}}Relationship")
            new_rel.set("Id", f"rId{max(ids or [0]) + 1}")
            new_rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes")
            new_rel.set("Target", "footnotes.xml")
        files[rels_name] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone="yes")

    types_name = "[Content_Types].xml"
    if types_name in files:
        types = etree.fromstring(files[types_name])
        has_override = any(override.get("PartName") == "/word/footnotes.xml" for override in types)
        if not has_override:
            override = etree.SubElement(types, f"{{{ct_ns}}}Override")
            override.set("PartName", "/word/footnotes.xml")
            override.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml")
        files[types_name] = etree.tostring(types, xml_declaration=True, encoding="UTF-8", standalone="yes")

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    os.replace(tmp, path)


def validate_cover_structure(docx_path):
    w_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    ns = {"w": w_ns}
    with zipfile.ZipFile(docx_path, "r") as zf:
        document = etree.fromstring(zf.read("word/document.xml"))

    tables = document.xpath("//w:tbl", namespaces=ns)
    if len(tables) < 2:
        raise RuntimeError("封面字段必须是固定表格结构；没有检测到学院表格和下方字段表格。")

    expected = [
        (tables[0], 1, "4800", ["学 院："]),
        (tables[1], 5, "6440", ["题    目", "班    级", "姓    名", "学    号", "授课教师"]),
    ]
    for table, expected_rows, expected_width, expected_labels in expected:
        rows = table.xpath("./w:tr", namespaces=ns)
        if len(rows) != expected_rows:
            raise RuntimeError("封面字段表格行数不正确，可能被普通段落或制表位替代。")
        for row, expected_label in zip(rows, expected_labels):
            cells = row.xpath("./w:tc", namespaces=ns)
            if len(cells) != 2:
                raise RuntimeError("封面字段表格必须是两列：左侧标签，右侧固定底线。")
            label_cell, field_cell = cells
            label_text = "".join(label_cell.xpath(".//w:t/text()", namespaces=ns))
            field_text = "".join(field_cell.xpath(".//w:t/text()", namespaces=ns))
            if label_text != expected_label:
                raise RuntimeError(f"封面左侧标签必须保持模板间距：应为 {expected_label!r}，实际为 {label_text!r}。")
            if "\u3000" in label_text or "\u3000" in field_text or "□" in label_text or "□" in field_text:
                raise RuntimeError("封面字段不能使用全角空格或方框占位字符。")
            if label_cell.xpath(".//w:tab", namespaces=ns) or field_cell.xpath(".//w:tab", namespaces=ns):
                raise RuntimeError("封面字段不能使用制表位。必须使用固定表格底边框。")
            if label_cell.xpath(".//w:u", namespaces=ns) or field_cell.xpath(".//w:u", namespaces=ns):
                raise RuntimeError("封面字段不能使用文字下划线。必须使用固定表格底边框。")
            widths = field_cell.xpath("./w:tcPr/w:tcW/@w:w", namespaces=ns)
            bottom = field_cell.xpath("./w:tcPr/w:tcBorders/w:bottom/@w:val", namespaces=ns)
            nowrap = field_cell.xpath("./w:tcPr/w:noWrap", namespaces=ns)
            if widths != [expected_width] or bottom != ["single"] or not nowrap:
                raise RuntimeError("封面字段线宽、底边框或禁止换行设置不正确。")


def validate_word_layout(docx_path, author_name, title_cn):
    ps = f"""
$ErrorActionPreference='Stop'
$path = {ps_quote(str(Path(docx_path).resolve()))}
$author = {ps_quote(author_name)}
$title = {ps_quote(title_cn)}
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
  $doc = $word.Documents.Open($path, $false, $true)
  try {{
    $dateOk = $false
    $dateParaIndex = 0
    $titleOk = $false
    $oldTemplateLeak = $false
    for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {{
      $para = $doc.Paragraphs.Item($i)
      $txt = $para.Range.Text -replace "`r|`a", ''
      $compact = $txt -replace '\\s+', ''
      $page = $para.Range.Information(3)
      if (($compact -match '2026年6月') -and ($page -eq 1)) {{
        $dateOk = $true
        $dateParaIndex = $i
      }}
      if (($txt -eq $title) -and ($page -ge 2)) {{ $titleOk = $true }}
      if ($txt -match '新时代王广亚劳动教育思想') {{ $oldTemplateLeak = $true }}
    }}
    if (-not $dateOk) {{ throw 'cover date 2026 年 6 月 is not on page 1' }}
    $blankBeforeDate = 0
    for ($j = $dateParaIndex - 1; $j -ge 1; $j--) {{
      $raw = $doc.Paragraphs.Item($j).Range.Text
      if ($raw -match "`a") {{ break }}
      $clean = $raw -replace "`r|`a", ''
      if ($clean.Trim().Length -eq 0) {{
        $blankBeforeDate++
      }} else {{
        break
      }}
    }}
    if ($blankBeforeDate -ne 4) {{ throw "expected 4 blank returns before cover date, got $blankBeforeDate" }}
    if (-not $titleOk) {{ throw 'article title is not on page 2 or later' }}
    if ($oldTemplateLeak) {{ throw 'old template body text was not removed' }}
    if ($doc.Footnotes.Count -ne 1) {{ throw "expected 1 footnote, got $($doc.Footnotes.Count)" }}
    $refPage = $doc.Footnotes.Item(1).Reference.Information(3)
    if ($refPage -lt 2) {{ throw 'author footnote reference is on the cover page' }}
    Write-Output "WordLayoutOK pages=$($doc.ComputeStatistics(2)) tables=$($doc.Tables.Count) footnotes=$($doc.Footnotes.Count)"
  }} finally {{
    $doc.Close($false)
  }}
}} finally {{
  $word.Quit()
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def add_footnote_with_word(docx_path, author_name, footnote_text):
    ps = f"""
$ErrorActionPreference='Stop'
$path = {ps_quote(str(Path(docx_path).resolve()))}
$author = {ps_quote(author_name)}
$footnoteText = {ps_quote(footnote_text)}
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
  $doc = $word.Documents.Open($path, $false, $false)
  $target = $null
  for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {{
    $para = $doc.Paragraphs.Item($i)
    $txt = $para.Range.Text -replace "`r|`a", ''
    if ($txt -eq $author) {{
      if ($para.Range.Information(3) -ge 2) {{
        $target = $para.Range
        break
      }}
    }}
  }}
  if ($null -eq $target) {{ throw "article author paragraph not found on page 2 or later" }}
  $target.End = $target.End - 1
  $target.Collapse(0)
  $null = $doc.Footnotes.Add($target, '', $footnoteText)
  $doc.Save()
  $doc.Close($false)
}} finally {{
  $word.Quit()
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def generate(args):
    with open(args.content_json, "r", encoding="utf-8") as f:
        content = json.load(f)
    validate_cover_title(content["title_cn"])
    validate_content_grounding(content)

    doc = Document(str(args.template))

    college_anchor = doc.paragraphs[5]
    cover_field_table(
        doc,
        college_anchor,
        [("学 院：", args.college)],
        indent_pt=0,
        label_w_pt=105,
        field_w_pt=240,
        label_size=26,
        value_size=26,
        bold=True,
        row_height_pt=42,
        text_space_before_pt=5,
    )
    lower_paragraphs = [doc.paragraphs[i] for i in range(7, 12)]
    cover_field_table(
        doc,
        lower_paragraphs[0],
        [
            ("题    目", content["title_cn"]),
            ("班    级", args.class_name),
            ("姓    名", args.name),
            ("学    号", args.student_id),
            ("授课教师", args.teacher),
        ],
        indent_pt=0,
        label_w_pt=82,
        field_w_pt=322,
        label_size=18,
        value_size=18,
        row_height_pt=30,
        text_space_before_pt=8,
    )
    for p in lower_paragraphs[1:]:
        remove_paragraph(p)

    date_paragraph = doc.paragraphs[11]
    # The template keeps four blank returns between the teacher row and the date.
    # Preserve them exactly; do not compress this space.
    remove_blank_paragraphs_before(date_paragraph, max_remove=0)
    if len(date_paragraph.runs) >= 9:
        date_paragraph.runs[1].text = "202"
        date_paragraph.runs[2].text = "6"
        date_paragraph.runs[6].text = "6"
    date_paragraph.add_run().add_break(WD_BREAK.PAGE)
    remove_paragraphs_after(doc, date_paragraph)

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=None, first=None)
    add_run(p, content["title_cn"], "宋体", 15, None)

    if content.get("subtitle_cn"):
        p = doc.add_paragraph()
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=None, first=None)
        add_run(p, content["subtitle_cn"], "宋体", 12, None)

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, first=None)
    add_run(p, args.name, "宋体", 12, None)

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, first=None)
    add_run(p, f"（{content['unit_cn']}）", "宋体", 12, None)

    add_body_para(doc, "")
    add_labeled_para(doc, "摘要：", content["abstract_cn"])
    add_labeled_para(doc, "关键词", "：" + "；".join(content["keywords_cn"]))

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, first=None)
    add_run(p, content["title_en"], "Times New Roman", 12, None)

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, first=None)
    add_run(p, content["author_en"], "Times New Roman", 12, None)

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, first=None)
    add_run(p, content["unit_en"], "Times New Roman", 12, None)

    add_labeled_para(doc, "Abstract: ", content["abstract_en"])
    add_labeled_para(doc, "Key words: ", "; ".join(content["keywords_en"]))
    add_labeled_para(doc, "中图分类号：", content["clc"])
    add_body_para(doc, "")

    for item in content["paragraphs"]:
        add_body_para(
            doc,
            item["text"],
            first=24.1 if item.get("heading") else 24.0,
            bold=bool(item.get("heading")),
            align=WD_ALIGN_PARAGRAPH.LEFT if item.get("heading") else None,
        )

    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5, first=None)
    add_run(p, "参考文献：", "宋体", 12, True)

    for ref in content["references"]:
        p = doc.add_paragraph()
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5, first=None)
        add_run(p, ref, "宋体", 12, None)

    for section in doc.sections:
        section.top_margin = Pt(72)
        section.bottom_margin = Pt(72)
        section.left_margin = Pt(90)
        section.right_margin = Pt(90)
        section.header_distance = Pt(0)
        section.footer_distance = Pt(0)

    output = Path(args.output)
    doc.save(str(output))
    strip_existing_footnotes(output)

    footnote = (
        f"作者简历：{args.name}（{args.birth_year}－），{args.gender}，"
        f"{args.native_place}，本科在读，研究方向：计算机科学与技术；E-mail：{args.email}。"
    )
    if not args.no_word_footnote:
        add_footnote_with_word(output, args.name, footnote)
    validate_cover_structure(output)
    if not args.no_word_footnote:
        validate_word_layout(output, args.name, content["title_cn"])

    print(output.resolve())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-json", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    parser.add_argument("--name", required=True)
    parser.add_argument("--student-id", required=True)
    parser.add_argument("--class-name", required=True)
    parser.add_argument("--teacher", required=True)
    parser.add_argument("--college", default="信息工程学院")
    parser.add_argument("--birth-year", default="未提供")
    parser.add_argument("--gender", default="性别未提供")
    parser.add_argument("--native-place", default="籍贯未提供")
    parser.add_argument("--email", default="未提供")
    parser.add_argument("--no-word-footnote", action="store_true")
    args = parser.parse_args()
    generate(args)


if __name__ == "__main__":
    main()

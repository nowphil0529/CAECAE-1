# -*- coding: utf-8 -*-
"""04_리포트_초안_v1.md -> CAE_Report_NOVA4_초안_v1.docx (previous report's cover and styles).
Separate file from the Teams-edited 통합안_v1.docx; does not touch it.
    python3 build_word_draft.py [v1|v2|v3|v4|v5]   (default v5)
v3: a "(그림: `path.png`, ...)" line under <Figure ...> is inserted as the picture (paths from the repo root).
"""
import os, re
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "참고_이전보고서", "MSDE327_Report_Draft_KO_CAECAE_2026-12-04.docx")
import sys
VER = sys.argv[1] if len(sys.argv) > 1 else "v5"
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(HERE, "04_리포트_초안_%s.md" % VER)
OUT = os.path.join(HERE, "CAE_Report_NOVA4_초안_%s.docx" % VER)
RED, GREY = RGBColor(0xC0, 0, 0), RGBColor(0x80, 0x80, 0x80)

d = docx.Document(TEMPLATE)
body = d.element.body
cover_end = d.paragraphs[18]._p
after = False
for el in list(body):
    if after and el.tag != qn("w:sectPr"):
        body.remove(el)
    if el is cover_end:
        after = True

def set_text(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ""
P = d.paragraphs
set_text(P[3], "Thermal and Modal Design of the Flat Fins on a Delivery-Drone Motor Housing\n"
               "(Plettenberg NOVA 4, 25 kgf take-off weight)")
set_text(P[17], "6th December 2026")

def runs(p, text, size=None):
    """Inline: `[PENDING…]`/`[확인 필요…]` in red, other `code` = grey source note."""
    for part in re.split(r"(`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("`"):
            t = part[1:-1]
            r = p.add_run(t)
            r.font.color.rgb = RED if t.startswith("[") else GREY
            if not t.startswith("["):
                r.font.size = Pt(8)
        else:
            r = p.add_run(part.replace("**", ""))
        if size:
            r.font.size = Pt(size)

def page_break():
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

def toc():
    p = d.add_paragraph(); r = p.add_run()
    for tag, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, None), ("end", None)):
        if tag:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), tag); r._r.append(f)
        elif txt:
            t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = txt; r._r.append(t)
        else:
            t = OxmlElement("w:t"); t.text = "목차: 마우스 오른쪽 → 필드 업데이트"; r._r.append(t)

page_break()
p = d.add_paragraph()
r = p.add_run("※ AI(Claude Code) 초안 " + VER + ", 2026-12-05. 제출 전 팀이 자기 말로 고쳐 쓴다 (Copykiller GPT 검사). "
              "빨간 [PENDING] = 아직 없는 결과, 회색 작은 글씨 = 그림 출처 메모 (제출 전 삭제). 원본: report/통합안_이재필/04_리포트_초안_" + VER + ".md")
r.italic = True; r.font.size = Pt(9); r.font.color.rgb = GREY
d.add_paragraph("Contents", style="Heading 1")
toc()
page_break()

lines = open(SRC, encoding="utf-8").read().split("\n")
i, started = 0, False
while i < len(lines):
    ln = lines[i].rstrip()
    if ln.startswith("## 1. Summary"):
        started = True
    if not started or ln.strip() in ("", "---"):
        i += 1; continue
    if ln.startswith("## "):
        d.add_paragraph(ln[3:], style="Heading 1")
    elif ln.startswith("### "):
        d.add_paragraph(ln[4:], style="Heading 2")
    elif ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r"-+", c) for c in cells):
                rows.append(cells)
            i += 1
        t = d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        for ri, row in enumerate(rows):
            for ci, c in enumerate(row[:len(rows[0])]):
                cp = t.cell(ri, ci).paragraphs[0]
                runs(cp, c, size=8)
                if ri == 0:
                    for rr in cp.runs:
                        rr.bold = True
        d.add_paragraph()
        continue
    elif ln.startswith("<Figure") or ln.startswith("<Table"):
        m = re.match(r"(<[^>]*>)\s*(.*)", ln)
        cap, rest = m.group(1), m.group(2)
        if ln.startswith("<Figure"):
            ph = d.add_paragraph(); ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            pics = []
            if j < len(lines) and lines[j].startswith("(그림:"):
                note = lines[j]
                base = None
                for c in re.findall(r"`([^`]+)`", note):
                    if c.startswith("ANSYS분석결과/") or c.startswith("report/"):
                        base = os.path.dirname(c) if not c.endswith("/") else c
                    full = os.path.join(REPO, c) if "/" in c and c.split("/")[0] in ("ANSYS분석결과", "report") else None
                    if full and full.endswith(".png") and os.path.exists(full):
                        pics.append(full)
            if pics:
                w = Cm(15.0) if len(pics) == 1 else Cm(7.4)
                for f in pics:
                    ph.add_run().add_picture(f, width=w)
            else:
                rr = ph.add_run("[그림 자리]"); rr.font.color.rgb = RED; rr.font.size = Pt(9)
        c = d.add_paragraph(style="Caption"); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        runs(c, cap)
        if rest:
            n = d.add_paragraph(); n.alignment = WD_ALIGN_PARAGRAPH.CENTER
            runs(n, rest.replace("(", "").replace(")", "") if False else rest, size=8)
            for rr in n.runs:
                rr.font.color.rgb = RED if rr.text.startswith("[") else GREY
    elif re.search(r"\s{3,}\(\d+\)$", ln):
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        runs(p, re.sub(r"\s{3,}(\(\d+\))$", r"\t\t\1", ln))
    elif ln.startswith("(") and ln.endswith(")") and "=" in ln and len(ln) < 120:
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        runs(p, ln, size=8)
    elif ln.startswith("(그림:"):
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(ln.replace("`", "")); r.font.size = Pt(7); r.font.color.rgb = GREY
    elif ln.startswith("- "):
        p = d.add_paragraph(style="List Bullet"); runs(p, ln[2:])
    elif ln.startswith("["):  # reference
        p = d.add_paragraph(); runs(p, ln, size=9)
    else:
        p = d.add_paragraph(); runs(p, ln)
    i += 1

# drop unused template media
used = set(re.findall(r'r:(?:embed|id)="(rId\d+)"', d.element.xml))
for part in [d.part]:
    for rid, rel in list(part.rels.items()):
        if rid not in used and any(k in rel.reltype for k in ("image", "oleObject", "chart")):
            del part.rels[rid]
d.save(OUT)
print(OUT, os.path.getsize(OUT) // 1024, "KB")

"""
Convert ron_thesis.docx to Markdown, preserving headings, tables, lists,
and Word math equations (OMML -> LaTeX via XSLT when possible, raw XML fallback).
"""

import re
import zipfile
from pathlib import Path
from lxml import etree
import docx
from docx import Document
from docx.oxml.ns import qn

DOCX_PATH = Path(__file__).parent / "ron_thesis.docx"
OUT_PATH  = Path(__file__).parent / "ron_thesis.md"

# ── OMML → LaTeX XSLT (bundled with MathML/OOXML converters) ──────────────
# We use the MML2OMML.XSL that ships with Office – but since we can't rely on
# it being present, we'll try a lightweight hand-rolled conversion for the most
# common constructs, then fall back to a "⟨math: …⟩" fence.

NS = {
    "w":   "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m":   "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "r":   "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp":  "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

def omml_to_latex(m_elem):
    """Very best-effort OMML -> LaTeX conversion."""
    parts = []

    def walk(node):
        tag = etree.QName(node.tag).localname if node.tag and not callable(node.tag) else ""

        if tag == "r":          # math run
            t = node.find("m:t", NS)
            if t is not None and t.text:
                parts.append(t.text)
            return

        if tag == "f":          # fraction
            num = node.find("m:num", NS)
            den = node.find("m:den", NS)
            parts.append(r"\frac{")
            if num is not None:
                for c in num: walk(c)
            parts.append("}{")
            if den is not None:
                for c in den: walk(c)
            parts.append("}")
            return

        if tag == "rad":        # radical / sqrt
            deg = node.find("m:deg", NS)
            e   = node.find("m:e",   NS)
            deg_children = list(deg) if deg is not None else []
            if deg_children:
                parts.append(r"\sqrt[")
                for c in deg_children: walk(c)
                parts.append("]{")
            else:
                parts.append(r"\sqrt{")
            if e is not None:
                for c in e: walk(c)
            parts.append("}")
            return

        if tag == "sSup":       # superscript
            base = node.find("m:e",   NS)
            sup  = node.find("m:sup", NS)
            if base is not None:
                for c in base: walk(c)
            parts.append("^{")
            if sup is not None:
                for c in sup: walk(c)
            parts.append("}")
            return

        if tag == "sSub":       # subscript
            base = node.find("m:e",   NS)
            sub  = node.find("m:sub", NS)
            if base is not None:
                for c in base: walk(c)
            parts.append("_{")
            if sub is not None:
                for c in sub: walk(c)
            parts.append("}")
            return

        if tag == "sSubSup":    # sub+superscript
            base = node.find("m:e",   NS)
            sub  = node.find("m:sub", NS)
            sup  = node.find("m:sup", NS)
            if base is not None:
                for c in base: walk(c)
            parts.append("_{")
            if sub is not None:
                for c in sub: walk(c)
            parts.append("}^{")
            if sup is not None:
                for c in sup: walk(c)
            parts.append("}")
            return

        if tag == "nary":       # n-ary (sum, integral, …)
            naryPr = node.find("m:naryPr", NS)
            chr_el = naryPr.find("m:chr", NS) if naryPr is not None else None
            symbol = chr_el.get(qn("m:val"), "∑") if chr_el is not None else "∑"
            # map unicode to latex
            sym_map = {"∑": r"\sum", "∏": r"\prod", "∫": r"\int",
                       "∬": r"\iint", "∭": r"\iiint"}
            parts.append(sym_map.get(symbol, r"\sum"))
            sub = node.find("m:sub", NS)
            sup = node.find("m:sup", NS)
            e   = node.find("m:e",   NS)
            if sub is not None:
                parts.append("_{"); [walk(c) for c in sub]; parts.append("}")
            if sup is not None:
                parts.append("^{"); [walk(c) for c in sup]; parts.append("}")
            if e is not None:
                [walk(c) for c in e]
            return

        if tag == "func":       # function (e.g. lim, log)
            fname = node.find("m:fName", NS)
            e     = node.find("m:e",     NS)
            if fname is not None:
                for c in fname: walk(c)
            if e is not None:
                parts.append("(")
                for c in e: walk(c)
                parts.append(")")
            return

        if tag == "d":          # delimiter
            dPr  = node.find("m:dPr", NS)
            begC = dPr.find("m:begChr", NS) if dPr is not None else None
            endC = dPr.find("m:endChr", NS) if dPr is not None else None
            beg  = begC.get(qn("m:val"), "(") if begC is not None else "("
            end  = endC.get(qn("m:val"), ")") if endC is not None else ")"
            parts.append(r"\left" + beg)
            for c in node:
                if etree.QName(c.tag).localname != "dPr":
                    walk(c)
            parts.append(r"\right" + end)
            return

        if tag == "m":          # matrix
            parts.append(r"\begin{pmatrix}")
            for mr in node.findall("m:mr", NS):
                row_parts = []
                for me in mr.findall("m:e", NS):
                    sub_parts = []
                    for c in me:
                        sub_walk(c, sub_parts)
                    row_parts.append("".join(sub_parts))
                parts.append(" & ".join(row_parts))
                parts.append(r" \\ ")
            parts.append(r"\end{pmatrix}")
            return

        # generic: just recurse
        for child in node:
            walk(child)

    def sub_walk(node, target):
        old = parts[:]
        parts.clear()
        walk(node)
        target.extend(parts)
        parts.clear()
        parts.extend(old)

    walk(m_elem)
    return "".join(parts)


# ── Heading style → Markdown level ────────────────────────────────────────
HEADING_RE = re.compile(r"^Heading\s*(\d+)$", re.I)

def heading_level(style_name: str):
    m = HEADING_RE.match(style_name)
    return int(m.group(1)) if m else None


# ── Table → Markdown ──────────────────────────────────────────────────────
def table_to_md(table) -> str:
    rows = []
    for i, row in enumerate(table.rows):
        cells = []
        for cell in row.cells:
            # collapse cell paragraphs
            text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
            text = text.replace("|", "\\|")
            cells.append(text)
        rows.append("| " + " | ".join(cells) + " |")
        if i == 0:
            rows.append("| " + " | ".join(["---"] * len(cells)) + " |")
    return "\n".join(rows)


# ── Paragraph text with inline math ───────────────────────────────────────
def para_to_md(para) -> str:
    """Return markdown text for a paragraph, converting inline math to $…$."""
    chunks = []
    bold_open = False

    for child in para._element:
        local = etree.QName(child.tag).localname if child.tag and not callable(child.tag) else ""

        if local == "oMath":            # inline equation
            latex = omml_to_latex(child)
            chunks.append(f"${latex}$")

        elif local == "oMathPara":      # display equation
            for m_el in child.findall("m:oMath", NS):
                latex = omml_to_latex(m_el)
                chunks.append(f"\n$$\n{latex}\n$$\n")

        elif local == "r":              # text run
            rpr = child.find(qn("w:rPr"))
            is_bold   = rpr is not None and rpr.find(qn("w:b"))  is not None
            is_italic = rpr is not None and rpr.find(qn("w:i"))  is not None
            is_code   = rpr is not None and rpr.find(qn("w:rStyle")) is not None and \
                        (rpr.find(qn("w:rStyle")).get(qn("w:val"), "") in ("CodeChar",))

            t = child.find(qn("w:t"))
            text = t.text if t is not None and t.text else ""
            if not text:
                continue
            if is_bold and is_italic:
                text = f"***{text}***"
            elif is_bold:
                text = f"**{text}**"
            elif is_italic:
                text = f"*{text}*"
            elif is_code:
                text = f"`{text}`"
            chunks.append(text)

        elif local == "hyperlink":      # hyperlink – extract text
            for r in child.findall(qn("w:r")):
                t = r.find(qn("w:t"))
                if t is not None and t.text:
                    chunks.append(t.text)

    return "".join(chunks)


# ── List tracking ─────────────────────────────────────────────────────────
def list_prefix(para) -> str | None:
    """Return '- ' for bullet, '1. ' for numbered, or None."""
    ppr  = para._element.find(qn("w:pPr"))
    if ppr is None:
        return None
    numpr = ppr.find(qn("w:numPr"))
    if numpr is None:
        return None
    ilvl = numpr.find(qn("w:ilvl"))
    level = int(ilvl.get(qn("w:val"), 0)) if ilvl is not None else 0
    indent = "  " * level

    style = para.style.name.lower()
    if "bullet" in style or "list bullet" in style:
        return f"{indent}- "
    return f"{indent}1. "


# ── Main conversion ────────────────────────────────────────────────────────
def convert():
    doc = Document(DOCX_PATH)
    lines = []

    # We need to iterate over body children to catch tables interspersed with paras
    body = doc.element.body

    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    prev_was_blank = False

    for child in body:
        local = etree.QName(child.tag).localname if child.tag and not callable(child.tag) else ""

        if local == "tbl":
            tbl = Table(child, doc)
            lines.append("")
            lines.append(table_to_md(tbl))
            lines.append("")
            prev_was_blank = True
            continue

        if local != "p":
            continue

        para = Paragraph(child, doc)
        style = para.style.name

        # ── headings ──
        hlvl = heading_level(style)
        if hlvl is not None:
            text = para_to_md(para).strip()
            if text:
                lines.append("")
                lines.append("#" * hlvl + " " + text)
                lines.append("")
                prev_was_blank = True
            continue

        # ── display math block (oMathPara at para level) ──
        math_paras = child.findall(f"{{{NS['m']}}}oMathPara")
        if math_paras:
            for mp in math_paras:
                for m_el in mp.findall(f"{{{NS['m']}}}oMath"):
                    latex = omml_to_latex(m_el)
                    lines.append("")
                    lines.append(f"$$\n{latex}\n$$")
                    lines.append("")
            prev_was_blank = True
            continue

        # ── list items ──
        prefix = list_prefix(para)
        text = para_to_md(para).strip()

        if not text:
            if not prev_was_blank:
                lines.append("")
                prev_was_blank = True
            continue

        prev_was_blank = False

        if prefix:
            lines.append(prefix + text)
        else:
            lines.append(text)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Written -> {OUT_PATH}")
    print(f"Lines: {len(lines)}")


if __name__ == "__main__":
    convert()

#!/usr/bin/env python3
"""
ats.py: writes the plain version of the CV for recruitment systems (ATS) from data/cv-ats.json, as DOCX and PDF, in
Polish and English. One column, usual headings, no pictures, tables, text boxes, headers or footers, so a parser reads
the text in the order a person does. The designed CV stays the page itself (index.html).

Run: python3.12 tools/ats.py. Needs python-docx, and Chrome or Chromium for the PDF (path in the CHROME variable).
"""

import html
import json
import os
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
ACCENT = RGBColor(0x0B, 0x4C, 0x5A)
CSS = """
@page { size: A4; margin: 12mm 15mm }
body { font: 9.4pt/1.32 Arial, sans-serif; color: #000; margin: 0 }
h1 { font-size: 18pt; line-height: 1.15; margin: 0 }
.title { font-size: 12pt; margin: 2pt 0 4pt }
h2 { font-size: 12pt; color: #0b4c5a; border-bottom: .75pt solid #0b4c5a; margin: 8pt 0 4pt; padding-bottom: 2pt; break-after: avoid }
h3 { font-size: 10pt; margin: 0 }
p { margin: 0 0 1pt }
.item { margin-bottom: 5pt; break-inside: avoid }
ul { margin: 1pt 0 0; padding-left: 14pt }
a { color: inherit; text-decoration: none }
.clause { font-size: 8pt; margin-top: 10pt }
"""


def head(item):
    return ", ".join(part for part in (item["company"], item["dates"]) if part)


def write_html(cv, lang):
    e = html.escape
    h = cv["headings"]
    link = lambda url: f'<a href="{e(url)}">{e(url)}</a>'
    out = [f'<h1>{e(cv["name"])}</h1><p class="title">{e(cv["title"])}</p>']
    out.append(f'<p>{e(" | ".join(cv["contact"]))}</p><p>{" | ".join(link(url) for url in cv["links"])}</p>')
    out.append(f'<h2>{e(h["summary"])}</h2><p>{e(cv["summary"])}</p>')
    out.append(f'<h2>{e(h["skills"])}</h2>' + "".join(f"<p><b>{e(n)}:</b> {e(v)}</p>" for n, v in cv["skills"]))
    out.append(f'<h2>{e(h["experience"])}</h2>')
    for job in cv["experience"]:
        points = "".join(f"<li>{e(point)}</li>" for point in job["points"])
        out.append(f'<div class="item"><h3>{e(job["role"])}</h3><p>{e(head(job))}</p>' + (f"<ul>{points}</ul>" if points else "") + "</div>")
    out.append(f'<h2>{e(h["projects"])}</h2>')
    for project in cv["projects"]:
        out.append(
            f'<div class="item"><h3>{e(project["name"])}</h3><p>{link(project["url"])}, {e(project["dates"])}</p>'
            f'<p>{e(project["text"])}</p><p><b>{e(cv["stack"])}:</b> {e(project["stack"])}</p></div>'
        )
    out.append(f'<h2>{e(h["education"])}</h2>')
    out += [f'<div class="item"><h3>{e(name)}</h3><p>{e(school)}, {e(dates)}</p></div>' for name, school, dates in cv["education"]]
    out.append(f'<h2>{e(h["languages"])}</h2>' + "".join(f"<p>{e(line)}</p>" for line in cv["languages"]))
    out.append(f'<p class="clause">{e(cv["clause"])}</p>')
    title = f'{cv["name"]}, CV, {cv["title"]}'
    return f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{e(title)}</title><style>{CSS}</style><body>{"".join(out)}</body></html>'


def write_pdf(cv, lang):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "cv.html"
        page.write_text(write_html(cv, lang), encoding="utf-8")
        target = ROOT / f'{cv["file"]}.pdf'
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", f"--user-data-dir={folder}/profile", "--no-pdf-header-footer", f"--print-to-pdf={target}", page.as_uri()],
            check=True, capture_output=True, timeout=60,
        )


def add_link(paragraph, url):
    relation = paragraph.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), relation)
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = url
    run.append(text)
    link.append(run)
    paragraph._p.append(link)


def write_docx(cv, lang):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.bottom_margin = Mm(12)
    section.left_margin = section.right_margin = Mm(15)
    for name, size, before, after in (("Normal", 9.5, 0, 1), ("Title", 18, 0, 0), ("Heading 1", 12, 8, 3), ("Heading 2", 10, 4, 0), ("List Bullet", 9.5, 0, 0)):
        style = doc.styles[name]
        style.font.name, style.font.size = "Arial", Pt(size)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for key in list(fonts.attrib):
            if "Theme" in key:
                del fonts.attrib[key]
        for key in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(key), "Arial")
        style.font.color.rgb = ACCENT if name == "Heading 1" else RGBColor(0, 0, 0)
        style.paragraph_format.space_before, style.paragraph_format.space_after = Pt(before), Pt(after)
    language = OxmlElement("w:lang")
    language.set(qn("w:val"), "pl-PL" if lang == "pl" else "en-GB")
    doc.styles["Normal"].element.get_or_add_rPr().append(language)
    doc.core_properties.author = cv["name"]
    doc.core_properties.title = f'{cv["name"]}, CV, {cv["title"]}'
    doc.core_properties.comments = ""

    def labelled(label, value):
        paragraph = doc.add_paragraph()
        paragraph.add_run(f"{label}: ").bold = True
        paragraph.add_run(value)

    h = cv["headings"]
    doc.add_paragraph(cv["name"], style="Title")
    doc.add_paragraph(cv["title"]).runs[0].font.size = Pt(12)
    doc.add_paragraph(" | ".join(cv["contact"]))
    for url in cv["links"]:
        add_link(doc.add_paragraph(), url)
    doc.add_heading(h["summary"], 1)
    doc.add_paragraph(cv["summary"])
    doc.add_heading(h["skills"], 1)
    for name, value in cv["skills"]:
        labelled(name, value)
    doc.add_heading(h["experience"], 1)
    for job in cv["experience"]:
        doc.add_heading(job["role"], 2)
        doc.add_paragraph(head(job))
        for point in job["points"]:
            doc.add_paragraph(point, style="List Bullet")
    doc.add_heading(h["projects"], 1)
    for project in cv["projects"]:
        doc.add_heading(project["name"], 2)
        line = doc.add_paragraph()
        add_link(line, project["url"])
        line.add_run(f', {project["dates"]}')
        doc.add_paragraph(project["text"])
        labelled(cv["stack"], project["stack"])
    doc.add_heading(h["education"], 1)
    for name, school, dates in cv["education"]:
        doc.add_heading(name, 2)
        doc.add_paragraph(f"{school}, {dates}")
    doc.add_heading(h["languages"], 1)
    for line in cv["languages"]:
        doc.add_paragraph(line)
    doc.add_paragraph(cv["clause"]).runs[0].font.size = Pt(8)
    doc.save(ROOT / f'{cv["file"]}.docx')


if __name__ == "__main__":
    for code, content in json.loads((ROOT / "data/cv-ats.json").read_text(encoding="utf-8")).items():
        write_docx(content, code)
        write_pdf(content, code)
        print(f'{content["file"]}: docx and pdf written')

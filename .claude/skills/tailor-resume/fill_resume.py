#!/usr/bin/env python3
"""
fill_resume.py - Generate a tailored resume .docx from data.json

Usage:
    python fill_resume.py data.json output.docx

Requires:
    pip install docxtpl   (pulls in python-docx and lxml)
"""
import json, sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def _sanitize(text):
    """Replace forbidden characters: em-dash, en-dash -> hyphen; semicolon -> comma."""
    if not isinstance(text, str):
        return text
    return text.replace('—', ' - ').replace('–', ' - ').replace(';', ',')

# Script lives at .claude/skills/tailor-resume/fill_resume.py — 4 levels up is the project root
BASE = Path(__file__).resolve().parents[3] / "shlomi-resume.docx"
FONT = "Poppins"
HYPERLINK_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
RIGHT_TAB = 9029  # page 11909 - left 1440 - right 1440


# ── XML primitives ──────────────────────────────────────────────────────────

def _rpr(size=0, bold=False, hyperlink=False):
    """Build a w:rPr element. Order of children matters for OOXML."""
    el = OxmlElement('w:rPr')
    if hyperlink:
        rs = OxmlElement('w:rStyle')
        rs.set(qn('w:val'), 'Hyperlink')
        el.append(rs)
    fonts = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:eastAsia', 'w:hAnsi', 'w:cs'):
        fonts.set(qn(a), FONT)
    el.append(fonts)
    if bold:
        el.append(OxmlElement('w:b'))
        el.append(OxmlElement('w:bCs'))
    if size:
        for tag in ('w:sz', 'w:szCs'):
            e = OxmlElement(tag)
            e.set(qn('w:val'), str(size))
            el.append(e)
    lang = OxmlElement('w:lang')
    lang.set(qn('w:val'), 'en-US')
    el.append(lang)
    return el


def _run(text, size=20, bold=False):
    r = OxmlElement('w:r')
    r.append(_rpr(size, bold))
    t = OxmlElement('w:t')
    if text != text.strip():
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = text
    r.append(t)
    return r


def _tab_run(size=20, bold=False):
    r = OxmlElement('w:r')
    r.append(_rpr(size, bold))
    r.append(OxmlElement('w:tab'))
    return r


def _append(doc, p):
    """Insert paragraph before sectPr."""
    body = doc.element.body
    sect = body.find(qn('w:sectPr'))
    if sect is not None:
        body.insert(list(body).index(sect), p)
    else:
        body.append(p)
    return p


# ── Paragraph builders ───────────────────────────────────────────────────────

def _ppr_spacing(center=False, tabs_right=False, space_before=None):
    ppr = OxmlElement('w:pPr')
    if space_before is not None:
        sp2 = OxmlElement('w:spacing')
        sp2.set(qn('w:before'), str(space_before))
        ppr.append(sp2)
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:line'), '240')
    sp.set(qn('w:lineRule'), 'auto')
    ppr.append(sp)
    if center:
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), 'center')
        ppr.append(jc)
    if tabs_right:
        tabs = OxmlElement('w:tabs')
        tab = OxmlElement('w:tab')
        tab.set(qn('w:val'), 'right')
        tab.set(qn('w:pos'), str(RIGHT_TAB))
        tabs.append(tab)
        ppr.append(tabs)
    return ppr


def add_empty(doc):
    _append(doc, OxmlElement('w:p'))


def add_name(doc, name):
    p = OxmlElement('w:p')
    ppr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:line'), '240')
    sp.set(qn('w:lineRule'), 'auto')
    jc = OxmlElement('w:jc')
    jc.set(qn('w:val'), 'center')
    ppr.append(sp)
    ppr.append(jc)
    p.append(ppr)
    p.append(_run(name, size=54, bold=True))
    _append(doc, p)


def add_contact_line(doc, parts):
    """parts: list of (display_text, url_or_None)"""
    p = OxmlElement('w:p')
    p.append(_ppr_spacing(center=True))
    for text, url in parts:
        if url:
            r_id = doc.part.relate_to(url, HYPERLINK_REL, is_external=True)
            hl = OxmlElement('w:hyperlink')
            hl.set(qn('r:id'), r_id)
            hl.set(qn('w:history'), '1')
            r = OxmlElement('w:r')
            r.append(_rpr(size=18, hyperlink=True))
            t = OxmlElement('w:t')
            t.text = text
            r.append(t)
            hl.append(r)
            p.append(hl)
        else:
            p.append(_run(text, size=18))
    _append(doc, p)


def add_banner(doc, title, space_before=False):
    p = OxmlElement('w:p')
    ppr = OxmlElement('w:pPr')
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'pct10')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'auto')
    ppr.append(shd)
    if space_before:
        sp2 = OxmlElement('w:spacing')
        sp2.set(qn('w:before'), '200')
        ppr.append(sp2)
    p.append(ppr)
    p.append(_run(title, size=26, bold=True))
    _append(doc, p)


def add_text(doc, text, bold=False, center=False):
    p = OxmlElement('w:p')
    p.append(_ppr_spacing(center=center))
    if text:
        p.append(_run(text, bold=bold))
    _append(doc, p)


def add_header_row(doc, left_text, date_text, bold=True):
    """Left text + right-aligned date via tab stop."""
    p = OxmlElement('w:p')
    p.append(_ppr_spacing(tabs_right=True))
    p.append(_run(left_text, bold=bold))
    p.append(_tab_run(bold=bold))
    p.append(_run(date_text, bold=bold))
    _append(doc, p)


def add_bullet(doc, text, num_id='22'):
    p = OxmlElement('w:p')
    ppr = OxmlElement('w:pPr')
    ps = OxmlElement('w:pStyle')
    ps.set(qn('w:val'), 'a9')
    ppr.append(ps)
    numpr = OxmlElement('w:numPr')
    ilvl = OxmlElement('w:ilvl')
    ilvl.set(qn('w:val'), '0')
    nid = OxmlElement('w:numId')
    nid.set(qn('w:val'), num_id)
    numpr.append(ilvl)
    numpr.append(nid)
    ppr.append(numpr)
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:line'), '240')
    sp.set(qn('w:lineRule'), 'auto')
    ppr.append(sp)
    p.append(ppr)
    p.append(_run(text))
    _append(doc, p)


def add_skills_row(doc, label, items):
    p = OxmlElement('w:p')
    p.append(_ppr_spacing())
    p.append(_run(label + ': ', bold=True))
    p.append(_run(items))
    _append(doc, p)


# ── Resume builder ──────────────────────────────────────────────────────────

def build(data, output_path):
    doc = Document(str(BASE))

    # Clear all body content; sectPr (page layout) stays
    body = doc.element.body
    for child in list(body):
        if child.tag != qn('w:sectPr'):
            body.remove(child)

    c = data['contact']

    # Header
    add_name(doc, data['name'])
    add_contact_line(doc, [
        (c['location'] + '  |  ', None),
        (c['phone'] + '  |  ', None),
        (c['email'], 'mailto:' + c['email']),
    ])
    add_contact_line(doc, [
        (c['github_text'], c['github_url']),
        ('  |  ', None),
        (c['linkedin_text'], c['linkedin_url']),
    ])
    add_empty(doc)

    # Summary
    add_banner(doc, 'Summary')
    for line in data['summary']:
        add_text(doc, _sanitize(line))
    add_empty(doc)

    # Education
    add_banner(doc, 'Education')
    for edu in data['education']:
        title = _sanitize(edu['title'])
        if edu.get('show_gpa') and edu.get('gpa'):
            title += f"  -  GPA {edu['gpa']}"
        add_header_row(doc, title, edu['date'])
        for b in edu.get('bullets', []):
            add_bullet(doc, _sanitize(b))
    add_empty(doc)

    # Projects
    add_banner(doc, 'Projects')
    featured = [p for p in data['projects'] if p['treatment'].lower() == 'featured']
    brief    = [p for p in data['projects'] if p['treatment'].lower() == 'brief']

    for proj in featured + brief:
        sub = (' - ' + _sanitize(proj['subtitle'])) if proj.get('subtitle') else ''
        add_text(doc, _sanitize(proj['name']) + sub, bold=True)
        for b in proj.get('bullets', []):
            add_bullet(doc, _sanitize(b))

    add_empty(doc)

    # Experience
    add_banner(doc, 'Experience', space_before=True)
    for exp in data['experience']:
        add_header_row(doc, _sanitize(exp['title']), exp['date'])
        for b in exp['bullets']:
            add_bullet(doc, _sanitize(b))
    add_empty(doc)

    # Military
    add_banner(doc, 'Military Service', space_before=True)
    for mil in data['military']:
        header = _sanitize(mil['title'])
        if mil.get('role'):
            header += '  -  ' + _sanitize(mil['role'])
        add_header_row(doc, header, mil['date'])
        for b in mil['bullets']:
            add_bullet(doc, _sanitize(b), num_id='26')
    add_empty(doc)

    # Skills
    add_banner(doc, 'Skills', space_before=True)
    for row in data['skills']:
        add_skills_row(doc, _sanitize(row['label']), _sanitize(row['items']))

    doc.save(str(output_path))
    print(f"Saved: {output_path}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python fill_resume.py data.json output.docx")
        sys.exit(1)
    with open(sys.argv[1], encoding='utf-8') as f:
        data = json.load(f)
    build(data, Path(sys.argv[2]))

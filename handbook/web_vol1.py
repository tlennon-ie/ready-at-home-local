"""Turn Volume 1's ReportLab story (it is laid out for print, not a content list) into web HTML."""
import re
from reportlab.platypus import Paragraph, Table, KeepTogether, Spacer, PageBreak, CondPageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing

def _txt(p):
    t = p.text if hasattr(p, "text") else str(p)
    t = re.sub(r"</?font[^>]*>", "", t)
    t = re.sub(r"<super>(.*?)</super>", r"<sup>\1</sup>", t)
    return t.strip()

def _slug(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")

def _cell(c, svg):
    if isinstance(c, str):
        return c
    if isinstance(c, Paragraph):
        return _txt(c)
    if isinstance(c, Drawing):
        return svg(c)
    if isinstance(c, Table):
        return _table(c, svg)
    if isinstance(c, (list, tuple)):
        return "".join(_cell(x, svg) if not isinstance(x, Paragraph) else f"<p>{_txt(x)}</p>" for x in c)
    return ""

def _table(t, svg):
    rows = t._cellvalues
    if len(rows) == 1 and len(rows[0]) == 1:
        inner = rows[0][0]
        title = ""
        if isinstance(inner, list) and inner and isinstance(inner[0], Paragraph) and inner[0].style.name == "ct":
            title = f"<strong>{_txt(inner[0])}</strong>"; inner = inner[1:]
        return f'<aside class="callout">{title}{_cell(inner, svg)}</aside>'
    if len(rows) == 1 and any(isinstance(c, Table) for c in rows[0]):
        # label + coloured badge row
        return '<p class="meta">' + " ".join(re.sub(r"<[^>]+>", lambda m: m.group(0) if m.group(0) in ("<b>", "</b>") else "", _cell(c, svg)) if not isinstance(c, Table) else "" for c in rows[0]).strip() + " " + " ".join(re.sub(r"<[^>]+>", "", _cell(c, svg)) for c in rows[0] if isinstance(c, Table)) + "</p>"
    head = rows and all(isinstance(c, Paragraph) and c.style.name == "cellw" for c in rows[0])
    o = ['<div class="tbl"><table>']
    for i, r in enumerate(rows):
        tag = "th" if head and i == 0 else "td"
        o.append("<tr>" + "".join(f"<{tag}>{_cell(c, svg)}</{tag}>" for c in r) + "</tr>")
    o.append("</table></div>")
    return "".join(o)

def convert(story, svg):
    secs, out, items = [], [], []
    def flush():
        if not items: return
        kind = "ol" if re.match(r"\d", items[0][0]) else "ul"
        out.append(f"<{kind}>" + "".join(f"<li>{x}</li>" for _, x in items) + f"</{kind}>")
        items.clear()
    def walk(fl):
        for f in fl:
            if isinstance(f, (Spacer, PageBreak, CondPageBreak, TableOfContents)) or f.__class__.__name__ == "NextPageTemplate":
                continue
            if isinstance(f, KeepTogether):
                walk(f._content); continue
            if isinstance(f, Paragraph):
                bt = getattr(f, "bulletText", None)
                if bt:
                    items.append((bt, _txt(f))); continue
                flush()
                n = f.style.name; t = _txt(f)
                if n == "h1":
                    if t == "Contents": continue
                    i = _slug(t); secs.append({"id": i, "title": re.sub(r"<[^>]+>", "", t)}); out.append(f'<h2 id="{i}">{t}</h2>')
                elif n == "h2": out.append(f"<h3>{t}</h3>")
                elif n == "h3": out.append(f"<h4>{t}</h4>")
                elif n == "small": out.append(f'<p class="small">{t}</p>')
                elif n == "caption": out.append(f'<p class="small">{t}</p>')
                else: out.append(f"<p>{t}</p>")
                continue
            flush()
            if isinstance(f, Drawing): out.append(f'<figure class="vec">{svg(f)}</figure>')
            elif isinstance(f, Table): out.append(_table(f, svg))
        flush()
    walk(story)
    return "".join(out), secs

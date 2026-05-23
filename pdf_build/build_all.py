import html
import json
import sys
from pathlib import Path

def build_pdf(name, style_config):
    work = Path("/workspace/product_001_investment_property_analyzer/pdf_build")
    payload = json.loads((work / f"{name}_content.json").read_text(encoding="utf-8"))

    def esc(x):
        return html.escape(str(x), quote=True)

    def render_table(table):
        head = "".join(f"<th>{esc(c)}</th>" for c in table["columns"])
        rows = []
        for row in table["rows"]:
            rows.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
        source = f"<div class='source'>{esc(table.get('source',''))}</div>" if table.get("source") else ""
        return f"<figure class='table-card'><figcaption>{esc(table['caption'])}</figcaption><table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>{source}</figure>"

    def render_checklist_section(sec):
        items_html = ""
        for item in sec.get("checklist", []):
            items_html += f"""<div class="checklist-item">
                <div class="check-box"></div>
                <div class="check-content">
                    <div class="check-title">{esc(item['item'])}</div>
                    <div class="check-details">{esc(item.get('details', ''))}</div>
                </div>
            </div>"""
        return f"""<section class="page" id="{esc(sec['id'])}">
            <span class="section-num">{esc(sec['title'].split(':')[0])}</span>
            <h2>{esc(sec['title'])}</h2>
            <p class="lead">{esc(sec.get('lead', ''))}</p>
            <div class="checklist">{items_html}</div>
        </section>"""

    def render_glossary_section(sec):
        terms_html = ""
        for term in sec.get("terms", []):
            terms_html += f"""<div class="term-item">
                <div class="term-name">{esc(term['term'])}</div>
                <div class="term-def">{esc(term['definition'])}</div>
            </div>"""
        return f"""<section class="page" id="{esc(sec['id'])}">
            <span class="section-num">Section {esc(sec['title'])}</span>
            <h2>{esc(sec['title'])}</h2>
            <p class="lead">{esc(sec.get('lead', ''))}</p>
            <div class="terms">{terms_html}</div>
        </section>"""

    sections = []
    for sec in payload["sections"]:
        if sec.get("checklist"):
            sections.append(render_checklist_section(sec))
        elif sec.get("terms"):
            sections.append(render_glossary_section(sec))
        else:
            body = [f"<section class='page' id='{esc(sec['id'])}'>", f"<span class='section-num'>{esc(sec['title'].split(':')[0])}</span>", f"<h2>{esc(sec['title'])}</h2>"]
            if sec.get("lead"):
                body.append(f"<p class='lead'>{esc(sec['lead'])}</p>")
            for table in sec.get("tables", []):
                body.append(render_table(table))
            body.append("</section>")
            sections.append("\n".join(body))

    theme = payload.get('theme', {})
    accent = theme.get('accent', style_config.get('accent', '#0c8a5d'))
    ink = theme.get('ink', style_config.get('ink', '#1a1a2e'))

    footnotes_html = ""
    if payload.get('footnotes'):
        footnotes_html = f"""<div class="footnotes">
            <h3>Notes & Recommendations</h3>
            <ul>
                {"".join(f"<li>{esc(f)}</li>" for f in payload['footnotes'])}
            </ul>
        </div>"""

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(payload['meta']['title'])}</title>
<style>
:root {{
    --accent: {accent};
    --ink: {ink};
    --muted: {theme.get('muted', '#6b7280')};
    --paper: {theme.get('paper', '#ffffff')};
    --success: {theme.get('score_good', theme.get('complete', '#10b981'))};
    --warning: {theme.get('score_warn', '#f59e0b')};
    --expense: {theme.get('expense', '#ef4444')};
}}
@page {{ size: Letter portrait; margin: 12mm 10mm; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: var(--ink); margin: 0; padding: 0; font-size: 10pt; line-height: 1.5; }}
.cover {{ page-break-after: always; min-height: 250mm; padding: 20mm 15mm; background: linear-gradient(135deg, {accent} 0%, {ink} 100%); color: white; display: flex; flex-direction: column; justify-content: center; }}
.cover .tag {{ font-size: 9pt; letter-spacing: 2px; text-transform: uppercase; opacity: 0.8; margin-bottom: 15mm; }}
.cover h1 {{ font-size: 26pt; font-weight: 700; margin: 0 0 8mm 0; line-height: 1.2; }}
.cover .subtitle {{ font-size: 13pt; opacity: 0.9; margin: 0 0 30mm 0; }}
.cover-meta {{ display: flex; justify-content: space-between; align-items: flex-end; }}
.cover-info {{ text-align: right; font-size: 9pt; opacity: 0.8; line-height: 1.6; }}
.page {{ page-break-after: always; padding: 10mm 0; }}
.page:last-child {{ page-break-after: auto; }}
.section-num {{ display: block; font-size: 8pt; font-weight: 600; color: var(--accent); letter-spacing: 1px; margin-bottom: 3mm; text-transform: uppercase; }}
h2 {{ font-size: 15pt; font-weight: 700; color: var(--ink); margin: 0 0 6mm 0; border-bottom: 2px solid var(--accent); padding-bottom: 3mm; }}
.lead {{ font-size: 10pt; color: var(--muted); margin: 0 0 8mm 0; font-style: italic; }}
.table-card {{ margin: 0 0 8mm 0; }}
.table-card figcaption {{ font-size: 10pt; font-weight: 600; color: var(--ink); margin-bottom: 3mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 9pt; }}
th {{ background: var(--accent); color: white; font-weight: 600; text-align: left; padding: 4mm 3mm; border: 1px solid var(--accent); }}
td {{ border: 1px solid #ddd; padding: 3mm; vertical-align: top; }}
tr:nth-child(even) td {{ background: #f9f9f9; }}
.source {{ font-size: 8pt; color: var(--muted); margin-top: 2mm; font-style: italic; }}
.checklist-item {{ display: flex; margin-bottom: 4mm; border-bottom: 1px solid #eee; padding-bottom: 3mm; }}
.check-box {{ width: 6mm; height: 6mm; border: 2px solid var(--accent); margin-right: 4mm; flex-shrink: 0; }}
.check-content {{ flex: 1; }}
.check-title {{ font-weight: 600; color: var(--ink); margin-bottom: 1mm; }}
.check-details {{ font-size: 9pt; color: var(--muted); }}
.term-item {{ margin-bottom: 6mm; padding-bottom: 4mm; border-bottom: 1px solid #eee; }}
.term-name {{ font-weight: 700; color: var(--accent); font-size: 11pt; margin-bottom: 2mm; }}
.term-def {{ color: var(--ink); line-height: 1.6; }}
.footnotes {{ page-break-before: always; margin-top: 10mm; padding: 8mm; background: #f5f5f5; border-radius: 4px; }}
.footnotes h3 {{ font-size: 11pt; margin: 0 0 4mm 0; }}
.footnotes ul {{ margin: 0; padding-left: 8mm; }}
.footnotes li {{ font-size: 9pt; color: var(--muted); margin-bottom: 2mm; }}
</style>
</head>
<body>
<section class="cover">
  <div class="tag">Investment Property Analyzer</div>
  <h1>{esc(payload['meta']['title'])}</h1>
  <p class="subtitle">{esc(payload['meta']['subtitle'])}</p>
  <div class="cover-meta">
    <div class="cover-info">{style_config.get('type_tag', 'DOCUMENT')}<br/>Version 1.0 | May 2026</div>
  </div>
</section>
{''.join(sections)}
{footnotes_html}
</body>
</html>"""

    (work / f"{name}.html").write_text(html_doc, encoding="utf-8")
    print(f"{name} HTML created")

# Build all PDFs
configs = {
    "worksheet": {"accent": "#3b82f6", "ink": "#1e3a5f", "type_tag": "EVALUATION WORKSHEET"},
    "checklist": {"accent": "#8b5cf6", "ink": "#1f2937", "type_tag": "DUE DILIGENCE"},
    "glossary": {"accent": "#dc2626", "ink": "#1c1917", "type_tag": "REFERENCE GLOSSARY"},
    "comparison": {"accent": "#0891b2", "ink": "#0f172a", "type_tag": "COMPARISON MATRIX"},
    "income": {"accent": "#059669", "ink": "#1f2937", "type_tag": "PROJECTION SHEET"}
}

for name in configs:
    build_pdf(name, configs[name])

print("All HTML files built successfully")
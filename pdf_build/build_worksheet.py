import html
import json
from pathlib import Path

work = Path("/workspace/product_001_investment_property_analyzer/pdf_build")
payload = json.loads((work / "worksheet_content.json").read_text(encoding="utf-8"))

def esc(x):
    return html.escape(str(x), quote=True)

def render_table(table):
    head = "".join(f"<th>{esc(c)}</th>" for c in table["columns"])
    rows = []
    for row in table["rows"]:
        rows.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
    source = f"<div class='source'>{esc(table.get('source',''))}</div>" if table.get("source") else ""
    return f"<figure class='table-card'><figcaption>{esc(table['caption'])}</figcaption><table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>{source}</figure>"

sections = []
for sec in payload["sections"]:
    body = [f"<section class='page' id='{esc(sec['id'])}'>", f"<span class='section-num'>{esc(sec['title'].split(':')[0])}</span>", f"<h2>{esc(sec['title'])}</h2>"]
    if sec.get("lead"):
        body.append(f"<p class='lead'>{esc(sec['lead'])}</p>")
    for table in sec.get("tables", []):
        body.append(render_table(table))
    for item in sec.get("takeaways", []):
        body.append(f"<p class='takeaway'>{esc(item)}</p>")
    body.append("</section>")
    sections.append("\n".join(body))

theme = payload.get('theme', {})
accent = theme.get('accent', '#3b82f6')
ink = theme.get('ink', '#1e3a5f')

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
    --muted: {theme.get('muted', '#64748b')};
    --paper: {theme.get('paper', '#ffffff')};
    --score-good: {theme.get('score_good', '#22c55e')};
    --score-warn: {theme.get('score_warn', '#f59e0b')};
    --score-bad: {theme.get('score_bad', '#ef4444')};
}}
@page {{ size: Letter portrait; margin: 12mm 10mm; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: var(--ink); margin: 0; padding: 0; font-size: 10pt; line-height: 1.5; }}
.cover {{ page-break-after: always; min-height: 250mm; padding: 20mm 15mm; background: linear-gradient(135deg, #3b82f6 0%, #1e3a5f 100%); color: white; display: flex; flex-direction: column; justify-content: center; }}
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
.checklist {{ list-style: none; padding: 0; margin: 0 0 8mm 0; }}
.checklist li {{ padding: 3mm 0; border-bottom: 1px solid #eee; display: flex; align-items: flex-start; }}
.checkbox {{ width: 12mm; height: 12mm; border: 2px solid var(--accent); margin-right: 4mm; flex-shrink: 0; }}
.score-box {{ background: #f0f9ff; padding: 4mm; border-radius: 4px; margin: 4mm 0; }}
.score-row {{ display: flex; justify-content: space-between; align-items: center; padding: 2mm 0; border-bottom: 1px solid #ddd; }}
.score-label {{ font-weight: 600; }}
.score-value {{ font-weight: 700; color: var(--accent); }}
.footnotes {{ page-break-before: always; margin-top: 10mm; padding: 8mm; background: #f5f5f5; border-radius: 4px; }}
.footnotes h3 {{ font-size: 11pt; margin: 0 0 4mm 0; }}
.footnotes ul {{ margin: 0; padding-left: 8mm; }}
.footnotes li {{ font-size: 9pt; color: var(--muted); margin-bottom: 2mm; }}
</style>
</head>
<body>
<section class="cover">
  <div class="tag">Investment Property Analyzer</div>
  <h1>Rental Property Evaluation Worksheet</h1>
  <p class="subtitle">Step-by-step residential property analysis with scoring system</p>
  <div class="cover-meta">
    <div class="cover-info">EVALUATION WORKSHEET<br/>Version 1.0 | May 2026</div>
  </div>
</section>
{''.join(sections)}
</body>
</html>"""

(work / "worksheet.html").write_text(html_doc, encoding="utf-8")
print("Worksheet HTML created successfully")
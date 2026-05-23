import html
import json
from pathlib import Path

work = Path("/workspace/product_001_investment_property_analyzer/pdf_build")
payload = json.loads((work / "calculator_content.json").read_text(encoding="utf-8"))

def esc(x):
    return html.escape(str(x), quote=True)

def render_table(table):
    head = "".join(f"<th>{esc(c)}</th>" for c in table["columns"])
    rows = []
    for row in table["rows"]:
        rows.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
    source = f"<div class='source'>{esc(table.get('source',''))}</div>" if table.get("source") else ""
    return f"<figure class='table-card'><figcaption>{esc(table['caption'])}</figcaption><table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>{source}</figure>"

def render_tips(tips):
    if not tips:
        return ""
    items = "".join(f"<li>{esc(t)}</li>" for t in tips)
    return f"<div class='tips-box'><strong>Tips:</strong><ul>{items}</ul></div>"

def render_transformation_steps(steps):
    if not steps:
        return ""
    items = "".join(f"<li>{esc(s)}</li>" for s in steps)
    return f"<div class='transformation-box'><strong>Key Rules:</strong><ul>{items}</ul></div>"

def render_case_study(cs):
    if not cs:
        return ""
    return f"""<div class='case-study'>
        <div class='case-title'>{esc(cs.get('title', 'Case Study'))}</div>
        <div class='case-content'>
            {''.join(f'<p>{esc(p)}</p>' for p in cs.get('content', '').split('\n') if p.strip())}
        </div>
    </div>"""

def render_content_block(content):
    if not content:
        return ""
    return "<div class='content-block'>" + "".join(f"<p>{esc(p)}</p>" for p in content) + "</div>"

def render_scoring_guide(guide):
    if not guide:
        return ""
    items = "".join(f"<li>{esc(item)}</li>" for item in guide.get('items', []))
    return f"""<div class='scoring-guide'>
        <strong>{esc(guide.get('title', 'Scoring Guide'))}</strong>
        <ul>{items}</ul>
    </div>"""

sections = []
for sec in payload["sections"]:
    body = [f"<section class='page' id='{esc(sec['id'])}'>", f"<span class='section-num'>{esc(sec['title'].split(':')[0])}</span>", f"<h2>{esc(sec['title'])}</h2>"]
    if sec.get("lead"):
        body.append(f"<p class='lead'>{esc(sec['lead'])}</p>")
    if sec.get("content"):
        body.append(render_content_block(sec["content"]))
    for table in sec.get("tables", []):
        body.append(render_table(table))
    if sec.get("tips"):
        body.append(render_tips(sec["tips"]))
    if sec.get("transformation_steps"):
        body.append(render_transformation_steps(sec["transformation_steps"]))
    if sec.get("case_study"):
        body.append(render_case_study(sec["case_study"]))
    if sec.get("scoring_guide"):
        body.append(render_scoring_guide(sec["scoring_guide"]))
    body.append("</section>")
    sections.append("\n".join(body))

theme = payload.get('theme', {})
accent = theme.get('accent', '#0c8a5d')
ink = theme.get('ink', '#1a1a2e')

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
    --success: {theme.get('success', '#10b981')};
    --warning: {theme.get('warning', '#f59e0b')};
}}
@page {{ size: Letter portrait; margin: 12mm 10mm; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: var(--ink); margin: 0; padding: 0; font-size: 10pt; line-height: 1.5; }}
.cover {{ page-break-after: always; min-height: 250mm; padding: 20mm 15mm; background: linear-gradient(135deg, #0c8a5d 0%, #1a1a2e 100%); color: white; display: flex; flex-direction: column; justify-content: center; }}
.cover .tag {{ font-size: 9pt; letter-spacing: 2px; text-transform: uppercase; opacity: 0.8; margin-bottom: 15mm; }}
.cover h1 {{ font-size: 28pt; font-weight: 700; margin: 0 0 8mm 0; line-height: 1.2; }}
.cover .subtitle {{ font-size: 14pt; opacity: 0.9; margin: 0 0 30mm 0; }}
.cover-meta {{ display: flex; justify-content: space-between; align-items: flex-end; }}
.cover-info {{ text-align: right; font-size: 9pt; opacity: 0.8; line-height: 1.6; }}
.page {{ page-break-after: always; padding: 10mm 0; }}
.page:last-child {{ page-break-after: auto; }}
.section-num {{ display: block; font-size: 8pt; font-weight: 600; color: var(--accent); letter-spacing: 1px; margin-bottom: 3mm; text-transform: uppercase; }}
h2 {{ font-size: 15pt; font-weight: 700; color: var(--ink); margin: 0 0 6mm 0; border-bottom: 2px solid var(--accent); padding-bottom: 3mm; }}
.lead {{ font-size: 10pt; color: var(--muted); margin: 0 0 6mm 0; font-style: italic; }}
.content-block p {{ margin: 0 0 4mm 0; font-size: 10pt; }}
.table-card {{ margin: 0 0 6mm 0; page-break-inside: avoid; }}
.table-card figcaption {{ font-size: 10pt; font-weight: 600; color: var(--ink); margin-bottom: 3mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.5pt; }}
th {{ background: var(--accent); color: white; font-weight: 600; text-align: left; padding: 3mm 2mm; border: 1px solid var(--accent); }}
td {{ border: 1px solid #ddd; padding: 2.5mm; vertical-align: top; }}
tr:nth-child(even) td {{ background: #f9f9f9; }}
.source {{ font-size: 8pt; color: var(--muted); margin-top: 2mm; font-style: italic; }}
.tips-box {{ background: #fffbeb; border-left: 4px solid var(--warning); padding: 4mm; margin: 4mm 0; font-size: 9pt; }}
.tips-box ul {{ margin: 2mm 0 0 6mm; }}
.tips-box li {{ margin-bottom: 1.5mm; }}
.transformation-box {{ background: #f0fdf4; border-left: 4px solid var(--success); padding: 4mm; margin: 4mm 0; font-size: 9pt; }}
.transformation-box strong {{ color: var(--accent); }}
.transformation-box ul {{ margin: 2mm 0 0 6mm; }}
.transformation-box li {{ margin-bottom: 1.5mm; font-weight: 500; }}
.case-study {{ background: #fef3c7; border: 1px solid #f59e0b; border-radius: 6px; padding: 5mm; margin: 6mm 0; page-break-inside: avoid; }}
.case-title {{ font-size: 11pt; font-weight: 700; color: #92400e; margin-bottom: 3mm; }}
.case-content {{ font-size: 9pt; line-height: 1.6; }}
.case-content p {{ margin: 0 0 2mm 0; }}
.scoring-guide {{ background: #e0f2fe; border-left: 4px solid #0284c7; padding: 4mm; margin: 4mm 0; font-size: 9pt; }}
.scoring-guide ul {{ margin: 2mm 0 0 6mm; }}
.scoring-guide li {{ margin-bottom: 1.5mm; }}
.footnotes {{ page-break-before: always; margin-top: 10mm; padding: 8mm; background: #f5f5f5; border-radius: 4px; }}
.footnotes h3 {{ font-size: 11pt; margin: 0 0 4mm 0; }}
.footnotes ul {{ margin: 0; padding-left: 8mm; }}
.footnotes li {{ font-size: 9pt; color: var(--muted); margin-bottom: 2mm; }}
</style>
</head>
<body>
<section class="cover">
  <div class="tag">Investment Property Analyzer</div>
  <h1>Property Analysis Calculator</h1>
  <p class="subtitle">Complete financial analysis toolkit with real frameworks, case studies, and transformation steps</p>
  <div class="cover-meta">
    <div class="cover-info">FINANCIAL TOOLKIT<br/>Version 1.0 | May 2026</div>
  </div>
</section>
{''.join(sections)}
<div class="footnotes">
  <h3>Key Principles & Next Steps</h3>
  <ul>
    <li><strong>These calculations are only as good as your assumptions.</strong> Garbage in, garbage out.</li>
    <li><strong>Always verify income and expense figures independently.</strong> Never rely on seller-provided numbers.</li>
    <li><strong>The goal is POSITIVE CASH FLOW from day one.</strong> If the math doesn't work, walk away.</li>
    <li><strong>Recommended Thresholds:</strong> Cap Rate > 6%, Cash-on-Cash > 8%, DCR > 1.2, Break-even < 80%</li>
    <li><strong>Use this calculator on every property.</strong> Build the habit of systematic analysis before making offers.</li>
  </ul>
</div>
</body>
</html>"""

(work / "calculator.html").write_text(html_doc, encoding="utf-8")
print("Calculator HTML rebuilt with comprehensive content")
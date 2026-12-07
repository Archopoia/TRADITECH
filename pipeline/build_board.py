#!/usr/bin/env python3
"""Build public/index.html from pipeline/leads.json (self-contained board)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEADS_PATH = ROOT / "pipeline" / "leads.json"
OUT_PATH = ROOT / "public" / "index.html"

STATUSES = [
    ("new", "New"),
    ("qualified", "Qualified"),
    ("contacted", "Contacted"),
    ("meeting", "Meeting"),
    ("proposal", "Proposal"),
    ("won", "Won"),
    ("lost", "Lost"),
    ("nurture", "Nurture"),
    ("obsolete", "Obsolete"),
]


def load_leads() -> dict:
    with LEADS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def esc(s: object) -> str:
    if s is None:
        return ""
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_html(data: dict) -> str:
    meta = data.get("meta", {})
    leads = data.get("leads", [])
    generated = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    columns = []
    for key, label in STATUSES:
        bucket = [l for l in leads if l.get("status") == key]
        cards = []
        for lead in sorted(bucket, key=lambda x: (-(x.get("fit_score") or 0), x.get("company") or "")):
            tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in (lead.get("tags") or [])[:4])
            email = lead.get("email") or "—"
            contact = lead.get("contact_name") or "—"
            title = lead.get("title") or ""
            score = lead.get("fit_score") if lead.get("fit_score") is not None else "—"
            urgency = lead.get("urgency") or "low"
            signal = lead.get("project_signal") or ""
            obsolete_reason = lead.get("obsolete_reason") or ""
            verified = lead.get("last_verified_at") or ""
            source = lead.get("source") or ""
            source_url = lead.get("source_url")
            source_html = (
                f'<a href="{esc(source_url)}" target="_blank" rel="noopener">{esc(source)}</a>'
                if source_url
                else esc(source)
            )
            draft = lead.get("outreach_draft_fr") or ""
            website = lead.get("website")
            web_html = (
                f'<a href="{esc(website)}" target="_blank" rel="noopener">site</a>'
                if website
                else ""
            )
            obsolete_html = (
                f'<p class="obsolete-reason"><strong>Obsolete:</strong> {esc(obsolete_reason)}</p>'
                if obsolete_reason
                else ""
            )
            verified_html = (
                f'<span class="muted">verified {esc(verified)}</span>' if verified else ""
            )
            cards.append(
                f"""
<article class="card" data-id="{esc(lead.get('id'))}" data-score="{esc(score)}" data-urgency="{esc(urgency)}" data-type="{esc(lead.get('company_type'))}" data-q="{(esc(lead.get('company')) + ' ' + esc(contact) + ' ' + esc(signal) + ' ' + esc(obsolete_reason)).lower()}">
  <header class="card-head">
    <div>
      <h3>{esc(lead.get('company'))}</h3>
      <p class="meta-line">{esc(lead.get('company_type') or '—')} · {esc(lead.get('location') or '—')} {web_html}</p>
    </div>
    <div class="score" title="Fit score">{esc(score)}</div>
  </header>
  <p class="contact"><strong>{esc(contact)}</strong>{(' — ' + esc(title)) if title else ''}</p>
  <p class="signal">{esc(signal)}</p>
  {obsolete_html}
  <div class="row">
    <span class="pill urg-{esc(urgency)}">{esc(urgency)}</span>
    <span class="muted">{esc(email)}</span>
  </div>
  <div class="tags">{tags}</div>
  <details>
    <summary>Outreach draft</summary>
    <pre class="draft">{esc(draft)}</pre>
  </details>
  <footer class="card-foot">
    <span>src: {source_html}</span>
    {verified_html}
    <span class="id">{esc(lead.get('id'))}</span>
  </footer>
</article>
"""
            )
        columns.append(
            f"""
<section class="col" data-status="{key}">
  <header class="col-head">
    <h2>{label}</h2>
    <span class="count">{len(bucket)}</span>
  </header>
  <div class="col-body">{''.join(cards) if cards else '<p class="empty">Empty</p>'}</div>
</section>
"""
        )

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(meta.get('firm', 'TRADITECH'))} — Pipeline contrats</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
:root {{
  --ink: #1a1814;
  --muted: #6b645a;
  --paper: #f3efe6;
  --panel: #ebe4d6;
  --line: #d4cbb8;
  --accent: #2f5d50;
  --accent-2: #b85c38;
  --won: #2f5d50;
  --lost: #8a4b3a;
  --card: #faf7f0;
  --shadow: 0 1px 0 rgba(26,24,20,.06), 0 12px 28px rgba(26,24,20,.06);
}}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background:
  radial-gradient(1200px 600px at 10% -10%, #e7dfcf 0%, transparent 55%),
  radial-gradient(900px 500px at 100% 0%, #dfe8e2 0%, transparent 50%),
  var(--paper);
  color: var(--ink);
  font-family: Manrope, system-ui, sans-serif;
  min-height: 100%;
}}
a {{ color: var(--accent); }}
.wrap {{ max-width: 1600px; margin: 0 auto; padding: 28px 20px 60px; }}
.hero {{
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 24px;
  align-items: end;
  margin-bottom: 28px;
  border-bottom: 1px solid var(--line);
  padding-bottom: 22px;
}}
.brand {{
  font-family: "Instrument Serif", Georgia, serif;
  font-size: clamp(2.4rem, 5vw, 3.6rem);
  line-height: .95;
  letter-spacing: -.02em;
  margin: 0 0 8px;
}}
.brand span {{ font-style: italic; color: var(--accent); }}
.sub {{ color: var(--muted); max-width: 42ch; margin: 0; font-size: .98rem; }}
.stats {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}}
.stat {{
  background: var(--panel);
  border: 1px solid var(--line);
  padding: 14px 14px 12px;
}}
.stat b {{ display: block; font-size: 1.6rem; font-family: "Instrument Serif", serif; }}
.stat span {{ color: var(--muted); font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; }}
.toolbar {{
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 18px;
  align-items: center;
}}
.toolbar input, .toolbar select {{
  background: var(--card);
  border: 1px solid var(--line);
  color: var(--ink);
  padding: 10px 12px;
  font: inherit;
  min-width: 160px;
}}
.toolbar input {{ flex: 1; min-width: 220px; }}
.hint {{ color: var(--muted); font-size: .85rem; margin-left: auto; }}
.board {{
  display: grid;
  grid-template-columns: repeat(8, minmax(220px, 1fr));
  gap: 12px;
  overflow-x: auto;
  padding-bottom: 8px;
}}
.col {{
  background: color-mix(in srgb, var(--panel) 70%, transparent);
  border: 1px solid var(--line);
  min-height: 420px;
  display: flex;
  flex-direction: column;
}}
.col-head {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 12px 12px 8px;
  border-bottom: 1px solid var(--line);
  position: sticky;
  top: 0;
  background: var(--panel);
}}
.col-head h2 {{
  margin: 0;
  font-size: .78rem;
  text-transform: uppercase;
  letter-spacing: .08em;
  font-weight: 700;
}}
.count {{
  font-family: "Instrument Serif", serif;
  font-size: 1.1rem;
}}
.col-body {{ padding: 10px; display: flex; flex-direction: column; gap: 10px; flex: 1; }}
.card {{
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow: var(--shadow);
  padding: 12px;
  animation: rise .45s ease both;
}}
@keyframes rise {{
  from {{ opacity: 0; transform: translateY(8px); }}
  to {{ opacity: 1; transform: none; }}
}}
.card.hidden {{ display: none; }}
.card-head {{ display: flex; justify-content: space-between; gap: 8px; }}
.card h3 {{ margin: 0; font-size: 1rem; line-height: 1.25; }}
.meta-line {{ margin: 4px 0 0; color: var(--muted); font-size: .78rem; }}
.score {{
  width: 36px; height: 36px; border-radius: 50%;
  display: grid; place-items: center;
  background: var(--ink); color: var(--paper);
  font-weight: 700; font-size: .85rem; flex-shrink: 0;
}}
.contact {{ margin: 10px 0 6px; font-size: .9rem; }}
.signal {{ margin: 0 0 10px; font-size: .86rem; color: #3d3830; }}
.obsolete-reason {{ margin: 0 0 10px; font-size: .82rem; color: var(--lost); }}
.col[data-status="obsolete"] .card {{ opacity: .72; }}
.row {{ display: flex; justify-content: space-between; gap: 8px; align-items: center; margin-bottom: 8px; }}
.pill {{
  font-size: .7rem; text-transform: uppercase; letter-spacing: .06em;
  padding: 3px 8px; border: 1px solid var(--line); background: #fff;
}}
.urg-high {{ border-color: var(--accent-2); color: var(--accent-2); }}
.urg-medium {{ border-color: #8a7340; color: #8a7340; }}
.urg-low {{ color: var(--muted); }}
.tags {{ display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; }}
.tag {{ font-size: .68rem; background: var(--panel); border: 1px solid var(--line); padding: 2px 6px; }}
details summary {{ cursor: pointer; color: var(--accent); font-size: .82rem; font-weight: 600; }}
.draft {{
  white-space: pre-wrap; font-family: Manrope, sans-serif; font-size: .8rem;
  background: #fff; border: 1px solid var(--line); padding: 8px; margin: 8px 0 0;
}}
.card-foot {{
  display: flex; justify-content: space-between; gap: 8px;
  margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--line);
  color: var(--muted); font-size: .72rem;
}}
.id {{ opacity: .7; }}
.empty {{ color: var(--muted); font-size: .85rem; margin: 12px 4px; }}
.muted {{ color: var(--muted); font-size: .78rem; }}
.foot {{
  margin-top: 22px; color: var(--muted); font-size: .8rem;
  display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}}
@media (max-width: 900px) {{
  .hero {{ grid-template-columns: 1fr; }}
  .board {{ grid-template-columns: repeat(8, minmax(240px, 1fr)); }}
}}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div>
      <p class="muted" style="margin:0 0 6px; letter-spacing:.12em; text-transform:uppercase; font-size:.72rem;">Contract pipeline · Paris / IDF</p>
      <h1 class="brand">{esc(meta.get('firm', 'TRADITECH'))} <span>Pipeline</span></h1>
      <p class="sub">{esc(meta.get('positioning', ''))}</p>
    </div>
    <div class="stats">
      <div class="stat"><b id="stat-total">{len(leads)}</b><span>Total</span></div>
      <div class="stat"><b id="stat-hot">0</b><span>Hot (≥75)</span></div>
      <div class="stat"><b id="stat-new">{sum(1 for l in leads if l.get('status')=='new')}</b><span>New</span></div>
    </div>
  </header>

  <div class="toolbar">
    <input id="q" type="search" placeholder="Search company, contact, signal…" />
    <select id="type">
      <option value="">All types</option>
      <option value="promoteur">Promoteur</option>
      <option value="marchand">Marchand de biens</option>
      <option value="fitout">Fit-out / reno</option>
      <option value="amo">AMO / PM</option>
      <option value="hospitality">Hospitality</option>
      <option value="other">Other</option>
    </select>
    <select id="urgency">
      <option value="">All urgency</option>
      <option value="high">High</option>
      <option value="medium">Medium</option>
      <option value="low">Low</option>
    </select>
    <select id="minScore">
      <option value="0">Score ≥ 0</option>
      <option value="50">Score ≥ 50</option>
      <option value="70">Score ≥ 70</option>
      <option value="80">Score ≥ 80</option>
    </select>
    <span class="hint">Edit statuses in <code>pipeline/leads.json</code> · rebuild with <code>python pipeline/build_board.py</code></span>
  </div>

  <div class="board">
    {''.join(columns)}
  </div>

  <footer class="foot">
    <span>Generated {esc(generated)} · data updated {esc(meta.get('updated_at', '—'))}</span>
    <span>Agent finds &amp; drafts · you sell (RGPD: no auto-send)</span>
  </footer>
</div>
<script id="pipeline-data" type="application/json">{payload}</script>
<script>
const cards = [...document.querySelectorAll('.card')];
const hot = cards.filter(c => Number(c.dataset.score) >= 75).length;
document.getElementById('stat-hot').textContent = String(hot);

const q = document.getElementById('q');
const type = document.getElementById('type');
const urgency = document.getElementById('urgency');
const minScore = document.getElementById('minScore');

function apply() {{
  const query = q.value.trim().toLowerCase();
  const t = type.value;
  const u = urgency.value;
  const min = Number(minScore.value);
  cards.forEach(c => {{
    const okQ = !query || (c.dataset.q || '').includes(query);
    const okT = !t || (c.dataset.type || '') === t;
    const okU = !u || c.dataset.urgency === u;
    const okS = Number(c.dataset.score || 0) >= min;
    c.classList.toggle('hidden', !(okQ && okT && okU && okS));
  }});
  document.querySelectorAll('.col').forEach(col => {{
    const visible = col.querySelectorAll('.card:not(.hidden)').length;
    col.querySelector('.count').textContent = String(visible);
  }});
}}
[q, type, urgency, minScore].forEach(el => el.addEventListener('input', apply));
</script>
</body>
</html>
"""


def main() -> int:
    if not LEADS_PATH.exists():
        print(f"Missing {LEADS_PATH}", file=sys.stderr)
        return 1
    data = load_leads()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    html = build_html(data)
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(data.get('leads', []))} leads)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

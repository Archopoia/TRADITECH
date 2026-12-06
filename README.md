# TRADITECH — Contract pipeline

Paris architectural studio BD board. Agent finds / qualifies / drafts. You sell.

## Quick start

```bash
python pipeline/build_board.py
start public/index.html   # Windows
# or: python -m http.server 8080 --directory public
```

## GitHub Pages (private repo)

Workflow: `.github/workflows/pages.yml` deploys `public/` on every push.

**Requires GitHub Pro** (free plan cannot enable Pages on private repos). After upgrading:

1. https://github.com/settings/billing → Pro  
2. Repo → Settings → Pages → Source: **GitHub Actions**  
3. Re-run the `Deploy pipeline board` workflow  

Site URL will be `https://archopoia.github.io/TRADITECH/`  

Note: even with Pro, the *published* URL is world-readable. Keep the repo private for source control; don’t put secrets in the HTML. For a truly private URL you need Enterprise “Private Pages” or an auth proxy.

## Layout

| Path | Role |
|---|---|
| `pipeline/leads.json` | Source of truth |
| `pipeline/build_board.py` | Regenerates board |
| `public/index.html` | Self-contained kanban |
| `.cursor/rules/bd-agent.mdc` | ICP + chase rules |
| `AUTOMATION.md` | Daily Cloud Automation prompt |
| `skills/` | skills.sh installs (GTM etc.) |

## Daily Automation

Weekday morning Cloud Agent:

1. Chase ICP leads via Firecrawl + GTM skills  
2. Merge into `leads.json`  
3. Rebuild `public/index.html`  
4. Summarize top hot leads  

You: open the board, call the top 5, move statuses in JSON (or ask the agent).

## Install GTM skills (skills.sh)

```bash
npx skills add getcargohq/gtm-skills --all
```

Also useful: Firecrawl plugin (`find-leads`, `enrich-lead`, `local-businesses`).

## Status flow

`new → qualified → contacted → meeting → proposal → won | lost | nurture`

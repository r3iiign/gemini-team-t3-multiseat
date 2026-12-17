# Gemini Team Standard + T3 Code Multi-Seat Skill

Complete **A-to-Z** seamless automation & clickable Q&A agent skill to claim a **free `$0.00` `.com` domain** via **Northwest Registered Agent** (with Cloudflare Catch-All email routing), activate **5 independent Antigravity seats** (`admin@<domain>` + `seat2..seat5@<domain>`) on a **30-day `$0.00` Google Workspace Gemini Team Standard trial**, wire them into **T3 Code**, and optionally enroll them in **Quota-Watch / `quota-router`**.

## Contents
- `SKILL.md` — Seamless automation playbook (Phases 0–6) using clickable `ask_question` modals and pausing **only** for card / 2FA / BotGuard / OAuth consent
- `references/pitfalls-and-recovery.md` — Fixes for BotGuard, SMS loops, expired OAuth ports, `Starter Quota`, and `Quota-Watch` Codex tail-read stalls
- `scripts/start_browser_daemon.py` — WMI-detached `agent-browser --auto-connect --idle-timeout 0` launcher so Chrome only asks **Allow / Autoriser ONCE** per session
- `scripts/t3_multiseat_oauth.py` — Automated T3 Code provider creation + Effect RPC OAuth URL capture + Chrome Incognito launcher
- `scripts/probe_t3_antigravity_seats.py` — Read-only verification probe for token health, seat emails, and live quota

## Quick Start for Your Agent

### 1. Clone into your skills folder
```powershell
git clone https://github.com/r3iiign/gemini-team-t3-multiseat.git "$env:USERPROFILE\.agents\skills\gemini-team-t3-multiseat"
```
*(Or copy into your T3 Code Antigravity skills folder: `~/.t3/userdata/providers/antigravity/<hash>/config/skills/gemini-team-t3-multiseat`.)*

### 2. Paste this prompt into your AI agent (T3 Code / Antigravity / Codex)
> Run the `gemini-team-t3-multiseat` skill (`SKILL.md` and `references/pitfalls-and-recovery.md`) from A to Z seamlessly.
> Use clickable `ask_question` choice modals (with options I can click instead of typing plain-text replies) for every onboarding question and gate.
> Start by running `python scripts/start_browser_daemon.py --open-inspect` so Chrome only asks me to click Allow/Autoriser ONCE for the whole session, then automate everything possible in the browser and CLI (Northwest `$0.00` `.com` checkout setup, Cloudflare DNS & Catch-All, Northwest Personalized nameservers, Workspace pre-fill, seat 2–5 invites & Incognito tabs, T3 Code Effect RPC OAuth, token probe, and Quota-Watch) — pausing ONLY when I need to enter my card, 2FA/SMS, or click Google BotGuard / OAuth Allow.

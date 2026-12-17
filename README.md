# Gemini Team Standard + T3 Code Multi-Seat Skill

Complete **A-to-Z** agent skill & automation scripts to set up **5 independent Antigravity seats** (`admin@<domain>` + `seat2..seat5@<domain>`) on a **30-day `$0.00` Google Workspace Gemini Team Standard trial**, wire them into **T3 Code**, and optionally enroll them in **Quota-Watch / `quota-router`**.

## Contents
- `SKILL.md` — Full step-by-step playbook (Phases 1–6) with safety & billing guardrails
- `references/pitfalls-and-recovery.md` — Fixes for BotGuard, SMS loops, expired OAuth ports, `Starter Quota`, and `Quota-Watch` Codex tail-read stalls
- `scripts/t3_multiseat_oauth.py` — Automated T3 Code provider creation + Effect RPC OAuth URL capture + Chrome Incognito launcher
- `scripts/probe_t3_antigravity_seats.py` — Read-only verification probe for token health, seat emails, and live quota

## Quick Start for Your Agent

### Option A — Clone directly into your skills folder
```powershell
git clone https://github.com/r3iiign/gemini-team-t3-multiseat.git "$env:USERPROFILE\.agents\skills\gemini-team-t3-multiseat"
```
*(Or copy into your T3 Code Antigravity skills folder: `~/.t3/userdata/providers/antigravity/<hash>/config/skills/gemini-team-t3-multiseat`.)*

### Option B — Prompt to send to your AI agent (T3 Code / Antigravity / Codex)
> Read and follow the `gemini-team-t3-multiseat` skill (`SKILL.md` and `references/pitfalls-and-recovery.md`) step by step from A to Z.
> Help me set up:
> 1. My custom domain on Cloudflare (Free plan) with Email Routing Catch-All forwarding to my personal Gmail.
> 2. A 30-day `$0.00` Google Workspace Gemini Team Standard trial (`admin@<my-domain>`) — Flexible/Monthly only, never clicking `START PAID SERVICE`.
> 3. Seats 2–5 (`seat2`..`seat5@<my-domain>`) invited and activated cleanly one by one.
> 4. All 5 seats wired into T3 Code using `scripts/t3_multiseat_oauth.py` and verified with `scripts/probe_t3_antigravity_seats.py`.
> 5. *(Optional)* Enrolled into `Quota-Watch` / `quota-router` if installed.
> Pause and ask me to act manually whenever a step triggers BotGuard, phone SMS, billing, or Google OAuth consent, and tell me the exact Incognito steps each time.

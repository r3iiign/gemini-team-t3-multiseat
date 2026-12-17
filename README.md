# Gemini Team Standard + T3 Code Multi-Seat Skill

Complete **A-to-Z** interactive Q&A agent skill & automation scripts to claim a **free `$0.00` `.com` domain** via **Northwest Registered Agent** (with Cloudflare Catch-All email routing), activate **5 independent Antigravity seats** (`admin@<domain>` + `seat2..seat5@<domain>`) on a **30-day `$0.00` Google Workspace Gemini Team Standard trial**, wire them into **T3 Code**, and optionally enroll them in **Quota-Watch / `quota-router`**.

## Contents
- `SKILL.md` — Interactive Q&A playbook (Phases 0–6: Northwest `$0.00` `.com` → Cloudflare → Workspace → T3 Code → Quota-Watch) with safety & billing guardrails
- `references/pitfalls-and-recovery.md` — Fixes for BotGuard, SMS loops, expired OAuth ports, `Starter Quota`, and `Quota-Watch` Codex tail-read stalls
- `scripts/t3_multiseat_oauth.py` — Automated T3 Code provider creation + Effect RPC OAuth URL capture + Chrome Incognito launcher
- `scripts/probe_t3_antigravity_seats.py` — Read-only verification probe for token health, seat emails, and live quota

## Quick Start for Your Agent

### 1. Clone into your skills folder
```powershell
git clone https://github.com/r3iiign/gemini-team-t3-multiseat.git "$env:USERPROFILE\.agents\skills\gemini-team-t3-multiseat"
```
*(Or copy into your T3 Code Antigravity skills folder: `~/.t3/userdata/providers/antigravity/<hash>/config/skills/gemini-team-t3-multiseat`.)*

### 2. Paste this prompt into your AI agent (T3 Code / Antigravity / Codex)
> Run the `gemini-team-t3-multiseat` skill (`SKILL.md` and `references/pitfalls-and-recovery.md`) from A to Z as an interactive Q&A.
> Start with Phase 0: ask me for any information you need (whether I want to get the free `$0.00` `.com` domain from Northwest Registered Agent or use an existing domain, my personal Gmail for Catch-All forwarding, Cloudflare status, seat preferences, etc.) before acting.
> Pause at each manual checkpoint (Northwest `$0.00` domain checkout, DNS/nameservers, Google BotGuard signup/invites, SMS verification, `$0.00` Workspace checkout, and 5-minute OAuth consent) with clear Incognito instructions, and wait for my confirmation before continuing.

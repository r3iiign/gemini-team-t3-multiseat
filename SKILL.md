---
name: gemini-team-t3-multiseat
description: End-to-end (A-to-Z) seamless interactive Q&A playbook and automation scripts for setting up a free Northwest Registered Agent .com domain with Cloudflare Catch-All email routing, activating a 30-day Google Workspace Gemini Team Standard trial (5 isolated Antigravity seats), wiring all seats into T3 Code via Effect RPC + Google OAuth, and enrolling them into Quota-Watch / quota-router. Use when a user asks to set up multi-seat Gemini Team / Antigravity accounts for T3 Code from scratch.
---

# Gemini Team Standard + T3 Code Multi-Seat (A-to-Z Seamless Automation)

Set up **5 independent Antigravity seats** (`admin@<domain>` + `seat2..seat5@<domain>`) under a **30-day `$0.00` Google Workspace Gemini Team Standard trial** with a **free `$0.00` `.com` domain**, wire every seat into **T3 Code**, and enroll them into **Quota-Watch / `quota-router`**.

> [!IMPORTANT]
> **Per-seat quota isolation:** Usage credits in Gemini Team Standard are assigned **per user** and are **not shared** across seats (`5 × $25 = $125` equivalent value across 5 seats). Each seat gets its own independent `refresh_token` and quota bucket in T3 Code.

---

## Mandatory UX & Automation Rules (DO NOT VIOLATE)

### 1. Always Use `ask_question` Clickable Modals (Never Text-Wall Questionnaires)
- **Every choice and every checkpoint gate MUST use the `ask_question` tool** so the user simply **clicks an answer button** (and uses the built-in write-in box only when typing a custom domain or email).
- **Inspect local environment BEFORE asking:** First check whether Chrome (`agent-browser` tabs / logged-in Gmail), T3 Code (`orchestrator_capabilities`), and `quota-router` (`%LOCALAPPDATA%\quota-router\registry.json`) are present. If you detect the user's Gmail or tools automatically, offer the detected value as a **1-click option** in `ask_question`.
- **Never** dump a long numbered list of questions in plain text asking the user to type paragraphs back.

### 2. Automate EVERYTHING Except Credit Card / 2FA / BotGuard / OAuth Consent
- **The agent MUST drive the browser (`agent-browser`) and CLI for every automated step:**
  - Domain search + checkout setup on Northwest (declining upsells)
  - Full Cloudflare onboarding + copying nameservers + switching Northwest **Personalized nameservers** + deleting legacy `businessidentity.llc` `MX`/`SPF` records + configuring **Email Routing Catch-All**
  - Pre-filling Workspace signup fields (`Region: United States`, `admin@<domain>`, Oregon tax-exempt billing address `1120 NW Couch St, Portland, OR 97201`)
  - Inviting `seat2..seat5@<domain>` in `admin.google.com/ac/users` + extracting `https://c.gle/...` invite links from Gmail + opening clean `--incognito` windows per seat
  - Running `scripts/t3_multiseat_oauth.py`, `scripts/probe_t3_antigravity_seats.py`, and `quota-router` CLI enrollment
- **Pause for the user ONLY when human input is strictly unavoidable:**
  1. One-time Chrome **Allow / Autoriser** remote-debugging popup
  2. Northwest domain checkout **phone 2FA + credit card**
  3. Gmail destination verification link click *(if Gmail isn't already logged in for auto-click)*
  4. Google BotGuard **Get started** click + SMS/password + Workspace **`$0.00` credit card** checkout
  5. Seat invite **`Join the team`** + password in clean Incognito
  6. Clicking **Continue / Allow** on the 5 Chrome OAuth tabs (within 5 minutes)

### 3. Persistent Browser Daemon (Click "Allow / Autoriser" ONCE Only)
- On Windows, normal shell tool calls kill background processes or let `agent-browser` idle out, forcing Chrome 136+ to re-prompt **Allow / Autoriser** on every command.
- **ALWAYS start browser work with `scripts/start_browser_daemon.py --open-inspect`:**
  ```powershell
  python scripts/start_browser_daemon.py --open-inspect
  ```
  This spawns `agent-browser --auto-connect --idle-timeout 0` via **WMI (`Win32_Process.Create`)** outside the shell job object so it stays permanently connected for the entire workflow.
- If `STATUS=WAITING_ALLOW` is printed, call `ask_question` with a 1-click confirmation button (`"I clicked Allow / Autoriser in Chrome"`), then verify `agent-browser tab` — **never spawn duplicate connections** once connected.

### 4. Billing & Safety Red Lines
- Always keep **Annual** toggle **OFF** (**Flexible / Monthly plan**) and verify **`Total due today: $0.00`** on both Northwest and Google Workspace.
- **NEVER click `START PAID SERVICE` / `Enable paid service`** in Google Admin after trial activation — it immediately ends the 30-day free trial and bills `$25/seat/month`.
- Set a **Day-28** reminder to cancel at `admin.google.com` → **Billing → Subscriptions → Gemini Team Standard → Cancel subscription**.
- Never print, log, or commit `acp_token.json`, `refresh_token`, `client_secret`, access tokens, passwords, or payment details.

---

## Phase 0 — Seamless Q&A Onboarding (`ask_question` + Browser Attach)

1. **Attach Persistent Browser First:**
   Run `python scripts/start_browser_daemon.py --open-inspect`.
   - If `STATUS=WAITING_ALLOW`, prompt via `ask_question`:
     - Question: *"Chrome needs a one-time Allow click for remote debugging so I can automate everything seamlessly. Have you clicked Allow (Autoriser) in Chrome?"*
     - Options: `["(Recommended) Yes, I clicked Allow — continue", "Remote debugging toggle wasn't enabled yet (open chrome://inspect/#remote-debugging)"]`
   - Once `STATUS=CONNECTED` / `ALREADY_CONNECTED`, inspect open tabs (`agent-browser tab`) to spot any already logged-in Gmail / Cloudflare / Northwest sessions, and check `orchestrator_capabilities` + `%LOCALAPPDATA%\quota-router\registry.json`.

2. **Collect Missing Inputs via Clickable `ask_question` Modal:**
   Send a **single** `ask_question` call covering only the missing items. Every question in `ask_question` **must have at least 2 clickable options** AND the UI automatically provides a **built-in write-in text box** underneath where the user can type their custom domain or Gmail directly (do **not** add a manual `"Other"` option):
   - **Q1 (Domain Source):** *"How should we get your custom `.com` domain?"*
     - `"(Recommended) Free $0.00 .com on Northwest Registered Agent (automate setup; I'll enter card)"`
     - `"I already own a domain (type it in Q2's write-in box)"`
     - `"Use a low-cost fallback registrar (Spaceship .cfd ~$0.59 or NamesLink .xyz $0.01)"`
   - **Q2 (Domain Name):** *"Which domain name should we register/use? (Type your exact domain in the write-in box below, or click an option):"*
     - `"(Recommended) Auto-pick & check a clean available .com on Northwest for me"`
     - `"Show me 3 available .com name ideas first before checkout"`
   - **Q3 (Forwarding Gmail):** *"Which personal `@gmail.com` should receive all seat codes & invites via Catch-All? (Or type it in the write-in box below):"*
     - If a Gmail was detected in Chrome: `["(Recommended) Use <detected_gmail>", "Open another Chrome profile/tab to pick a different Gmail"]`
     - If no Gmail was detected yet: `["(Recommended) Auto-detect from my currently open Chrome Gmail tab", "I'll sign into Gmail in Chrome now so you can read it"]`
   - **Q4 (Seats & Quota-Watch):** *"Which seats and tools should I configure automatically?"*
     - `"(Recommended) All 5 seats (admin, seat2..seat5) + T3 Code + Quota-Watch"`
     - `"All 5 seats + T3 Code only (skip Quota-Watch)"`

---

## End-to-End Automated Workflow (Phases 1–6)

### Phase 1 — Free `$0.00` `.com` Domain + Automated Cloudflare Catch-All

**Goal:** Claim `<domain>` at `$0.00`, switch nameservers to Cloudflare, clean old DNS, and route `*@<domain>` → `<personal_gmail>`.

1. **Automated Domain Setup on Northwest (`https://www.northwestregisteredagent.com/domains`)** *(skip if user already owns `<domain>`)*:
   - **Agent:** Open Northwest Domains via `agent-browser open`, search the desired `.com`, confirm it is available at **`$0.00`**, advance to checkout, and ensure **all upsells are unchecked** (NO LLC `$39+`, NO Registered Agent `$125/yr`, NO Plus Hosting `$16/mo` — **Total = `$0.00`**).
   - **Q&A Gate 1 (Human-only card/2FA):** Call `ask_question` asking the user to enter their contact info, phone 2FA, and real non-prepaid Visa/Mastercard in the open Northwest tab and confirm:
     - `"(Recommended) $0.00 domain checkout completed"`
     - `"Card rejected / Payment Error — switch to Spaceship or NamesLink"`
2. **100% Automated Cloudflare + Northwest Nameservers + Email Routing (Agent drives `agent-browser`):**
   - **Agent:** Open `https://dash.cloudflare.com`, add `<domain>` on the **Free (`$0`)** plan, copy Cloudflare's 2 nameservers (`<ns1>.ns.cloudflare.com`, `<ns2>.ns.cloudflare.com`).
   - **Agent:** Open `https://accounts.northwestregisteredagent.com` → **Web Services → Domains → Nameserver Settings → Edit** → select **Personalized nameservers**, fill both Cloudflare nameservers, and click **Save**.
   - **Agent:** In Cloudflare → **DNS → Records**, delete legacy `businessidentity.llc` `MX` and conflicting `SPF` `TXT` records.
   - **Agent:** In Cloudflare → **Email → Email Routing**, add `<personal_gmail>` as Destination address.
     - If Gmail is already open/logged in on Chrome, auto-open the verification email and click **Verify email address**; otherwise call `ask_question` with options `["(Recommended) I clicked the Cloudflare verification link in my Gmail", "Resend the Cloudflare verification email"]`.
   - **Agent:** Enable **Catch-all** → **Send to an email** → `<personal_gmail>`, enable Email Routing, and verify live DNS:
     ```powershell
     Resolve-DnsName <domain> -Type MX
     Resolve-DnsName <domain> -Type TXT
     ```

---

### Phase 2 — Google Workspace Gemini Team Standard (`$0.00` 30-Day Trial)

**Goal:** Create `admin@<domain>` and activate the 5-seat trial cleanly without triggering BotGuard loops.

1. **Agent:** Launch a clean **Chrome Incognito** window (`chrome.exe --incognito`) directly to:
   `https://workspace.google.com/checkout?uj=2606-checkoutentry-signup-coreflow-accountredirect&uj=agy&uj=entrypoint-xpaxs-agymarketinggtstandard&uj=2612-entrypoint-xpaxs-agymarketing-signupcta-default`
   *(Or pre-select **Region: United States** and `admin@<domain>` in a clean browser context, then hand the **Get started** click to the user so BotGuard doesn't trigger.)*
2. **Q&A Gate 2A (BotGuard + Email Code + Password):** Call `ask_question` instructing the user:
   - Click **Get started** manually, enter the **6-digit code** arriving in `<personal_gmail>`, set the admin password, and if phone SMS prompts, **re-select country code (e.g. `+212`)** from `+1` before entering the number *(see `references/pitfalls-and-recovery.md` §2 if SMS loops)*.
   - Options: `["(Recommended) Logged in & at Plan/Checkout page — continue", "Hit SMS verification loop — apply recovery fix"]`
3. **Plan & US Tax-Exempt Checkout:**
   - Ensure **Annual** toggle stays **OFF** (**Flexible / Monthly**), click **Try at no cost for 30 days**, set **Country: `United States`**, and use Oregon `0%` tax address:
     - Street: `1120 NW Couch St`, City: `Portland`, State: `Oregon (OR)`, ZIP: `97201`
   - **Q&A Gate 2B (Human-only card):** Call `ask_question` to wait for the user to enter their card, confirm **`Total due today: $0.00`**, and complete checkout:
     - Options: `["(Recommended) $0.00 Workspace trial is active", "Checkout/card issue — need help"]`
4. **Agent Verification:** Confirm `https://admin.google.com/ac/billing/subscriptions` shows **Gemini Team Standard = Active (Flexible, 1/5 assigned)** and `https://gemini.admin.google.com/antigravity` is **Active** (can take up to 15 min).

---

### Phase 3 — Automated Seat 2–5 Invites + Clean Incognito Activation

1. **Agent:** Open `https://admin.google.com/ac/users` via `agent-browser` (or guide user if admin session is Incognito-only) and **automatically invite** `seat2@<domain>`, `seat3@<domain>`, `seat4@<domain>`, and `seat5@<domain>`.
2. **Agent:** Open `<personal_gmail>` in Chrome, search `"invited you to join Gemini for business"`, extract each of the 4 **`https://c.gle/...`** invite links, and launch **one clean Chrome Incognito window per seat** (one after another or cleanly isolated) so the user doesn't mix sessions:
   - **CRITICAL:** Never leave any seat unaccepted — OAuth will fail with `"Couldn't find your Google Account"`.
3. **Q&A Gate 3:** Call `ask_question` before running Phase 4:
   - Question: *"Have all seats (`admin`, `seat2`..`seat5`) clicked 'Join the team', set their password, and shown Active in Google Admin?"*
   - Options: `["(Recommended) Yes, all seats are Active — launch T3 Code OAuth", "One or more seats had an error — troubleshoot"]`

---

### Phase 4 — Wire All 5 Seats into T3 Code (Automated RPC + Incognito OAuth)

1. **Agent:** Run `scripts/t3_multiseat_oauth.py` to upsert all provider instances in T3 Code, handle Effect RPC `Ack` frames + `orchestrationProtocol=2`, capture fresh 5-minute OAuth URLs, and open Chrome Incognito tabs in exact seat order:
   ```powershell
   python scripts/t3_multiseat_oauth.py --seats admin,seat2,seat3,seat4,seat5 --open-incognito
   ```
2. **Q&A Gate 4 (within 5 minutes of launch):**
   - Print the exact tab/port → `seat@<domain>` mapping, then immediately call `ask_question`:
     - Question: *"I opened the 5 Chrome Incognito OAuth tabs in order. Sign in & click Continue/Allow on each tab within 5 minutes, then click below:"*
     - Options: `["(Recommended) Approved all 5 tabs — verify tokens now", "One or more tabs expired or errored — re-launch affected seats"]`

---

### Phase 5 — Automated Verification (Zero-Leak Probe + Capabilities)

1. **Agent:** Run the read-only verification script:
   ```powershell
   python scripts/probe_t3_antigravity_seats.py
   ```
2. **Agent:** Call `orchestrator_capabilities` to confirm all 5 instances (`antigravity_antigravity_admin` .. `seat5`) show **`enabled: true`** and **`gemini-4-hydrogen`**.

---

### Phase 6 — Automated `Quota-Watch` / `quota-router` Enrollment (If Requested / Detected)

If `%LOCALAPPDATA%\quota-router` / `~/.config/quota-router/registry.json` exists and the user selected Quota-Watch in Phase 0:

1. **Agent:** Verify `quota_router_core.py`, `quota_router_cli.py`, and `quota_watch_daemon.py` prerequisites (custom `--provider-instance`, `--quota-group`, and 1 MB Codex `.jsonl` tail-reading).
2. **Agent:** Enroll all seats automatically via `quota-router`:
   ```powershell
   foreach ($s in @("admin","seat2","seat3","seat4","seat5")) {
     quota-router add-provider "antigravity_gemini_$s" `
       --probe-type antigravity_oauth_quota `
       --provider-instance "antigravity_antigravity_$s" `
       --quota-group gemini `
       --cost-tier subscription `
       --publishable-safe true

     quota-router add-model "antigravity_antigravity_$s/gemini-4-hydrogen" `
       --provider-instance "antigravity_antigravity_$s" `
       --model-id gemini-4-hydrogen `
       --bucket "antigravity_gemini_$s" `
       --family gemini `
       --publishable-safe true `
       --roles antigravity_seat_pool,builder_code_algo,builder_ui_creative,blind_judge_visual
   }
   ```
3. **Agent:** Restart `Quota-Watch` daemon cleanly and verify:
   ```powershell
   quota-router status
   quota-router doctor
   quota-router route antigravity_seat_pool
   ```
   Confirm `overall=PASS`, `stale=False`, and all `antigravity_gemini_<seat>` buckets show `GREEN ok`.

---

## Final Completion Checklist

- [ ] Persistent browser daemon used (`scripts/start_browser_daemon.py`) with single one-time Chrome Allow.
- [ ] All choices & gates presented as clickable `ask_question` modals.
- [ ] Northwest `$0.00` `.com` + Cloudflare DNS (`MX` + `TXT`) active; Catch-all forwards `*@<domain>` to personal Gmail.
- [ ] Gemini Team Standard trial active (`$0.00`, Flexible/Monthly, `START PAID SERVICE` untouched, Day-28 cancel reminder set).
- [ ] All 5 Workspace accounts (`admin`, `seat2`..`seat5`) accepted invites and are **Active**.
- [ ] `scripts/probe_t3_antigravity_seats.py` + `orchestrator_capabilities` verify 5/5 valid tokens and `gemini-4-hydrogen`.
- [ ] *(If using `quota-router`)* `quota-router status` + `quota-router doctor` return `GREEN` and `PASS`.

---
name: gemini-team-t3-multiseat
description: End-to-end (A-to-Z) playbook and scripts for setting up a custom domain with Cloudflare Catch-All email routing, activating a 30-day Google Workspace Gemini Team Standard trial (up to 5 isolated Antigravity seats), wiring all seats into T3 Code via Effect RPC + Google OAuth, and enrolling them into Quota-Watch / quota-router. Use when a user asks to set up multi-seat Gemini Team / Antigravity accounts for T3 Code from scratch.
---

# Gemini Team Standard + T3 Code Multi-Seat (A-to-Z)

Set up **5 independent Antigravity seats** (`admin@<domain>` + `seat2..seat5@<domain>`) under a **30-day `$0.00` Google Workspace Gemini Team Standard trial**, wire every seat into **T3 Code** with isolated `acp_token.json` credentials, and optionally enroll them into **Quota-Watch / `quota-router`**.

> [!IMPORTANT]
> **Per-seat quota isolation:** Usage credits in Gemini Team Standard are assigned **per user** and are **not shared** across seats (`5 × $25 = $125` equivalent value across 5 seats). Each seat gets its own independent `refresh_token` and quota bucket in T3 Code.

---

## Safety & Anti-Mistake Guardrails (Read First)

1. **Human-only steps vs. agent steps:**
   - Google BotGuard (`jointeam`, Workspace signup, `AddSession`) blocks automated headless clicks (`"Are you a robot?"` / `"unusual activity"`). Let the user click **Get started**, enter SMS/passwords, enter billing details, and approve Google OAuth consent manually in a clean **Chrome Incognito** window.
   - Never print, log, or commit `acp_token.json`, `refresh_token`, `client_secret`, access tokens, passwords, or payment details.
2. **Billing Red Line:**
   - Always keep **Annual** toggle **OFF** (`Flexible / Monthly` plan) and verify **`Total due today: $0.00`** before confirming checkout.
   - **NEVER click `START PAID SERVICE` / `Enable paid service`** in Google Admin after trial activation — it immediately terminates the 30-day free trial and starts billing `$25/seat/month`.
   - Set a calendar reminder for **Day 28** to cancel in `admin.google.com` → **Billing → Subscriptions → Gemini Team Standard → Cancel subscription**.
3. **5-Seat Hard Cap During Trial:**
   - Gemini Team Standard trial allows **max 5 assigned licenses** (`admin` + `seat2`..`seat5`). Adding a 6th prompts to start paid service.
4. **Trial Model Behavior (`Starter Quota`):**
   - Expect only **`gemini-4-hydrogen`** (`low` / `medium` / `high` / `xhigh`) to be enabled during the 30-day free trial. `gemini-4-neon`, `gemini-4-carbon`, and `claude-*-5-5` appear disabled in `fetchAvailableModels` on trial accounts — this is normal.

---

## Phase 0 — Interactive Q&A Onboarding (Ask Before Acting)

Run this workflow as a **step-by-step interactive Q&A wizard**. **NEVER guess or fabricate** a domain name, email address, registrar, or manual step completion.

If any required input is not yet in the conversation, **ask the user first** (group missing questions cleanly; use `ask_question` for choices and concise numbered questions for text inputs like domain/email):

**Opening Q&A (Ask only what is still unknown):**
1. **Website / Domain (`<domain>`):** Do you already own a custom domain?
   - **If No (Recommended default):** Guide the user to claim a **free `$0.00` `.com` domain** on **Northwest Registered Agent** (`https://www.northwestregisteredagent.com/domains`) first, and ask what `.com` name they want to check/register. *(Fallback if Northwest rejects non-US/prepaid cards: `Spaceship.com` `.cfd` ~$0.59 or `NamesLink` `.xyz` $0.01.)*
   - **If Yes:** Ask for the exact `<domain>` and registrar (Northwest, Namecheap, Porkbun, Cloudflare, GoDaddy, etc.).
2. **Forwarding Gmail (`<personal_gmail>`):** Which personal `@gmail.com` address should receive all verification codes and seat invites via Cloudflare Catch-All?
3. **Cloudflare Readiness:** Do you already have a Cloudflare account ready to add this domain on the Free (`$0`) plan?
4. **Seat Count & Prefixes:** Should we set up all **5 seats** with default names (`admin`, `seat2`, `seat3`, `seat4`, `seat5` `@<domain>`), or custom names/fewer seats?
5. **Tools Check:** *(Inspect locally first if you have terminal access; otherwise ask)* Is T3 Code running locally, and do you also want `Quota-Watch` / `quota-router` configured at the end?

> [!NOTE]
> **Q&A Gate Rule:** Whenever a phase hits a missing detail or a human-only browser action (domain checkout, DNS/nameservers, BotGuard `Get started`/`Join the team`, SMS challenge, billing card, or OAuth consent), **pause, ask one clear question / give the exact Incognito action, and wait for the user's answer** before advancing.

---

## End-to-End Workflow (Phases 1–6)

### Phase 1 — Domain (Northwest `$0.00` `.com`) + Cloudflare Catch-All Email Routing

**Goal:** Own a `.com` domain cleanly at `$0.00` and route every `@<domain>` address (`admin@<domain>`, `seat2@<domain>`, ..., `seat5@<domain>`) into `<personal_gmail>` so all verification codes and invites land in one inbox.

1. **Get a Free `$0.00` `.com` Domain on Northwest Registered Agent (skip if user already has a domain):**
   - Open `https://www.northwestregisteredagent.com/domains`, search for the desired `.com` domain, and verify the price shows **`$0.00`** (with free annual renewal as long as the domain stays at Northwest).
   - **Checkout Guardrails (CRITICAL):**
     - **Decline all upsells:** Do **NOT** add LLC formation (`$39+`), Registered Agent (`$125/yr`), or Plus Hosting (`$16/mo`) — keep **only** the free domain.
     - Enter real contact info + phone (2FA) + a real non-prepaid Visa/Mastercard (prepaid/virtual cards are rejected).
     - Verify **`Total = $0.00`** before submitting.
   - *(Fallback if Northwest throws `Payment Error` on a non-US card: use `Spaceship.com` `.cfd` or `NamesLink` `.xyz` instead and turn off auto-renew.)*
2. **Add the domain to Cloudflare (Free `$0` plan) & update Nameservers:**
   - Add `<domain>` in Cloudflare on the **Free (`$0`)** plan and copy Cloudflare's 2 assigned nameservers (e.g. `xxx.ns.cloudflare.com`, `yyy.ns.cloudflare.com`).
   - **On Northwest Registered Agent (`accounts.northwestregisteredagent.com`):** Open the domain under **Web Services → Domains → Nameserver Settings → Edit**, switch from *Use our nameservers* to **Personalized nameservers**, enter Cloudflare's 2 nameservers, and click **Save**.
   - *(On other registrars: replace default nameservers with Cloudflare's 2 nameservers via External/Custom Nameservers.)*
3. **Wait for Active status in Cloudflare**, then open **Email → Email Routing**:
   - Add `<personal_gmail>` as a **Destination address** and ask the user to click the verification link sent to their Gmail.
   - Enable **Catch-all** → Action: **Send to an email** → `<personal_gmail>`.
   - Enable Email Routing and **clean up conflicting legacy DNS records** (on Northwest, delete default `businessidentity.llc` `MX` / `SPF` `TXT` records so only Cloudflare's `route1/2/3.mx.cloudflare.net` MX + Cloudflare SPF/DKIM remain).
4. **Q&A Gate 1:** Ask the user to confirm once nameservers are updated and the Gmail destination link is clicked, then verify live DNS before continuing:
   ```powershell
   Resolve-DnsName <domain> -Type MX
   Resolve-DnsName <domain> -Type TXT
   ```
   Confirm `route1.mx.cloudflare.net` / `route2.mx.cloudflare.net` / `route3.mx.cloudflare.net` are returned.

---

### Phase 2 — Google Workspace Gemini Team Standard (30-Day `$0.00` Trial)

**Goal:** Create `admin@<domain>` and activate the 5-seat trial cleanly without triggering BotGuard loops.

1. Open a **fresh Chrome Incognito window** (`Ctrl+Shift+N`) with **no personal Gmail logged in**.
2. Go to the Gemini Team Standard signup/checkout URL (`https://workspace.google.com/checkout?uj=2606-checkoutentry-signup-coreflow-accountredirect&uj=agy&uj=entrypoint-xpaxs-agymarketinggtstandard&uj=2612-entrypoint-xpaxs-agymarketing-signupcta-default`).
3. Select **Region: United States**, enter `admin@<domain>`, and ask the user to click **Get started** manually.
4. Ask the user to enter the **6-digit verification code** from `<personal_gmail>` (via Catch-all) and set the admin password.
   - *If phone SMS loops on `"There is something unusual about your activity"`:* read `references/pitfalls-and-recovery.md` (Section 2) immediately before burning SMS attempts.
5. **Plan & Billing Checkout:**
   - Leave **Annual** toggle **OFF** (**Flexible / Monthly plan**).
   - Click **Try at no cost for 30 days**.
   - **Country:** `United States`.
   - **Tax-Exempt US Address** (e.g., Oregon `0%` sales tax): Street `1120 NW Couch St`, City `Portland`, State `Oregon (OR)`, ZIP `97201`.
   - Ask the user to enter a valid non-prepaid Visa/Mastercard, verify **`Total due today: $0.00`**, and confirm checkout.
6. **Q&A Gate 2:** Once the user confirms checkout succeeded, verify in **Google Admin → Billing → Subscriptions** (`https://admin.google.com/ac/billing/subscriptions`):
   - `Gemini Team Standard` = **Active**, **Flexible plan**, **1 assigned** (5 limit), **Paid service starts in ~29–30 days**.
   - Check `https://gemini.admin.google.com/antigravity` shows Antigravity **On / Active** (can take up to 15 minutes after checkout to finish provisioning).

---

### Phase 3 — Invite & Activate Seats 2–5

1. In `https://admin.google.com/ac/users`, invite the remaining users one by one (e.g., `seat2@<domain>`, `seat3@<domain>`, `seat4@<domain>`, `seat5@<domain>`).
2. Check `<personal_gmail>` Catch-all inbox for the `"admin@<domain> invited you to join Gemini for business"` emails and extract each **`Create account to join` / `Accept my invitation`** URL (`https://c.gle/...`).
3. **CRITICAL — One clean Incognito window per seat signup:**
   - Open a **fresh Incognito window** for `seat2@<domain>`, click **Join the team**, create the account + password, finish onboarding, then **close that Incognito window**.
   - Repeat for `seat3@<domain>`, `seat4@<domain>`, and `seat5@<domain>`.
   - **Do NOT skip any invite:** an unaccepted invite means the Google account does not exist yet (OAuth will later say `"Couldn't find your Google Account"`).
4. **Q&A Gate 3:** Confirm with the user that all invited seats (`admin`, `seat2`..`seat5`) show **Active** in `https://admin.google.com/ac/users` **before** running Phase 4 (so the 5-minute OAuth callback window does not expire).

---

### Phase 4 — Wire All 5 Seats into T3 Code (Automated RPC + Incognito OAuth)

**Why T3 Code doesn't need standalone `Antigravity.exe` updates:** T3 Code uses its own bundled ACP server (`agy_acp_server.exe`), so standalone desktop `Antigravity.exe` never needs to be touched or killed.

Run `scripts/t3_multiseat_oauth.py` to create the provider instances in T3 Code and capture fresh OAuth URLs (valid for **5 minutes**):

```powershell
python scripts/t3_multiseat_oauth.py --seats admin,seat2,seat3,seat4,seat5 --open-incognito
```

**What this script handles automatically (and why manual scripting fails without it):**
- Finds `t3.exe` (`~/.t3/runtime/versions/*/t3.exe`) and mints a pairing bootstrap token (`t3 pair`).
- Exchanges the token using `Content-Type: application/x-www-form-urlencoded` on `/oauth/token` and gets a WebSocket ticket via `POST /api/auth/websocket-ticket/rpc`.
- Connects with `?wsTicket=...&orchestrationProtocol=2&clientCapabilities=settingsSecretReferences`.
- Upserts each instance (`antigravity_antigravity_<seat>`, display name `Antigravity (<seat>)`, `driver: "antigravity"`, `enabled: true`) via `server.updateSettings`.
- Subscribes to `provider.auth.subscribe`, sends required Effect RPC **`Ack`** frames on every `Chunk`, triggers `provider.auth.start`, captures every `authorizationUrl`, and opens Chrome `--incognito` tabs in exact seat order.

**Q&A Gate 4 (within 5 minutes of launch):**
- Tell the user which tab/port maps to which account (`admin@<domain>`, `seat2@<domain>`, ..., `seat5@<domain>`).
- Ask them to click each account → **Continue / Allow**, then reply **`done`** (or tell you which seat failed so you can handle it immediately using `references/pitfalls-and-recovery.md`).
- Each tab redirects to `http://127.0.0.1:<port>/...` and T3 Code writes `acp_token.json` to `~/.t3/userdata/providers/antigravity/<sha256(instance_id)>/antigravity-acp/acp_token.json`.

---

### Phase 5 — Verify Tokens, Emails & Quotas (Zero-Leak Check)

Run the read-only probe script to confirm all instances exist on disk, refresh cleanly via Google OAuth, match their intended email, and report live quota:

```powershell
python scripts/probe_t3_antigravity_seats.py
```

Also verify in T3 Code via `orchestrator_capabilities` (or Settings → Providers) that all 5 instances show **`enabled: true`** and **`gemini-4-hydrogen`** in their model list.

---

### Phase 6 — Optional: Enroll All Seats in `Quota-Watch` / `quota-router`

**Q&A Gate 5:** If `%LOCALAPPDATA%\quota-router` / `~/.config/quota-router/registry.json` exists, ask the user whether they want the newly authenticated seats enrolled into `Quota-Watch` & `quota-router` failover roles:

1. **Prerequisites in `quota-router` code (verify before running CLI):**
   - `quota_router_core.py` has `acp_token_path_for_instance(instance_id)` and `brain_dir_for_instance(instance_id)`.
   - `quota_router_cli.py` accepts arbitrary `--provider-instance` values on `add-model` and `--provider-instance` + `--quota-group {gemini,3p}` on `add-provider`.
   - `quota_watch_daemon.py` probes every `antigravity_oauth_quota` provider grouped by `provider_instance`, and uses tail-reading (`1 MB`) on large Codex `.jsonl` session files so `state.json` never goes stale (`> 30s`).
2. **Enroll each seat (`admin`, `seat2`..`seat5`):**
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
3. **Restart `Quota-Watch` daemon** (stop `quota_watch_daemon.py` so `service_runner.py` respawns it cleanly) and verify:
   ```powershell
   quota-router status
   quota-router doctor
   quota-router route antigravity_seat_pool
   ```
   Confirm `overall=PASS`, `stale=False`, and all `antigravity_gemini_<seat>` buckets show `GREEN ok` (`0.0%` used).

---

## Final Completion Checklist

- [ ] Cloudflare DNS (`MX` + `TXT`) active; Catch-all forwards `*@<domain>` to personal Gmail.
- [ ] Gemini Team Standard trial active (`$0.00`, Flexible/Monthly, `START PAID SERVICE` untouched, Day-28 cancel reminder set).
- [ ] All 5 Workspace accounts (`admin`, `seat2`..`seat5`) accepted invites and are **Active**.
- [ ] `scripts/probe_t3_antigravity_seats.py` reports 5/5 valid tokens, correct emails, and `rem=1` quota.
- [ ] `orchestrator_capabilities` lists all 5 instances with `gemini-4-hydrogen`.
- [ ] *(If using `quota-router`)* `quota-router status` + `quota-router doctor` return `GREEN` and `PASS`.

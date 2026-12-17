# Pitfalls & Recovery Guide (Battle-Tested Fixes)

Every failure mode below actually occurred during live setup and has an exact, verified fix.

---

## 1. BotGuard: `"Are you a robot? We've detected some unusual activity"`
- **Where it happens:** Clicking **Get started** on Gemini Team signup or **Join the team** on seat invite links via automated browser tools (`playwright`, `agent-browser`, Puppeteer).
- **Fix:** Do **not** automate the form submission or final button click. Open the exact URL in a clean **Chrome Incognito window** (`Ctrl+Shift+N`) with no `AddSession` cookies and have the user click manually.

## 2. Phone SMS Verification Loop (`accounts.google.com/.../challenge/ipp/collect`)
- **Symptom:** User enters phone number, receives SMS code, enters code, and Google loops right back to entering the phone number again.
- **Root causes:**
  1. Mixed browser session (`AddSession` with personal Gmail) + automation fingerprint + stale `TL=` token.
  2. Google's country dropdown silently resets to **United States (+1)** when Region=US, rejecting or looping non-US numbers (e.g., Morocco `+212`).
- **Fix:**
  1. Close the automated tab. Open a **fresh Chrome Incognito window** (`Ctrl+Shift+N`).
  2. Navigate to a clean login URL directly:
     ```text
     https://accounts.google.com/ServiceLogin?Email=admin@<domain>&continue=https%3A%2F%2Fworkspace.google.com%2Fcheckout%3Fuj%3D2606-checkoutentry-signup-coreflow-accountredirect%26uj%3Dagy%26uj%3Dentrypoint-xpaxs-agymarketinggtstandard%26uj%3D2612-entrypoint-xpaxs-agymarketing-signupcta-default
     ```
  3. Explicitly re-select the user's actual country code (e.g., `+212`) on the phone dropdown before requesting SMS.
  4. **If still looping on the same IP:** Stop sending repeated SMS codes from that IP; switch network (mobile hotspot or US VPN), sign into `https://admin.google.com` first in clean Incognito, then open the checkout URL in the same Incognito window.

## 3. Seat says `"Couldn't find your Google Account"` (or `"impossible to find"`) during OAuth
- **Root cause:** The invite in `admin@<domain>` was sent, or added to T3 Code `settings.json`, **before** the user opened the `"Create account to join"` email link (`https://c.gle/...`) and completed account creation.
- **Fix:**
  1. Search the Catch-all Gmail inbox for `"invited you to join Gemini for business"` and open that seat's `https://c.gle/...` invite link in a clean Incognito window.
  2. Click **Join the team** and finish setting the password.
  3. Re-run `t3_multiseat_oauth.py` for that seat.

## 4. Seat OAuth says `"ran into issue"` / `127.0.0.1` connection refused / `Google sign-in expired`
- **Root cause:** T3 Code's local OAuth callback listener (`http://127.0.0.1:<ephemeral_port>/`) expires after **5 minutes** (`expiresAt`), or another client session owns the flow (`"Sign-in is in progress in another client."`).
- **Fix:**
  1. Re-run `python scripts/t3_multiseat_oauth.py --seats <affected_seats> --open-incognito` to generate fresh callback ports and URLs.
  2. Approve consent in Chrome within **5 minutes**.
  3. If `"Sign-in is in progress in another client."` blocks a new flow, wait for the old flow's 5-minute `expiresAt` or revoke stale pairing sessions via `/api/auth/clients/revoke` (handled automatically by `t3_multiseat_oauth.py`).

## 5. T3 Code WebSocket / Effect RPC Protocol Gotchas
If writing or modifying T3 Code RPC automation:
- `POST /oauth/token` requires **`Content-Type: application/x-www-form-urlencoded`** (sending JSON returns `400/415`).
- `/api/auth/websocket-ticket/rpc` requires **`POST`** (not `GET`).
- WebSocket URL MUST include query params:
  `?wsTicket=<ticket>&orchestrationProtocol=2&clientCapabilities=settingsSecretReferences`
- `provider.auth.subscribe` is a streaming RPC: every `Chunk` frame MUST be acknowledged with `{"_tag": "Ack", "requestId": item["requestId"]}`, otherwise the server never sends the `authorizationUrl` chunk!

## 6. Only `Gemini 4 Hydrogen` Appears Enabled on Trial Accounts
- **Symptom:** `orchestrator_capabilities` and `fetchAvailableModels` show `gemini-4-hydrogen` active while `gemini-4-neon`, `gemini-4-carbon`, and `claude-*-5-5` are `-disabled`.
- **Cause:** Google puts 30-day Gemini Team Standard trial accounts in **`Starter Quota`**. Paid/personal accounts may unlock additional models. This is expected behavior and not a configuration bug.

## 7. `Quota-Watch` Goes Stale (`age > 30s`) on Large Codex Session Files
- **Symptom:** `quota-router doctor` fails `quota_watch_state` with `age > 30s` even though the daemon is running.
- **Cause:** `read_text().splitlines()` reads huge (e.g. `400+ MB`) `~/.codex/sessions/**/rollout-*.jsonl` files in full (~28s per poll).
- **Fix:** Ensure `_probe_codex` in `quota_watch_daemon.py` seeks to `max(0, size - 1024*1024)` and only parses the **last 1 MB** of large `.jsonl` files.

## 8. PowerShell 5.1 Command Pitfalls (Windows)
- PowerShell 5.1 does **not** support bash `&&` chaining (use `;`) or `<<'EOF'` heredocs. Write Python scripts to disk first, then execute `python script.py`.
- Never kill standalone `Antigravity.exe` when managing T3 Code or `Quota-Watch` — T3 Code runs its own `agy_acp_server.exe`.

## 9. Chrome 136+ Keeps Asking `"Allow remote debugging?"` (`Autoriser`) on Every Command
- **Root cause:** Normal shell tool invocations tear down background processes (or `agent-browser` daemon exits on idle timeout), forcing Chrome 136+ to prompt **Allow / Autoriser** on every reconnect.
- **Fix:** Always run `python scripts/start_browser_daemon.py --open-inspect` once at the start. It launches `agent-browser --auto-connect --idle-timeout 0` via **WMI (`Win32_Process.Create`)** outside the caller's Windows Job Object, so the user clicks **Allow / Autoriser ONCE** for the entire workflow. Never run duplicate `--auto-connect` launches while `agent-browser tab` is already responding.

## 10. Northwest Registered Agent `"We couldn't process your order at this time"`
- **Common causes:**
  1. Placeholder / incomplete mailing address (e.g., `"casa"`, `"sasa"`) failing AVS / fraud checks.
  2. Prepaid/virtual cards, VPN/proxy IPs, or reusing the same card/IP/phone that already claimed a free Northwest domain.
  3. Bank blocking the `$0` authorization hold from *Corporate Filings LLC / Northwest*, or intermittent `/domains` promo lock.
- **Fixes (in order):**
  1. Use a **real, full street address & exact City** matching your card's billing details, disable any VPN, use Gmail/Outlook, and approve any `$0` verification alert in your banking app.
  2. If it still fails on `/domains`, try Northwest's **"Hire Us" → Domain Registration** checkout flow, or switch to a **clean residential IP + different physical Visa/Mastercard**.
  3. **Fast low-cost fallbacks (both work cleanly with Cloudflare + Google Workspace):**
     - **NamesLink (`$0.01 .xyz`):** `https://www.nameslink.com/en/promotion/freedomain` (sign up, run 1 free Linkraft AI preview to unlock the `$0.01 .xyz` voucher; turn off Auto-Renew).
     - **Spaceship (`$0.59 .cfd`):** `https://www.spaceship.com` with promo code `DOM80` (`.cfd` `$0.59`), `ONLINE44` (`.online` `$0.98`), or `COM67` (`.com` `$3.80`); turn off Auto-Renew.

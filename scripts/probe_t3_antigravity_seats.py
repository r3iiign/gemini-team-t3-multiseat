#!/usr/bin/env python3
"""Read-only verification probe for all Antigravity seats configured in T3 Code.

Checks acp_token.json presence, refreshes OAuth access token in memory (never prints
secrets), resolves the Google Workspace email, and queries fetchAvailableModels for
live remaining quota fraction and reset time.
"""

import argparse
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request

AG_UA = "antigravity/hub/2.24.0 (aidev_client; os_type=win32; arch=x64)"
AG_MODELS_URL = "https://cloudcode-pa.googleapis.com/v1internal:fetchAvailableModels"


def discover_instances(base_dir: pathlib.Path) -> list[str]:
    settings_path = base_dir / "userdata" / "settings.json"
    if not settings_path.exists():
        return ["antigravity"]
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    instances = settings.get("providerInstances") or {}
    found = [k for k, v in instances.items() if isinstance(v, dict) and v.get("driver") == "antigravity"]
    return found or ["antigravity"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify T3 Code Antigravity seats (emails & quota).")
    parser.add_argument("--base-dir", default=str(pathlib.Path.home() / ".t3"), help="T3 Code base directory")
    parser.add_argument("--instances", default="", help="Optional comma-separated instance IDs (default: auto-discover from settings.json)")
    args = parser.parse_args()

    base_dir = pathlib.Path(args.base_dir)
    inst_ids = [s.strip() for s in args.instances.split(",") if s.strip()] if args.instances else discover_instances(base_dir)

    ok_count = 0
    for inst_id in inst_ids:
        h = hashlib.sha256(inst_id.encode("utf-8")).hexdigest()
        tok_path = base_dir / "userdata" / "providers" / "antigravity" / h / "antigravity-acp" / "acp_token.json"
        if not tok_path.exists():
            print(f"[MISSING] {inst_id} ({h[:12]}) -> no acp_token.json")
            continue

        try:
            t = json.loads(tok_path.read_text(encoding="utf-8"))
            form = urllib.parse.urlencode(
                {
                    "client_id": t["client_id"],
                    "client_secret": t["client_secret"],
                    "refresh_token": t["refresh_token"],
                    "grant_type": "refresh_token",
                }
            ).encode("utf-8")
            with urllib.request.urlopen(urllib.request.Request(t["token_uri"], data=form), timeout=10) as r:
                tok = json.loads(r.read())["access_token"]
            with urllib.request.urlopen(
                urllib.request.Request(
                    "https://www.googleapis.com/oauth2/v2/userinfo",
                    headers={"Authorization": f"Bearer {tok}"},
                ),
                timeout=10,
            ) as r:
                email = json.loads(r.read()).get("email")

            proj = t.get("project_id") or "aicode-consumers"
            req = urllib.request.Request(
                AG_MODELS_URL,
                data=json.dumps({"project": proj}).encode("utf-8"),
                headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": AG_UA},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as r:
                resp = json.loads(r.read())
            models = resp.get("models") or {}
            enabled_models = sorted(k for k, v in models.items() if not k.endswith("-disabled") and (v.get("quotaInfo") or {}).get("remainingFraction") is not None)
            g4h = models.get("gemini-4-hydrogen-medium") or models.get("gemini-4-hydrogen-high") or {}
            qi = g4h.get("quotaInfo") or {}
            print(
                f"[OK] {inst_id} | {email} | proj={proj} | enabled_models={len(enabled_models)} "
                f"| g4h_rem={qi.get('remainingFraction')} | reset={qi.get('resetTime')}"
            )
            ok_count += 1
        except Exception as exc:
            print(f"[ERR] {inst_id}: {exc}")

    print(f"\nVerified {ok_count}/{len(inst_ids)} Antigravity seat(s).")


if __name__ == "__main__":
    main()

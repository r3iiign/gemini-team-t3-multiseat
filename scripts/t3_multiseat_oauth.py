#!/usr/bin/env python3
"""Create Antigravity provider instances in T3 Code and capture OAuth URLs.

Handles T3 Code's exact pairing + Effect RPC protocol:
1. Auto-discovers t3 executable under <base-dir>/runtime/versions/.
2. Mints bootstrap pairing token via `t3 pair`.
3. Exchanges token via application/x-www-form-urlencoded POST /oauth/token.
4. Requests WS ticket via POST /api/auth/websocket-ticket/rpc.
5. Connects with orchestrationProtocol=2 & clientCapabilities=settingsSecretReferences.
6. Upserts missing providerInstances via server.updateSettings.
7. Subscribes with Effect RPC Ack frames, triggers provider.auth.start, and collects URLs.
"""

import argparse
import asyncio
import hashlib
import json
import os
import pathlib
import platform
import re
import subprocess
import sys
import urllib.parse
import urllib.request

try:
    import websockets
except ImportError:
    print("Missing dependency: pip install websockets", file=sys.stderr)
    sys.exit(2)


CLIENT_LABEL = "MultiSeatSetup"


def find_t3_exe(base_dir: pathlib.Path, explicit: str | None = None) -> pathlib.Path:
    if explicit:
        p = pathlib.Path(explicit)
        if p.exists():
            return p
        raise FileNotFoundError(f"Specified --t3-exe not found: {p}")

    versions_dir = base_dir / "runtime" / "versions"
    exe_name = "t3.exe" if platform.system() == "Windows" else "t3"
    candidates = sorted(versions_dir.glob(f"*/{exe_name}"), reverse=True)
    if not candidates:
        raise FileNotFoundError(f"No {exe_name} found under {versions_dir}")
    return candidates[0]


def acp_token_path(base_dir: pathlib.Path, instance_id: str) -> pathlib.Path:
    h = hashlib.sha256(instance_id.encode("utf-8")).hexdigest()
    return base_dir / "userdata" / "providers" / "antigravity" / h / "antigravity-acp" / "acp_token.json"


def mint_pairing_token(t3_exe: pathlib.Path, base_dir: pathlib.Path) -> str:
    out = subprocess.check_output(
        [str(t3_exe), "pair", "--base-dir", str(base_dir), "--label", CLIENT_LABEL, "--ttl", "6m"],
        text=True,
        stderr=subprocess.STDOUT,
    )
    m = re.search(r"Token:\s*([A-Z0-9]+)", out)
    if not m:
        raise RuntimeError(f"Could not parse pairing token from `t3 pair`:\n{out}")
    return m.group(1)


def http_form(url: str, form_data: dict) -> dict:
    body = urllib.parse.urlencode(form_data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_json(url: str, method: str = "GET", payload: dict | None = None, headers: dict | None = None) -> dict:
    hdrs = {"Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        hdrs["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_chrome_exe() -> str | None:
    if platform.system() == "Windows":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]
        return next((p for p in candidates if os.path.exists(p)), None)
    if platform.system() == "Darwin":
        p = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        return p if os.path.exists(p) else None
    for name in ("google-chrome", "chromium", "chromium-browser"):
        for directory in os.environ.get("PATH", "").split(os.pathsep):
            cand = pathlib.Path(directory) / name
            if cand.exists():
                return str(cand)
    return None


def open_incognito_tabs(urls: list[str]) -> None:
    if not urls:
        return
    chrome = find_chrome_exe()
    if not chrome:
        print("Chrome not found; open these URLs manually in Chrome Incognito:")
        for u in urls:
            print(" ", u)
        return

    if platform.system() == "Windows":
        args_str = " ".join([f'"{chrome}"', "--incognito"] + [f'"{u}"' for u in urls])
        ps = (
            "$res = Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
            f"-Arguments @{{ CommandLine = '{args_str.replace(chr(39), chr(39)*2)}' }}; "
            'Write-Output ("Chrome Incognito launched PID=" + $res.ProcessId + " ReturnValue=" + $res.ReturnValue)'
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, check=True)
        print(res.stdout.strip())
    else:
        subprocess.Popen([chrome, "--incognito", *urls], start_new_session=True)
        print(f"Chrome Incognito launched with {len(urls)} tab(s).")


async def run_flow(
    base_dir: pathlib.Path,
    http_base: str,
    t3_exe: pathlib.Path,
    seats: list[tuple[str, str]],
    force: bool,
    out_path: pathlib.Path,
    open_incognito: bool,
) -> None:
    settings_path = base_dir / "userdata" / "settings.json"
    settings = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    existing_instances = settings.get("providerInstances") or {}

    target_seats: list[tuple[str, str]] = []
    for inst_id, disp in seats:
        if not force and acp_token_path(base_dir, inst_id).exists():
            print(f"[SKIP] {inst_id} already has acp_token.json (use --force to re-auth)")
            continue
        target_seats.append((inst_id, disp))

    if not target_seats:
        print("All requested seats already have acp_token.json.")
        return

    token = mint_pairing_token(t3_exe, base_dir)
    tok_resp = http_form(
        f"{http_base}/oauth/token",
        {
            "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
            "subject_token": token,
            "subject_token_type": "urn:t3:params:oauth:token-type:environment-bootstrap",
            "requested_token_type": "urn:ietf:params:oauth:token-type:access_token",
            "client_label": CLIENT_LABEL,
            "client_device_type": "desktop",
            "client_os": platform.system(),
        },
    )
    access_token = tok_resp["access_token"]
    ticket_resp = http_json(
        f"{http_base}/api/auth/websocket-ticket/rpc",
        method="POST",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    ws_ticket = ticket_resp["ticket"]
    ws_base = http_base.replace("https://", "wss://").replace("http://", "ws://")
    ws_url = (
        f"{ws_base}/ws?wsTicket={ws_ticket}"
        "&orchestrationProtocol=2&clientCapabilities=settingsSecretReferences"
    )

    urls: dict[str, str] = {}
    started: set[str] = set()
    revoked_checked = False

    async with websockets.connect(ws_url) as ws:
        req_num = 1

        async def send_rpc(tag: str, payload: dict) -> str:
            nonlocal req_num
            rid = str(req_num)
            req_num += 1
            await ws.send(
                json.dumps(
                    {
                        "_tag": "Request",
                        "id": rid,
                        "tag": tag,
                        "payload": payload,
                        "headers": [],
                    }
                )
            )
            return rid

        upsert_ids: dict[str, str] = {}
        for inst_id, disp in target_seats:
            if inst_id not in existing_instances:
                rid = await send_rpc(
                    "server.updateSettings",
                    {
                        "patch": {},
                        "providerInstanceMutation": {
                            "operation": "upsert",
                            "instanceId": inst_id,
                            "instance": {
                                "driver": "antigravity",
                                "displayName": disp,
                                "enabled": True,
                            },
                        },
                    },
                )
                upsert_ids[rid] = inst_id
                print(f"[CREATE] requested instance {inst_id} ({disp})")
            else:
                print(f"[EXISTS] instance {inst_id}")

        # Drain upsert Exit frames before subscribing auth
        pending = set(upsert_ids)
        while pending:
            raw = await asyncio.wait_for(ws.recv(), timeout=15)
            msg = json.loads(raw)
            items = msg if isinstance(msg, list) else [msg]
            for item in items:
                if not isinstance(item, dict):
                    continue
                if item.get("_tag") == "Exit" and str(item.get("requestId")) in pending:
                    rid = str(item.get("requestId"))
                    pending.remove(rid)
                    ex = item.get("exit") or {}
                    if ex.get("_tag") != "Success":
                        raise RuntimeError(f"Failed creating {upsert_ids[rid]}: {json.dumps(ex)}")

        await send_rpc("subscribeAuthAccess", {})
        for inst_id, _ in target_seats:
            await send_rpc("provider.auth.subscribe", {"instanceId": inst_id})

        deadline = asyncio.get_event_loop().time() + 240.0
        while len(urls) < len(target_seats):
            rem = deadline - asyncio.get_event_loop().time()
            if rem <= 0:
                break
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=rem)
            except asyncio.TimeoutError:
                break
            msg = json.loads(raw)
            items = msg if isinstance(msg, list) else [msg]
            for item in items:
                if not isinstance(item, dict):
                    continue
                tag = item.get("_tag")
                if tag == "Chunk":
                    await ws.send(json.dumps({"_tag": "Ack", "requestId": item["requestId"]}))
                    for v in item.get("values") or []:
                        if isinstance(v, dict) and v.get("type") == "snapshot" and not revoked_checked:
                            revoked_checked = True
                            sessions = (v.get("payload") or {}).get("clientSessions") or []
                            for sess in sessions:
                                label = (sess.get("client") or {}).get("label")
                                if label == CLIENT_LABEL and not sess.get("current"):
                                    sid = sess.get("sessionId")
                                    try:
                                        http_json(
                                            f"{http_base}/api/auth/clients/revoke",
                                            method="POST",
                                            payload={"sessionId": sid},
                                            headers={"Authorization": f"Bearer {access_token}"},
                                        )
                                        print(f"[CLEANUP] revoked stale {CLIENT_LABEL} session {sid}")
                                    except Exception:
                                        pass
                            continue
                        inst = v.get("instanceId") if isinstance(v, dict) else None
                        if not inst:
                            continue
                        auth_url = v.get("authorizationUrl")
                        phase = v.get("phase")
                        m = v.get("message") or ""
                        print(f"[{inst}] phase={phase} has_url={bool(auth_url)} msg={m}")
                        if auth_url:
                            urls[inst] = auth_url
                        elif phase in ("idle", "failed", "cancelled") and inst not in started:
                            started.add(inst)
                            await send_rpc("provider.auth.start", {"instanceId": inst})
                elif tag == "Exit":
                    ex = item.get("exit") or {}
                    val = ex.get("value") or {}
                    if ex.get("_tag") == "Failure":
                        print("RPC failure:", json.dumps(ex))
                    elif isinstance(val, dict) and val.get("authorizationUrl"):
                        urls[val["instanceId"]] = val["authorizationUrl"]

    ordered = {inst_id: urls[inst_id] for inst_id, _ in target_seats if inst_id in urls}
    out_path.write_text(json.dumps(ordered, indent=2), encoding="utf-8")
    print(f"\nCollected {len(ordered)}/{len(target_seats)} OAuth URLs -> {out_path}")
    for inst_id, u in ordered.items():
        m = re.search(r"redirect_uri=http%3A%2F%2F127\.0\.0\.1%3A(\d+)", u)
        port = m.group(1) if m else "?"
        print(f"  {inst_id} (callback port {port})")

    if open_incognito and ordered:
        open_incognito_tabs(list(ordered.values()))


def parse_seats(raw_seats: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for item in raw_seats.split(","):
        s = item.strip()
        if not s:
            continue
        if s.startswith("antigravity"):
            short = s.replace("antigravity_antigravity_", "").replace("antigravity_", "")
            out.append((s, f"Antigravity ({short})"))
        else:
            out.append((f"antigravity_antigravity_{s}", f"Antigravity ({s})"))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Create T3 Code Antigravity seats and open Google OAuth tabs.")
    parser.add_argument("--seats", default="admin,seat2,seat3,seat4,seat5", help="Comma-separated seat labels or full instanceIds")
    parser.add_argument("--base-dir", default=str(pathlib.Path.home() / ".t3"), help="T3 Code base directory (default: ~/.t3)")
    parser.add_argument("--http-base", default="http://127.0.0.1:3773", help="T3 Code server base URL")
    parser.add_argument("--t3-exe", default=None, help="Explicit path to t3.exe / t3 binary")
    parser.add_argument("--out", default="seat_oauth_urls.json", help="Output JSON file for OAuth URLs")
    parser.add_argument("--open-incognito", action="store_true", help="Launch Chrome Incognito with collected URLs")
    parser.add_argument("--force", action="store_true", help="Start OAuth even if acp_token.json already exists")
    args = parser.parse_args()

    base_dir = pathlib.Path(args.base_dir)
    t3_exe = find_t3_exe(base_dir, args.t3_exe)
    seats = parse_seats(args.seats)
    if not seats:
        raise SystemExit("No seats specified.")

    asyncio.run(
        run_flow(
            base_dir=base_dir,
            http_base=args.http_base.rstrip("/"),
            t3_exe=t3_exe,
            seats=seats,
            force=args.force,
            out_path=pathlib.Path(args.out),
            open_incognito=args.open_incognito,
        )
    )


if __name__ == "__main__":
    main()

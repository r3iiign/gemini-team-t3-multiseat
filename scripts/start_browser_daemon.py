#!/usr/bin/env python3
"""
Launch or verify a persistent `agent-browser` daemon attached to the user's real Chrome.

Why this exists:
  On Windows, normal shell tool commands tear down child processes or allow the
  daemon to idle out. Every time `agent-browser` reconnects to Chrome 136+,
  Chrome displays the "Allow remote debugging?" ("Autoriser") popup again.

  Launching `agent-browser --auto-connect --idle-timeout 0` via WMI
  (`Win32_Process.Create`) keeps the daemon alive outside the caller's job
  object so the user clicks "Allow / Autoriser" ONCE for the entire session.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def run_cmd(cmd: list[str], timeout: int = 10) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except Exception as exc:
        return 1, "", str(exc)


def find_agent_browser() -> str | None:
    return shutil.which("agent-browser") or shutil.which("agent-browser.cmd")


def find_chrome() -> str | None:
    candidates = [
        Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LocalAppData", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    for p in candidates:
        if p.exists():
            return str(p)
    return shutil.which("chrome") or shutil.which("google-chrome")


def is_daemon_connected(ab_bin: str) -> tuple[bool, str]:
    import json

    rc, out, _ = run_cmd([ab_bin, "session", "list", "--json"], timeout=4)
    if rc != 0 or not out:
        return False, ""
    try:
        data = json.loads(out)
        sessions = data.get("data", {}).get("sessions", [])
    except Exception:
        return False, ""

    names = [s.get("name") if isinstance(s, dict) else str(s) for s in sessions]
    if "default" not in names:
        return False, ""

    rc2, tabs, err2 = run_cmd([ab_bin, "tab"], timeout=4)
    if rc2 == 0 and tabs:
        return True, tabs
    return False, err2 or tabs


def chrome_is_running() -> bool:
    if os.name != "nt":
        rc, out, _ = run_cmd(["pgrep", "-f", "chrome"])
        return rc == 0 and bool(out)
    rc, out, _ = run_cmd(["tasklist", "/FI", "IMAGENAME eq chrome.exe", "/NH"])
    return rc == 0 and "chrome.exe" in out.lower()


def has_devtools_active_port() -> bool:
    if os.name != "nt":
        return False
    user_data = Path(os.environ.get("LocalAppData", "")) / "Google/Chrome/User Data"
    if not user_data.exists():
        return False
    if (user_data / "DevToolsActivePort").exists():
        return True
    for child in user_data.iterdir():
        if child.is_dir() and (child / "DevToolsActivePort").exists():
            return True
    return False


def launch_wmi_persistent_daemon(ab_bin: str, log_path: Path) -> tuple[bool, str]:
    import base64

    ps_inner = (
        f"for($i=0;$i -lt 8;$i++){{ "
        f"& '{ab_bin}' --auto-connect --idle-timeout 0 tab *>&1 | "
        f"Out-File -FilePath '{log_path}' -Encoding utf8; "
        f"if($LASTEXITCODE -eq 0){{ break }}; "
        f"Start-Sleep -Seconds 2 "
        f"}}"
    )
    encoded = base64.b64encode(ps_inner.encode("utf-16le")).decode("ascii")
    wrapper = (
        f"$cmd = 'powershell.exe -NoProfile -WindowStyle Hidden -EncodedCommand {encoded}'; "
        "$res = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd }; "
        "Write-Output \"PID=$($res.ProcessId) RETURN=$($res.ReturnValue)\""
    )
    rc, out, err = run_cmd(
        ["powershell.exe", "-NoProfile", "-Command", wrapper],
        timeout=10,
    )
    ok = rc == 0 and "RETURN=0" in out
    return ok, out or err


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--open-inspect",
        action="store_true",
        help="Open chrome://inspect/#remote-debugging in Chrome if remote debugging is not active yet.",
    )
    parser.add_argument(
        "--wait-seconds",
        type=int,
        default=4,
        help="Seconds to wait for immediate daemon connection before reporting WAITING_ALLOW (default: 4).",
    )
    args = parser.parse_args()

    ab_bin = find_agent_browser()
    if not ab_bin:
        print("STATUS=MISSING_AGENT_BROWSER")
        print("HINT=Install with: npm install -g agent-browser")
        return 2

    # 1. Reuse existing live daemon so Chrome never re-prompts Allow
    connected, tabs = is_daemon_connected(ab_bin)
    if connected:
        print("STATUS=ALREADY_CONNECTED")
        print(tabs)
        return 0

    chrome_bin = find_chrome()
    if not chrome_is_running():
        if not chrome_bin:
            print("STATUS=MISSING_CHROME")
            return 3
        subprocess.Popen([chrome_bin, "chrome://inspect/#remote-debugging"])
        time.sleep(2)
        print("ACTION=OPENED_CHROME_INSPECT")
    elif args.open_inspect and not has_devtools_active_port():
        if chrome_bin:
            subprocess.Popen([chrome_bin, "chrome://inspect/#remote-debugging"])
            time.sleep(1)
            print("ACTION=OPENED_CHROME_INSPECT")

    log_path = Path(tempfile.gettempdir()) / "ab-persist.log"
    if os.name == "nt":
        ok, detail = launch_wmi_persistent_daemon(ab_bin, log_path)
        if not ok:
            print(f"STATUS=DAEMON_LAUNCH_FAILED detail={detail}")
            return 1
        print(f"DAEMON_HELPER={detail} LOG={log_path}")
    else:
        subprocess.Popen(
            [ab_bin, "--auto-connect", "--idle-timeout", "0", "tab"],
            start_new_session=True,
            stdout=open(log_path, "w", encoding="utf-8"),
            stderr=subprocess.STDOUT,
        )

    deadline = time.time() + max(1, args.wait_seconds)
    while time.time() < deadline:
        time.sleep(1)
        connected, tabs = is_daemon_connected(ab_bin)
        if connected:
            print("STATUS=CONNECTED")
            print(tabs)
            return 0

    print("STATUS=WAITING_ALLOW")
    print("ACTION_REQUIRED=User must click Allow/Autoriser ONCE in Chrome (or enable Remote Debugging on chrome://inspect/#remote-debugging).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

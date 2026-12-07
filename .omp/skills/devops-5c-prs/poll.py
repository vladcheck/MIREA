#!/usr/bin/env python3
"""poll.py — poll a URL (GH Actions run page or plain HTTP) until a condition holds.

Usage:
  python3 poll.py <url> [--every N] [--timeout SEC] [--conclusion C]
                  [--expect-status CODE] [--expect-text REGEX] [--quiet]

Exit codes: 0 = condition met; 2 = timeout; 3 = usage/transport/setup error; 130 = SIGINT.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

GH_RUN_RE = re.compile(r"(?:repos/)?([^/]+)/([^/]+)/actions/runs/(\d+)")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def progress(msg, quiet):
    if not quiet:
        print(msg, file=sys.stderr, flush=True)


def gh_run_poll(url, conclusion, every, deadline, quiet):
    m = GH_RUN_RE.search(url)
    owner, repo, run_id = m.group(1), m.group(2), m.group(3)
    gh = shutil.which("gh")
    if not gh:
        print("poll.py: gh not found in PATH", file=sys.stderr)
        return 3

    def api(path):
        cmd = [gh, "api", f"repos/{owner}/{repo}/actions/runs/{run_id}{path}",
               "--jq", path == "" and "{status:.status, conclusion:.conclusion}"
               or '[.jobs[]|{name,conclusion}]']
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or f"gh api failed (rc={res.returncode})")
        return json.loads(res.stdout)

    start = time.time()
    while True:
        t = int(time.time() - start)
        try:
            data = api("")
            status = data.get("status")
            concl = data.get("conclusion")
            progress(f"t={t}s status={status} conclusion={concl}", quiet)
            if status == "completed" and concl == conclusion:
                try:
                    jobs = api("/jobs")
                    jsum = " ".join(f"{j['name']}={j['conclusion']}" for j in jobs)
                except Exception:
                    jsum = ""
                line = f"RUN DONE status=completed conclusion={conclusion} url={url}"
                if jsum:
                    line += f" jobs=[{jsum}]"
                print(line)
                return 0
        except Exception as e:
            progress(f"t={t}s error={e}", quiet)
            last_err = str(e)
        if time.time() >= deadline:
            print(f"TIMEOUT conclusion!={conclusion} url={url}", file=sys.stderr)
            return 2
        time.sleep(every)


def http_poll(url, expect_status, expect_text, every, deadline, quiet):
    pat = re.compile(expect_text) if expect_text else None
    dns_fail = 0
    while True:
        t = int(time.time())
        code = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as resp:
                code = resp.status
                body = resp.read(1 << 22).decode("utf-8", "replace")
            progress(f"t={t}s http={code}", quiet)
            ok = (expect_status is None and 200 <= code < 400) or code == expect_status
            if ok and (pat is None or pat.search(body)):
                print(f"HTTP OK code={code} url={url}" + (f" match={expect_text}" if pat else ""))
                return 0
            dns_fail = 0
        except urllib.error.HTTPError as e:
            progress(f"t={t}s http={e.code}", quiet)
            dns_fail = 0
        except Exception as e:
            progress(f"t={t}s error={e}", quiet)
            if isinstance(e, (urllib.error.URLError,)) and isinstance(getattr(e, "reason", None), Exception):
                dns_fail += 1
        if time.time() >= deadline:
            print(f"TIMEOUT url={url}" + (f" last_http={code}" if code else ""), file=sys.stderr)
            return 2
        time.sleep(every)


def main():
    ap = argparse.ArgumentParser(add_help=True, description="Poll a URL until a condition holds.")

    class _Parser(argparse.ArgumentParser):
        def error(self, message):  # usage errors -> exit 3
            self.print_usage(sys.stderr)
            print(f"poll.py: error: {message}", file=sys.stderr)
            sys.exit(3)
    ap = _Parser(description="Poll a URL until a condition holds.")
    ap.add_argument("url", help="URL to poll (GH Actions run page/API or plain HTTP)")
    ap.add_argument("--every", type=int, default=10)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--conclusion", default="success")
    ap.add_argument("--expect-status", type=int, default=None)
    ap.add_argument("--expect-text", default=None)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    if args.every < 1 or args.timeout < 1:
        ap.error("--every and --timeout must be >= 1")
    deadline = time.time() + args.timeout
    try:
        if GH_RUN_RE.search(args.url):
            return gh_run_poll(args.url, args.conclusion, args.every, deadline, args.quiet)
        return http_poll(args.url, args.expect_status, args.expect_text, args.every, deadline, args.quiet)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

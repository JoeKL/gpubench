#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run every Metal suite case once at depth 1 with --verify.

Fails when a case crashes, fails to build its shaders, or reports a failed
output check. A case the runner's GPU cannot run may skip."""
import json
import subprocess
import sys

exe = sys.argv[1]
tests = subprocess.run([exe, "--list"], capture_output=True, text=True, check=True).stdout.split()
probe = subprocess.run([exe, "--test", tests[0], "--verify", "--depths", "1", "--runs", "1", "--run-ms", "1"],
                       capture_output=True, text=True, timeout=600)
verify = ["--verify"] if "unknown argument --verify" not in probe.stderr else []
if not verify:
    print("this executor has no --verify; running without output checks")
bad = []
for test in tests:
    cmd = [exe, "--test", test, *verify, "--depths", "1", "--runs", "1", "--run-ms", "500", "--warmup-ms", "100"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    rows = []
    for line in p.stdout.splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass
    for r in rows:
        check = r.get("check") or {}
        print(f"{test} {r.get('params')} {r.get('status')} check={check} {r.get('reason', '')}")
        if check.get("valid") is False:
            bad.append(f"{test}: output check failed")
        elif r.get("status") == "fail":
            print("  " + json.dumps(r)[:1500])
            bad.append(f"{test}: {r.get('reason', 'failed')}")
    if p.returncode != 0 and not rows:
        bad.append(f"{test}: exit {p.returncode}")
    if p.returncode != 0 or not rows or any(r.get("status") == "fail" for r in rows):
        print("  " + p.stderr[-1500:].replace("\n", "\n  "))
print(f"{len(tests)} cases")
if bad:
    print("FAILED:\n  " + "\n  ".join(bad))
    sys.exit(1)

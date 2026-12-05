#!/usr/bin/env python3
"""Project a gpubench record into the public dashboard feed."""

import argparse
import csv
import hashlib
from itertools import groupby
import json
import math
import os
import re
import shlex
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

FEED = Path(__file__).parent / "site/data/benchmarks.json"
APIS = {"vulkan", "metal", "gl-native", "gl-zink", "d3d11", "d3d12"}
METRIC_FIELDS = ("unit", "better", "median", "p5", "p95", "n")


def verification(row):
    check = row.get("check")
    if isinstance(check, dict):
        if check.get("exempt") is True:
            return "exempt"
        if check.get("valid") is False:
            return "failed"
        if check.get("valid") is True and re.fullmatch(r"[0-9a-fA-F]{8}", str(check.get("crc"))):
            return "verified"
    return "unchecked"


def project_row(row, line):
    if row["schema"] != "gpubench-result/1":
        raise ValueError(f"unsupported result schema on line {line}")
    if not isinstance(row["params"], dict) or type(row["depth"]) is not int:
        raise ValueError(f"invalid configuration on line {line}")
    if row["status"] not in ("ok", "skip", "fail"):
        raise ValueError(f"invalid status on line {line}")
    result = {key: row[key] for key in ("lane", "test", "params", "mode", "depth", "status")}
    result["verification"] = verification(row)
    for field in ("tag", "stamps"):
        if row.get(field):
            if not isinstance(row[field], str):
                raise ValueError(f"invalid {field} on line {line}")
            result[field] = row[field]
    if row["status"] == "skip" and str(row.get("reason", "")).startswith(("device lacks ", "Metal has no ")):
        result["unsupported"] = True
    if row["status"] == "fail":
        exit_code = re.fullmatch(r"executor exited with code ([0-9]+); see log.txt", str(row.get("error", "")))
        if exit_code:
            result["exitCode"] = int(exit_code[1])
    if row["status"] == "ok":
        metrics = {}
        for key, value in row["metrics"].items():
            # Historical Metal records include a string describing synchronization.
            if not isinstance(value, dict):
                continue
            if value["better"] not in ("lower", "higher") or any(
                type(value[field]) not in (float, int) or not math.isfinite(value[field])
                for field in ("median", "p5", "p95", "n")
            ):
                raise ValueError(f"invalid metric {key} on line {line}")
            metrics[key] = {field: value[field] for field in METRIC_FIELDS}
        result["primary"] = row["primary"]
        result["metrics"] = metrics
        if row["primary"] not in metrics:
            raise ValueError(f"missing primary metric on line {line}")
    return {**result, "line": line}


def restore_failed_depths(rows, sidecar):
    fields = ("time", "chunk", "lane", "test", "params")
    reader = csv.DictReader(sidecar.decode().splitlines(), delimiter="\t")
    if reader.fieldnames != [*fields, "planned_depth", "status", "reason"]:
        raise ValueError("invalid failure-depth sidecar header")
    groups = [(identity, list(cases)) for identity, cases in
              groupby(reader, lambda case: tuple(case[field] for field in fields))]
    collapsed = [row for row in rows if row["status"] == "fail" and row["depth"] == 0
                 and not row["params"] and "exitCode" in row]
    if not groups or len(groups) != len(collapsed):
        raise ValueError("failure-depth sidecar does not cover the collapsed failures")

    identities = {(row["lane"], row["test"], tuple(sorted(row["params"].items())), row["mode"], row["depth"])
                  for row in rows if row not in collapsed}
    replacements = {}
    for (_, _, lane, test, parameters), cases in groups:
        # The D3D executors serialize explicit parameter values as strings.
        pairs = [param.split("=", 1) for param in parameters.split(",")] if parameters else []
        params = dict(pairs)
        if len(params) != len(pairs) or any(not key or not value for key, value in params.items()):
            raise ValueError("invalid failure-depth parameters")
        original = next((row for row in collapsed
                         if (row["lane"], row["test"]) == (lane, test) and row["line"] not in replacements), None)
        if original is None:
            raise ValueError("failure-depth sidecar does not match the result rows")
        expanded = []
        for case in cases:
            depth = int(case["planned_depth"])
            key = (lane, test, tuple(sorted(params.items())), original["mode"], depth)
            if (depth < 1 or key in identities or case["status"] != "fail"
                    or case["reason"] != f"executor exited {original['exitCode']} before a result"):
                raise ValueError("invalid or duplicate failure-depth configuration")
            identities.add(key)
            expanded.append({**original, "params": params, "depth": depth})
        replacements[original["line"]] = expanded
    return [entry for row in rows for entry in replacements.get(row["line"], [row])]


def restore_rt_settings(rows, plan):
    expected = []
    for line in plan.decode().splitlines():
        tokens = shlex.split(line, comments=True)
        if not tokens:
            continue
        _, lane, test, *options = tokens
        if lane != "rt":
            raise ValueError("RT plan contains a non-RT invocation")
        flags = {option[2:]: value for option, value in zip(options, options[1:])
                 if option in ("--mode", "--depths", "--tag", "--stamps")}
        depths = flags.get("depths", "2" if test == "rt.scene" else "1")
        expected.extend((test, flags.get("mode", "queue"), int(depth), flags) for depth in depths.split(","))
    ray_rows = [row for row in rows if row["lane"] == "rt"]
    if not ray_rows or len(ray_rows) != len(expected):
        raise ValueError("RT plan and result row counts differ")
    for row, (test, mode, depth, flags) in zip(ray_rows, expected):
        if (row["test"], row["mode"], row["depth"]) != (test, mode, depth):
            raise ValueError(f"RT plan disagrees with source row {row['line']}")
        for setting in ("tag", "stamps"):
            if row.get(setting) and row[setting] != flags.get(setting):
                raise ValueError(f"RT plan has a different {setting} at source row {row['line']}")
            if setting in flags:
                row[setting] = flags[setting]


def import_run(args):
    meta = json.loads((args.record / "meta.json").read_text())
    if meta["schema"] != "gpubench-record/1":
        raise ValueError("unsupported record schema")
    driver = meta.get("driver") or {}
    api = args.api or driver.get("api")
    if api not in APIS:
        raise ValueError("specify --api for records without a supported executor identity")
    os_name = meta["os"]
    if os_name != ("macos" if api == "metal" else "linux"):
        raise ValueError(f"{api} records cannot use OS {os_name}")
    device = meta["device"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", device):
        raise ValueError("invalid device slug")
    date = datetime.fromisoformat(meta["date_utc"])
    if date.tzinfo is None:
        raise ValueError("date_utc must include a timezone")
    date = date.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if args.source:
        source = urlsplit(args.source)
        if source.scheme != "https" or not source.netloc or source.username or source.password:
            raise ValueError("record source must be a public HTTPS URL")
    results = (args.record / "results.jsonl").read_bytes()
    rows = [project_row(json.loads(raw), line) for line, raw in enumerate(results.splitlines(), 1) if raw.strip()]
    if not rows:
        raise ValueError("record has no results")
    failure_depths = None
    if args.failed_depths:
        if api not in ("d3d11", "d3d12"):
            raise ValueError("failure-depth sidecar currently supports Direct3D records")
        failure_depths = args.failed_depths.read_bytes()
        rows = restore_failed_depths(rows, failure_depths)
    rt_plan = None
    if args.rt_plan:
        rt_plan = args.rt_plan.read_bytes()
        restore_rt_settings(rows, rt_plan)
    mesa = driver.get("mesa_sha") or meta.get("mesa_sha")
    if not mesa and os_name == "linux":
        commit = re.search(r"\bgit-([a-f0-9]{7,40})\b", (driver.get("driver_info") or "") + " " + (driver.get("version") or ""))
        mesa = commit[1] if commit else None
    suite = meta.get("suite_sha")
    if suite == "unknown":
        suite = None
    return {
        "id": f"{device}/{api}/{date}",
        "device": device,
        "api": api,
        "hardware": (meta.get("gpu") or {}).get("name"),
        "date": date,
        "osVersion": meta.get("os_version"),
        "build": meta.get("os_build") if os_name == "macos" else meta.get("kernel"),
        "mesa": mesa,
        "suite": suite,
        "sha256": hashlib.sha256(results).hexdigest(),
        "source": args.source,
        "note": args.note,
        **({"comparisonIssue": args.comparison_issue} if args.comparison_issue else {}),
        **({"selectableOnly": True} if getattr(args, "selectable_only", False) else {}),
        **({"failureDepthsSha256": hashlib.sha256(failure_depths).hexdigest()} if failure_depths else {}),
        **({"rtPlanSha256": hashlib.sha256(rt_plan).hexdigest()} if rt_plan else {}),
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="directory containing meta.json and results.jsonl")
    parser.add_argument("--api", choices=sorted(APIS), help="identify the OpenGL path or override missing API metadata")
    parser.add_argument("--source", help="public HTTPS link to the record or measurement receipt")
    parser.add_argument("--note", help="public note describing the run or coverage")
    parser.add_argument("--comparison-issue", help="public reason to keep this run out of comparisons")
    parser.add_argument("--selectable-only", action="store_true", help="keep this run in the inspector only")
    parser.add_argument("--failed-depths", type=Path, help="verified TSV mapping legacy Direct3D failures to planned cases")
    parser.add_argument("--rt-plan", type=Path, help="complete captured RT plan in execution order for recovering omitted tags")
    args = parser.parse_args()
    try:
        run = import_run(args)
        feed = json.loads(FEED.read_text()) if FEED.exists() else {"schema": 1, "runs": []}
        runs = {item["id"]: item for item in feed["runs"]}
        previous = runs.get(run["id"], {})
        if previous.get("sha256") == run["sha256"]:
            for field, flag in (("failureDepthsSha256", "--failed-depths"), ("rtPlanSha256", "--rt-plan")):
                if previous.get(field) and not run.get(field):
                    raise ValueError(f"reimport requires the original {flag} evidence")
        runs[run["id"]] = run
        feed["runs"] = sorted(runs.values(), key=lambda item: (item["device"], item["api"], item["date"]))
        FEED.parent.mkdir(parents=True, exist_ok=True)
        # One line per run keeps each record intact and the public payload compact.
        entries = ",\n".join(json.dumps(item, separators=(",", ":"), allow_nan=False) for item in feed["runs"])
        with tempfile.NamedTemporaryFile("w", dir=FEED.parent, delete=False) as out:
            os.fchmod(out.fileno(), 0o644)
            out.write('{"schema":1,"runs":[\n' + entries + "\n]}\n")
        os.replace(out.name, FEED)
        print(f"{run['id']}: {len(run['rows'])} rows")
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

"""suite/plan-metal-refs.txt gives the Direct3D and OpenGL default plans their Metal cases.

A Metal result pairs with a Linux result only when both have the same case identity:
lane, test, parameters, mode, tag, stamps and depth. These tests keep the Metal plan
equal to the Direct3D and OpenGL plan cases the standard plan does not already record,
minus the listed cases that have no Metal workload.
"""
import re
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
REFS = ROOT / "suite" / "plan-metal-refs.txt"
LINUX_PLANS = ["suite/plan-d3d.txt", "suite/plan-d3d12.txt",
               "suite/plan-gl-90pct.txt", "suite/plan-gl-90pct-w2.txt"]
DEFAULT_PLANS = ["suite/plan.txt", "rt/plan.txt"]

# Direct3D and OpenGL cases with no Metal case of the same workload: (test, parameters
# that select them). suite/plan-metal-refs.txt names the same cases in its header.
NO_METAL_WORKLOAD = [
    ("render.draws", {"mode": "direct"}),
    ("render.draws", {"mode": "instanced"}),
    ("render.draws", {"mode": "indirect"}),
    ("render.draws", {"mode": "mdi"}),
    ("render.heavy", {"kind": "opaque"}),
    ("render.heavy", {"kind": "fill", "msaa": "4"}),
    ("compute.image", {}),
    ("sync.finish", {}),
    ("render.deferred", {"mode": "split"}),
]


def plan_lines(path):
    lines = []
    for raw in (ROOT / path).read_text().splitlines():
        fields = raw.split()
        if not fields or fields[0].startswith("#"):
            continue
        chunk, lane, test, *args = fields
        lines.append((chunk, lane, test, args))
    return lines


def cases(path):
    """Every (test, parameters, mode, tag, stamps, depth) a plan records.

    A line without --depths records the executor's default depths; that is the
    same case on every executor, so it is kept as depth None.
    """
    out = set()
    for _chunk, _lane, test, args in plan_lines(path):
        params, depths, mode, tag, stamps = {}, [None], "queue", None, None
        it = iter(args)
        for arg in it:
            if arg == "--param":
                key, value = next(it).split("=", 1)
                params.setdefault(key, value)
            elif arg == "--depths":
                depths = [int(d) for d in next(it).split(",")]
            elif arg == "--mode":
                mode = next(it)
            elif arg == "--tag":
                tag = next(it)
            elif arg == "--stamps":
                stamps = next(it)
            elif arg in ("--warmup-ms", "--runs", "--run-ms", "--timestamps"):
                next(it)
            elif arg != "--verify":
                raise AssertionError(f"{path}: unexpected argument {arg}")
        for depth in depths:
            out.add((test, frozenset(params.items()), mode, tag, stamps, depth))
    return out


def no_metal_workload(case):
    test, params = case[0], dict(case[1])
    return any(test == t and all(params.get(k) == v for k, v in want.items())
               for t, want in NO_METAL_WORKLOAD)


def metal_known_params():
    """Test name -> accepted --param keys, read from the Metal executor's source."""
    src = (ROOT / "suite" / "metal" / "main.m").read_text()
    arrays = {name: re.findall(r'"([^"]+)"', body) for name, body in
              re.findall(r"static const char \*const (\w+)\[\] = \{([^}]*)\};", src)}
    known = {}
    for test, arr in re.findall(r'\.name = "([^"]+)", \.known = (\w+)', src):
        known[test] = set(arrays[arr])
    for test, fn in re.findall(r'^\s*\{"([^"]+)", (\w+)\},$', src, re.M):
        if test in known:
            continue
        body = re.search(rf"^{fn}\(const struct gb_opts \*o\)\n\{{(.*?)^\}}", src, re.M | re.S)
        local = body and re.search(r"known\[\] = \{([^}]*)\}", body.group(1))
        known[test] = set(re.findall(r'"([^"]+)"', local.group(1))) if local else None
    return known


def test_reference_plan_matches_the_linux_plans():
    linux = set().union(*(cases(p) for p in LINUX_PLANS))
    standard = set().union(*(cases(p) for p in DEFAULT_PLANS))
    expected = {c for c in linux - standard if not no_metal_workload(c)}
    refs = cases(REFS.relative_to(ROOT))

    assert sorted(map(str, expected - refs)) == []
    assert sorted(map(str, refs - expected)) == []


def test_reference_plan_keeps_the_standard_reference_rows():
    standard = set().union(*(cases(p) for p in DEFAULT_PLANS))
    assert cases(REFS.relative_to(ROOT)) & standard == set()


@pytest.mark.parametrize("test,want", NO_METAL_WORKLOAD)
def test_every_listed_exclusion_names_a_planned_case(test, want):
    linux = set().union(*(cases(p) for p in LINUX_PLANS))
    assert any(c[0] == test and all(dict(c[1]).get(k) == v for k, v in want.items())
               for c in linux)


def test_reference_plan_uses_metal_tests_and_parameters():
    known = metal_known_params()
    for _chunk, lane, test, args in plan_lines(REFS.relative_to(ROOT)):
        assert lane == "suite", test
        assert test in known, f"gpubench-mtl has no {test}"
        keys = {args[i + 1].split("=", 1)[0] for i, a in enumerate(args) if a == "--param"}
        assert known[test] is not None and keys <= known[test], (test, keys, known[test])


def test_reference_plan_runs_the_metal_executor_with_output_checks(tmp_path, monkeypatch):
    monkeypatch.delenv("GB_VERIFY", raising=False)
    executor = tmp_path / "gpubench-mtl"
    executor.touch(mode=0o755)
    result = subprocess.run(
        ["bash", str(ROOT / "tools" / "run-suite.sh"), "--api", "mtl", "--bin", str(tmp_path),
         "--out", str(tmp_path / "records"), "--plans", str(REFS), "--dry-run"],
        check=True, capture_output=True, text=True, timeout=10,
    )
    commands = result.stdout.splitlines()
    assert len(commands) == len(plan_lines(REFS.relative_to(ROOT)))
    assert all(c.startswith(f"{executor} --test ") and c.endswith(" --verify") for c in commands)

import json
import os
import subprocess
from pathlib import Path

import pytest


TOOLS = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("runner", ["run-linux.sh", "run-macos.sh"])
@pytest.mark.parametrize("value", ["", " \t\n "])
def test_record_runner_rejects_an_empty_plan_list(tmp_path, runner, value):
    record_root = tmp_path / "records"
    result = subprocess.run(
        [
            "bash", str(TOOLS / runner), "--plans", value,
            "--out-root", str(record_root), "--bin", str(tmp_path / "missing"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 2
    assert "--plans requires at least one plan" in result.stderr
    assert not record_root.exists()


@pytest.mark.parametrize("runner", ["run-linux.sh", "run-macos.sh"])
def test_record_runner_leaves_caller_globs_literal(tmp_path, runner):
    suite = tmp_path / "suite"
    suite.mkdir()
    (suite / "plan.txt").touch()
    record_root = tmp_path / "records"
    result = subprocess.run(
        [
            "bash", str(TOOLS / runner), "--plans", "suite/plan*.txt",
            "--out-root", str(record_root), "--bin", str(tmp_path / "missing"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 2
    assert "suite/plan*.txt" in result.stderr
    assert not record_root.exists()


def test_suite_runner_can_use_a_literal_plan_with_metacharacters(tmp_path, monkeypatch):
    plan = tmp_path / "plan[1].txt"
    plan.write_text("quick suite literal\n")
    (tmp_path / "plan1.txt").write_text("quick suite wildcard\n")
    executor = tmp_path / "gpubench-vk"
    executor.touch(mode=0o755)
    monkeypatch.delenv("GB_VERIFY", raising=False)

    result = subprocess.run(
        [
            "bash", str(TOOLS / "run-suite.sh"), "--api", "vk", "--bin", str(tmp_path),
            "--out", str(tmp_path / "records"), "--plans", str(plan), "--dry-run",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )

    assert result.stdout.strip() == f"{executor} --test literal --verify"


@pytest.mark.parametrize("api,lane,setting,flag", [
    ("vk", "suite", None, " --verify"),
    ("gl", "suite", None, " --verify"),
    ("gl", "gl", None, " --verify"),
    ("vk", "rt", None, ""),
    ("mtl", "suite", None, " --verify"),
    ("gl", "suite", "0", ""),
    ("mtl", "suite", "0", ""),
])
def test_recorded_suite_output_verification_defaults(tmp_path, monkeypatch, api, lane, setting, flag):
    if setting is None:
        monkeypatch.delenv("GB_VERIFY", raising=False)
    else:
        monkeypatch.setenv("GB_VERIFY", setting)
    plan = tmp_path/"plan.txt"
    plan.write_text(f"quick {lane} output-case\n")
    name = f"gpubench-{api}" if lane in ("suite", api) else f"gpubench-{lane}-{api}"
    executable = tmp_path/name
    executable.touch(mode=0o755)
    result = subprocess.run(
        ["bash", str(TOOLS/"run-suite.sh"), "--api", api, "--bin", str(tmp_path),
         "--out", str(tmp_path/"records"), "--plans", str(plan), "--dry-run"],
        check=True, capture_output=True, text=True, timeout=10,
    )
    assert result.stdout.strip() == f"{executable} --test output-case{flag}"


def test_suite_runner_preserves_executor_failures(tmp_path):
    plan = tmp_path / "plan.txt"
    plan.write_text(
        "quick suite early\nquick suite reported\nquick suite interrupted\nquick suite next\n"
    )
    executor = tmp_path / "gpubench-vk"
    executor.write_text(
        "#!/bin/sh\n"
        "case \"$2\" in\n"
        "  early) echo 'setup failed' >&2; exit 2 ;;\n"
        "  reported) echo '{\"test\":\"reported\",\"status\":\"fail\"}'; exit 1 ;;\n"
        "  interrupted) printf '%s\\n' '{\"test\":\"completed\",\"status\":\"ok\"}'; "
        "printf '%s' '{\"test\":\"broken'; kill -KILL \"$$\" ;;\n"
        "  next) echo '{\"test\":\"next\",\"status\":\"ok\"}' ;;\n"
        "esac\n"
    )
    executor.chmod(0o755)
    out = tmp_path / "records"

    subprocess.run(
        [
            "bash", str(TOOLS / "run-suite.sh"), "--api", "vk", "--bin", str(tmp_path),
            "--out", str(out), "--plans", str(plan),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )

    rows = [json.loads(line) for line in (out / "results.jsonl").read_text().splitlines()]
    assert [(row["test"], row["status"]) for row in rows] == [
        ("early", "fail"), ("reported", "fail"), ("completed", "ok"),
        ("interrupted", "fail"), ("next", "ok"),
    ]
    assert "code 2" in rows[0]["error"]
    assert "code 137" in rows[3]["error"]
    assert "setup failed" in (out / "log.txt").read_text()
    assert not list(out.glob(".executor.*"))


@pytest.mark.parametrize(
    "runner, api",
    [("run-linux.sh", "vk"), ("run-linux.sh", "gl"), ("run-linux.sh", "d3d12"), ("run-macos.sh", "mtl")],
)
def test_record_runner_executes_and_records_literal_plans(tmp_path, runner, api):
    plan = tmp_path / "plan[1].txt"
    plan.write_text("first suite literal\n")
    (tmp_path / "plan1.txt").write_text("second suite wildcard\n")
    extra = tmp_path / "extra.txt"
    extra.write_text("third suite extra\n")
    # gpubench-gl and the D3D executors name the GPU differently in --info
    name_key = {"gl": "renderer", "d3d12": "adapter"}.get(api, "device_name")
    stubs = {
        f"gpubench-{api}": (
            f"if [ \"$1\" = --info ]; then printf '{{\"{name_key}\":\"test\"}}\\n'; "
            "else printf '{\"test\":\"%s\",\"status\":\"ok\"}\\n' \"$2\"; fi"
        ),
        "sw_vers": "printf 'test\\n'",
        **({"gpubench-vk": "printf '{\"device_name\":\"vk-device\",\"driver_info\":\"Mesa (git-abcdef1234)\"}\\n'"}
           if api == "d3d12" else {}),
        "sudo": "exit 1",
        "journalctl": "exit 0",
    }
    for name, command in stubs.items():
        executable = tmp_path / name
        executable.write_text(f"#!/bin/sh\n{command}\n")
        executable.chmod(0o755)

    record_root = tmp_path / "records"
    env = dict(os.environ, PATH=f"{tmp_path}{os.pathsep}{os.environ['PATH']}", GB_COOLDOWN_CMD="")
    subprocess.run(
        [
            "bash", str(TOOLS / runner), "--plans", f"{plan}\n{extra}",
            "--out-root", str(record_root), "--bin", str(tmp_path),
            *(["--api", api] if runner == "run-linux.sh" else []),
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )

    meta_path, = record_root.rglob("meta.json")
    meta = json.loads(meta_path.read_text())
    assert meta["runner"]["plans"] == f"{plan} {extra}"
    assert meta["gpu"]["name"] == "test"
    if api == "d3d12":
        assert meta["mesa_sha"] is None  # the Vulkan probe names no vendor or device
    results = [json.loads(line) for line in meta_path.with_name("results.jsonl").read_text().splitlines()]
    assert [result["test"] for result in results] == ["literal", "extra"]


@pytest.mark.parametrize("vk_ids, mesa", [((0x10005, 0x6040), "abcdef1"), ((0x10de, 0x2684), None)])
def test_d3d_record_names_its_adapter_and_ties_mesa_to_it(tmp_path, vk_ids, mesa):
    # gpubench-vk may pick a different GPU than the D3D executor
    stubs = {
        "gpubench-d3d11": (
            "if [ \"$1\" = --info ]; then printf '{\"api\":\"d3d11\",\"adapter\":\"d3d-gpu\",\"vendor_id\":65541,\"device_id\":24640}\\n'; "
            "else printf '{\"test\":\"%s\",\"status\":\"ok\"}\\n' \"$2\"; fi"
        ),
        "gpubench-vk": "printf '{\"device_name\":\"vk-gpu\",\"driver_info\":\"Mesa (git-abcdef1234)\","
                       f"\"vendor_id\":\"{vk_ids[0]:#x}\",\"device_id\":\"{vk_ids[1]:#x}\"}}\\n'",
        "sudo": "exit 1",
        "journalctl": "exit 0",
    }
    for name, command in stubs.items():
        executable = tmp_path / name
        executable.write_text(f"#!/bin/sh\n{command}\n")
        executable.chmod(0o755)
    plan = tmp_path / "plan.txt"
    plan.write_text("only suite one\n")
    env = dict(os.environ, PATH=f"{tmp_path}{os.pathsep}{os.environ['PATH']}", GB_COOLDOWN_CMD="")
    subprocess.run(
        ["bash", str(TOOLS / "run-linux.sh"), "--api", "d3d11", "--plans", str(plan),
         "--out-root", str(tmp_path / "records"), "--bin", str(tmp_path)],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=True, timeout=10,
    )

    meta_path, = (tmp_path / "records").rglob("meta.json")
    meta = json.loads(meta_path.read_text())
    assert meta["gpu"]["name"] == "d3d-gpu"
    assert meta["mesa_sha"] == mesa
    assert meta_path.parent.name.endswith(mesa or "unknown")


def test_linux_runner_rejects_an_unknown_api(tmp_path):
    record_root = tmp_path / "records"
    result = subprocess.run(
        ["bash", str(TOOLS / "run-linux.sh"), "--api", "mtl", "--out-root", str(record_root)],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 2
    assert "--api must be vk, gl, d3d11 or d3d12" in result.stderr
    assert not record_root.exists()


def test_suite_runner_maps_a_lane_named_after_the_api_to_its_executor(tmp_path, monkeypatch):
    monkeypatch.delenv("GB_VERIFY", raising=False)
    plan = tmp_path / "plan.txt"
    plan.write_text("gl-draws gl render.draws --depths 1\n")
    executor = tmp_path / "gpubench-gl"
    executor.touch(mode=0o755)

    result = subprocess.run(
        [
            "bash", str(TOOLS / "run-suite.sh"), "--api", "gl", "--bin", str(tmp_path),
            "--out", str(tmp_path / "records"), "--plans", str(plan), "--dry-run",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )

    assert result.stdout.strip() == f"{executor} --test render.draws --depths 1 --verify"


@pytest.mark.parametrize("partial", [False, True])
def test_d3d_executor_exit_keeps_missing_depths_and_parameters(tmp_path, partial):
    plan = tmp_path / "plan.txt"
    plan.write_text("deferred suite render.deferred --param mode=dram --param msaa=4 --depths 1,2\n")
    executor = tmp_path / "gpubench-d3d12"
    row = {"lane": "suite", "test": "render.deferred", "depth": 1, "status": "ok"}
    prefix = "printf '%s\\n' '" + json.dumps(row) + "'\n" if partial else ""
    executor.write_text("#!/bin/sh\n" + prefix + "exit 139\n")
    executor.chmod(0o755)
    out = tmp_path / "records"
    subprocess.run(
        ["bash", str(TOOLS / "run-suite.sh"), "--api", "d3d12", "--bin", str(tmp_path),
         "--out", str(out), "--plans", str(plan)],
        check=True, capture_output=True, text=True, timeout=10,
    )
    rows = [json.loads(line) for line in (out / "results.jsonl").read_text().splitlines()]
    assert [item["depth"] for item in rows] == [1, 2]
    assert [item["status"] for item in rows] == ["ok" if partial else "fail", "fail"]
    for item in rows:
        if item["status"] == "fail":
            assert item["params"] == {"mode": "dram", "msaa": "4"}
            assert item["mode"] == "queue"
            assert item["invocation"]["chunk"] == "deferred"


@pytest.mark.parametrize("setting,flag", [(None, True), ("1", True), ("0", False)])
def test_gl_pair_runner_verifies_every_row_by_default(tmp_path, monkeypatch, setting, flag):
    if setting is None:
        monkeypatch.delenv("GB_VERIFY", raising=False)
    else:
        monkeypatch.setenv("GB_VERIFY", setting)
    calls = tmp_path / "calls.txt"
    executor = tmp_path / "gpubench-gl"
    executor.write_text(f"#!/bin/sh\necho \"$*\" >> '{calls}'\n")
    executor.chmod(0o755)
    monkeypatch.setenv("GB_GL_BIN", str(executor))
    subprocess.run(["sh", str(TOOLS / "run-gl-pair.sh"), str(tmp_path / "out")],
                   check=True, capture_output=True, text=True, timeout=10)
    runs = [line.split() for line in calls.read_text().splitlines() if "--test" in line.split()]
    assert len(runs) == 18  # nine workloads, native GL and Zink
    assert all(("--verify" in run) == flag for run in runs)

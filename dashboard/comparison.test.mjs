import assert from "node:assert/strict";
import { test } from "node:test";
import { buildComparisons, canCompare, geometricMeanRatio, relative } from "./site/comparison.js";
import { BENCHMARK_GROUPS, benchmarkGroup, selectChartCases } from "./site/groups.js";

const rate = (median) => ({ median, unit: "fps", better: "higher" });
const time = (median) => ({ median, unit: "us", better: "lower" });

function result(median, extras = {}) {
  return {
    lane: "suite", test: "render.light", params: { kind: "draw", size: 32 },
    mode: "queue", depth: 1, status: "ok", primary: "fps", verification: "verified",
    metrics: { fps: rate(median) }, ...extras,
  };
}

function run(api, rows, extras = {}) {
  return { api, device: "neo", date: "2026-11-21", suite: "123abcd", rows, ...extras };
}

test("ratios orient throughput and latency in the same direction", () => {
  assert.equal(relative(rate(160), rate(100)), 1.6);
  assert.equal(relative(time(50), time(100)), 2);
  assert.equal(relative(time(100), time(50)), 0.5);
  assert.equal(relative(time(50), rate(100)), null);
  assert.equal(relative(rate(0), rate(100)), null);
});

test("unchecked rows count against Metal rows with the same check state until remeasured", () => {
  for (const unchecked of [undefined, "unchecked"]) {
    const [pair] = buildComparisons([run("vulkan", [result(100, { verification: unchecked })]),
      run("metal", [result(200, { verification: unchecked })])]);
    assert.equal(pair.ratio, 0.5);
  }
});

test("J700 copy.bw buf2img: a checked Linux row is not scored against an unchecked Metal record", () => {
  const copy = (median, depth, verification) => ({
    lane: "suite", test: "copy.bw", params: { kind: "buf2img" }, mode: "queue", depth,
    status: "ok", primary: "us_per_submit", verification, metrics: { us_per_submit: time(median) },
  });
  const metal = run("metal", [copy(1572, 1, "unchecked"), copy(1429, 4, "unchecked")], { date: "2026-10-23" });
  const checked = run("vulkan", [copy(2674, 1, "verified"), copy(2451, 4, "verified")], { date: "2026-12-03" });
  const pairs = buildComparisons([metal, checked]);
  assert.deepEqual(pairs.map(({ linuxMetric, metalMetric, ratio, reason }) =>
    [linuxMetric.median, metalMetric.median, ratio, reason]), [
    [2674, 1572, null, "Not comparable · Linux checked vs Metal unchecked"],
    [2451, 1429, null, "Not comparable · Linux checked vs Metal unchecked"],
  ]);

  // No checked J700 Metal record exists yet; 2500 us stands in for one.
  const checkedMetal = run("metal", [copy(2500, 1, "verified")], { date: "2026-12-04" });
  assert.equal(buildComparisons([checked, checkedMetal])[0].ratio, 2500 / 2674);
  const unchecked = run("vulkan", [copy(1511, 1, "unchecked")], { date: "2026-12-03" });
  assert.equal(buildComparisons([metal, unchecked])[0].ratio, 1572 / 1511);
});

test("rows without a recorded check form their own class and exempt rows match either", () => {
  const legacy = run("metal", [result(200, { verification: undefined })]);
  const [mixed] = buildComparisons([run("vulkan", [result(100, { verification: "unchecked" })]), legacy]);
  assert.equal(mixed.ratio, null);
  assert.equal(mixed.reason, "Not comparable · Linux unchecked vs Metal check not recorded");
  for (const metal of ["verified", "unchecked", undefined]) {
    const [pair] = buildComparisons([run("vulkan", [result(100, { verification: "exempt" })]),
      run("metal", [result(200, { verification: metal })])]);
    assert.equal(pair.ratio, 0.5);
  }
});

test("a failed output check removes the ratio", () => {
  for (const unverified of ["failed"]) {
    const clean = result(100);
    const unknown = result(200, { verification: unverified });
    for (const [linux, metal] of [[clean, unknown], [unknown, clean]]) {
      const [pair] = buildComparisons([run("vulkan", [linux]), run("metal", [metal])]);
      assert.equal(pair.ratio, null);
      assert.equal(pair.reason, linux === unknown ? "Linux output check failed" : "Metal output check failed");
      assert.equal(pair.linuxMetric.median, linux.metrics.fps.median);
      assert.equal(pair.metalMetric.median, metal.metrics.fps.median);
    }
  }
});

test("pass overlap remains available as measured data and never counts toward scores", () => {
  const linux = result(200, { test: "overlap.passes" });
  const metal = result(100, { test: "overlap.passes" });
  const capture = run("vulkan", [linux]);
  const [pair] = buildComparisons([capture, run("metal", [metal])]);
  assert.equal(canCompare(capture, linux), false);
  assert.equal(pair.ratio, null);
  assert.match(pair.reason, /solo submission overhead/);
  assert.equal(pair.linuxMetric.median, 200);
  assert.equal(pair.metalMetric.median, 100);
});

test("a case matches only within its device, workload, mode, parameters, depth and metric", () => {
  const metal = run("metal", [result(100, { params: { size: 32, kind: "draw" } })]);
  const linux = run("vulkan", [
    result(150),
    result(190, { depth: 2 }),
    result(200, { mode: "queues" }),
    result(120, { params: { kind: "clear", size: 32 } }),
    result(116, { lane: "other" }),
  ]);
  const otherDevice = run("vulkan", [result(210)], { device: "m4-mini" });
  const anotherMetric = run("gl-native", [result(70, { primary: "us", metrics: { us: time(70) } })]);
  const results = buildComparisons([metal, linux, otherDevice, anotherMetric]);
  assert.deepEqual(results.filter((entry) => entry.ratio != null).map((entry) => entry.ratio), [1.5]);
  assert.equal(results.length, 7);
  assert.equal(results.find((entry) => entry.api === "gl-native").reason, "Different primary metrics");
});

test("the newest recorded clean case wins and older runs never add duplicate pairs", () => {
  const metal = run("metal", [result(100)]);
  const old = run("vulkan", [result(140), result(120, { depth: 2 })], { date: "2026-11-19" });
  const next = run("vulkan", [result(160)], { date: "2026-11-22" });
  const unknown = run("vulkan", [result(300)], { date: "2026-11-23", suite: null });
  const dirty = run("vulkan", [result(240)], { date: "2026-11-24", suite: "567def0+dirty" });
  const results = buildComparisons([unknown, old, dirty, metal, next]);
  assert.deepEqual(results.map(({ ratio }) => ratio).sort(), [1.6, null]);
  assert.equal(results.find((entry) => entry.ratio != null).linux.run, next);
});

test("bad results in the newest clean run stay unmatched", () => {
  const metal = run("metal", [result(100), result(100, { depth: 2 })]);
  const old = run("vulkan", [result(150), result(150, { depth: 2 })], { date: "2026-11-19" });
  const next = run("vulkan", [result(170), result(180), result(0, { depth: 2, status: "skip" })], {
    date: "2026-11-22",
  });
  const results = buildComparisons([metal, old, next]);
  assert.deepEqual(results.map(({ ratio, reason }) => [ratio, reason]), [
    [null, "Linux multiple results"], [null, "Linux skipped"],
  ]);
});

test("explicit new failures supersede historical timings even when the new suite revision is unrecorded", () => {
  const dated = { date: "2026-11-22", suite: null };
  const metal = run("metal", [result(100), result(100, { depth: 2 }), result(100, { depth: 4 })]);
  const old = run("d3d12", [result(150), result(150, { depth: 2 }), result(150, { depth: 4 })]);
  const latest = run("d3d12", [result(0, { status: "fail", exitCode: 139 }),
    result(0, { depth: 2, status: "skip", unsupported: true }),
    result(0, { depth: 2, status: "skip", unsupported: true }),
    result(0, { depth: 4, status: "fail", verification: "failed" })], dated);
  assert.deepEqual(buildComparisons([old, latest, metal]).map(({ linux, linuxMetric, ratio, reason }) =>
    [linux.run === latest, linuxMetric, ratio, reason]), [
    [true, null, null, "Linux execution failed"],
    [true, null, null, "Linux unsupported"],
    [true, null, null, "Linux output check failed"],
  ]);
});

test("a missing API record and a missing configuration have distinct reasons", () => {
  const linux = run("vulkan", [result(100)]);
  const otherMetal = run("metal", [result(100, { depth: 2 })]);
  assert.equal(buildComparisons([linux])[0].reason, "No published Metal run");
  assert.equal(buildComparisons([linux, otherMetal])[0].reason, "Metal case not recorded");
  const failed = run("vulkan", [result(0, { status: "fail" })]);
  assert.equal(buildComparisons([failed])[0].reason, "Linux execution failed · No published Metal run");
});

test("a newer failure without a depth blocks older timings for the affected test", () => {
  const otherTest = result(120, { test: "render.heavy" });
  const old = run("vulkan", [result(150), otherTest]);
  const metal = run("metal", [result(100), otherTest]);
  const failed = run("vulkan", [result(0, { depth: 0, status: "fail" })], { date: "2026-11-22" });
  const pairs = buildComparisons([old, metal, failed]);
  const [unscoped, stale, unaffected] = pairs;
  assert.match(unscoped.reason, /execution failed at an unrecorded depth/);
  assert.equal(stale.linuxMetric, null);
  assert.ok(stale.linuxBlocked);
  assert.equal(stale.reason, "Linux latest failure has no recorded depth");
  assert.equal(unaffected.ratio, 1);
});

test("an experimental overlay stays inspectable without hiding the shipping outcome", () => {
  const metal = run("metal", [result(100)]);
  const shipping = run("d3d12", [result(0, { status: "fail" })]);
  const overlay = run("d3d12", [result(140)], {
    date: "2026-11-22", comparisonIssue: "Candidate Mesa overlay on shipping kernel",
  });
  const [pair] = buildComparisons([metal, shipping, overlay]);
  assert.equal(pair.linux.run, shipping);
  assert.equal(pair.reason, "Linux execution failed");
  assert.equal(buildComparisons([metal, overlay])[0].linuxMetric.median, 140);
});

test("RT sweep tags and timestamp modes distinguish cases with the same parameters", () => {
  const scene = (median, extras) => result(median, { lane: "rt", test: "rt.scene", ...extras });
  const frame = { tag: "stamps-frame", stamps: "frame" };
  const sweep = { tag: "sweep:res" };
  const linux = run("vulkan", [scene(150), scene(150, frame), scene(150, sweep)]);
  const metal = run("metal", [scene(100), scene(0, { ...frame, status: "fail" }), scene(100, sweep)]);
  assert.deepEqual(buildComparisons([linux, metal]).map(({ ratio, reason }) => [ratio, reason]), [
    [1.5, null], [null, "Metal execution failed"], [1.5, null],
  ]);
});

test("workload families stay grouped across API lanes", () => {
  assert.equal(benchmarkGroup(result(10, { test: "render.light" })), "light-render");
  assert.equal(benchmarkGroup(result(10, { lane: "gl", test: "render.postfx" })), "heavy-render");
  assert.equal(benchmarkGroup(result(10, { test: "compute.light" })), "light-compute");
  assert.equal(benchmarkGroup(result(10, { test: "compute.conv2d" })), "heavy-compute");
  assert.equal(benchmarkGroup(result(10, { lane: "rt", test: "rt.asbuild" })), "rays");
  assert.equal(benchmarkGroup(result(10, { test: "transfer.ops" })), "memory");
  assert.equal(benchmarkGroup(result(10, { lane: "games", test: "games.godot" })), "games");
});

test("games runs without Metal baselines remain unmatched and stay in the games group", () => {
  const row = result(128.99, {
    lane: "games", test: "games.godot", params: { method: "forward_plus", res: "1280x720" },
    mode: "benchmark", depth: 1,
  });
  const linux = run("vulkan", [row], { suite: null });
  const pairs = buildComparisons([linux]);
  assert.equal(pairs.length, 1);
  assert.equal(pairs[0].ratio, null);
  assert.equal(pairs[0].reason, "No published Metal run");
  assert.equal(benchmarkGroup(pairs[0].linux.row), "games");
  const gamesGroup = BENCHMARK_GROUPS.find(({ id }) => id === "games");
  assert.deepEqual(selectChartCases(gamesGroup, [{
    row: pairs[0].linux.row, api: { id: pairs[0].api }, ratio: pairs[0].ratio, title: "Godot 4.7.2",
  }]), []);
});

test("group curation respects filtered cases and keeps different APIs and metrics separate", () => {
  const group = BENCHMARK_GROUPS.find(({ id }) => id === "light-render");
  const entry = (depth, api, primary, ratio) => ({
    row: result(100, { depth, primary, params: { kind: "tri" } }),
    api: { id: api },
    ratio,
    title: "Light rendering",
  });
  const first = entry(1, "vulkan", "fps", 1.2);
  const alternateAPI = entry(1, "gl-native", "fps", 0.8);
  const differentMetric = entry(1, "vulkan", "us_per_submit", 1.1);
  const unmatched = entry(4, "vulkan", "fps", null);
  const input = [first, alternateAPI, differentMetric, unmatched];
  const cases = selectChartCases(group, input);
  assert.equal(cases.length, 3);
  assert.equal(cases[0].title, "Single triangle");
  assert.ok(cases.every((selection) => selection.entries.length === 1));
  assert.ok(cases.every((selection) => selection.row.depth === 1));
  assert.deepEqual(selectChartCases(group, input.toReversed()), cases);
  assert.deepEqual(selectChartCases(group, [unmatched]), []);
});

test("average speed uses the geometric mean of every matched ratio", () => {
  assert.equal(geometricMeanRatio([]), null);
  assert.equal(geometricMeanRatio([0.5, 2]), 1);
  assert.ok(Math.abs(geometricMeanRatio([0.5, 1, 8]) - Math.cbrt(4)) < 1e-12);
});

test("a recorded Metal skip for a Vulkan ray-tracing pipeline is unsupported", () => {
  const scene = (trace, status) => result(100, {
    lane: "rt", test: "rt.scene", params: { preset: "medium", trace }, depth: 2, status,
  });
  const linux = run("vulkan", [scene("pipeline", "ok"), scene("query", "ok")]);
  const metal = run("metal", [scene("pipeline", "skip"), scene("query", "skip")]);
  const pairs = buildComparisons([linux, metal]);
  assert.deepEqual(pairs.map(({ ratio, reason }) => [ratio, reason]), [
    [null, "Metal unsupported"], [null, "Metal skipped"],
  ]);
  const laterMetal = run("metal", [scene("pipeline", "ok")], { date: "2026-11-22" });
  assert.equal(buildComparisons([linux, metal, laterMetal])[0].ratio, 1);
});

test("flagged clock-cap measurements stay inspectable and cannot affect scores", () => {
  const reason = "Suspect S1 GPU clock cap";
  const flagged = run("vulkan", [result(220)], { comparisonIssue: reason });
  const metal = run("metal", [result(200)]);
  const [comparison] = buildComparisons([flagged, metal]);
  assert.equal(comparison.ratio, null);
  assert.equal(comparison.linuxMetric.median, 220);
  assert.equal(comparison.reason, reason);
  assert.equal(buildComparisons([flagged])[0].reason, reason);

  const verified = run("vulkan", [result(230)], { date: "2026-11-22" });
  assert.equal(buildComparisons([flagged, metal, verified])[0].ratio, 1.15);
});

test("translated Direct3D pairs with Metal only for matching devices and workloads", () => {
  const d11 = run("d3d11", [result(140)]);
  const d12 = run("d3d12", [result(120), result(160, { depth: 4 })]);
  const otherDevice = run("d3d11", [result(200)], { device: "m4-mini" });
  const vk = run("vulkan", [result(150)]);
  const metal = run("metal", [result(100)]);
  const pairs = buildComparisons([d11, d12, vk, metal, otherDevice]);
  assert.deepEqual(pairs.map((entry) => [entry.api, entry.linuxMetric.median, entry.ratio]), [
    ["d3d11", 140, 1.4], ["d3d12", 120, 1.2], ["vulkan", 150, 1.5],
    ["d3d12", 160, null], ["d3d11", 200, null],
  ]);
});

test("provisional Metal rows retain measurements and a fresh recapture supersedes them", () => {
  const reason = "Provisional Metal reference · recapture needed";
  const metal = run("metal", [result(100), result(100, { depth: 8, comparisonIssue: reason })]);
  const captures = ["vulkan", "d3d11", "d3d12"].map((api) =>
    run(api, [result(150), result(150, { depth: 8 })]));
  const pairs = buildComparisons([metal, ...captures]);
  assert.equal(canCompare(metal, metal.rows[0]), true);
  assert.equal(canCompare(metal, metal.rows[1]), false);
  for (const pair of pairs) {
    assert.equal(pair.metalMetric.median, 100);
    assert.equal(pair.linuxMetric.median, 150);
    assert.equal(pair.reason, pair.metal.row.depth === 8 ? reason : null);
    assert.equal(pair.ratio, pair.metal.row.depth === 8 ? null : 1.5);
  }
  const recapture = run("metal", [result(120, { depth: 8 })], { date: "2026-11-22" });
  assert.deepEqual(buildComparisons([metal, recapture, ...captures])
    .filter((pair) => pair.metal.row.depth === 8).map((pair) => pair.ratio), [1.25, 1.25, 1.25]);
});

test("selectable-only runs preserve an older unscored default and cannot add default coverage", () => {
  const historical = run("gl-native", [result(150)], { suite: "123abcd+dirty" });
  const metal = run("metal", [result(100)]);
  const targeted = run("gl-native", [result(120), result(130, { depth: 2 })], {
    date: "2026-12-05",
    comparisonIssue: "Targeted overlay",
    selectableOnly: true,
  });
  assert.deepEqual(buildComparisons([historical, metal, targeted]), buildComparisons([historical, metal]));
  assert.deepEqual(buildComparisons([targeted]), []);
  assert.equal(canCompare({ ...targeted, comparisonIssue: undefined }), false);
});

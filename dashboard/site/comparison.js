function sortedObject(value) {
  if (Array.isArray(value)) return value.map(sortedObject);
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.keys(value).sort().map((key) => [key, sortedObject(value[key])]));
  }
  return value;
}

export function workloadKey(row) {
  const identity = [row.lane, row.test, sortedObject(row.params), row.mode];
  if (row.tag || row.stamps) identity.push(row.tag ?? null, row.stamps ?? null);
  return JSON.stringify(identity);
}

export function compatible(metric, reference) {
  return reference && metric.unit === reference.unit && metric.better === reference.better;
}

export function relative(metric, reference) {
  if (!compatible(metric, reference) ||
      !Number.isFinite(metric.median) || !Number.isFinite(reference.median) ||
      metric.median <= 0 || reference.median <= 0) return null;
  const ratio = metric.better === "lower" ? reference.median / metric.median : metric.median / reference.median;
  return Number.isFinite(ratio) && ratio > 0 ? ratio : null;
}

export function geometricMeanRatio(ratios) {
  if (!ratios.length) return null;
  return Math.exp(ratios.reduce((sum, ratio) => sum + Math.log(ratio), 0) / ratios.length);
}

export function canCompare(run, row) {
  return Boolean(run?.suite && !run.suite.includes("+dirty") && !run.comparisonIssue && !run.selectableOnly &&
    (!row || (!row.comparisonIssue && !informational(row) && row.verification !== "failed")));
}

export function informational(row) {
  return row?.test === "overlap.passes";
}

// --verify changes the workload: it fills copy and bandwidth sources and orders
// reuse of shared outputs. Score checked rows only against checked rows and
// unchecked against unchecked. Rows imported before the check was recorded are
// their own class. Workloads with no output to check match either.
const CHECK_CLASSES = { verified: "checked", unchecked: "unchecked" };

export function checkMismatch(linuxRow, metalRow) {
  if (linuxRow?.verification === "exempt" || metalRow?.verification === "exempt") return null;
  const [linux, metal] = [linuxRow, metalRow].map((row) => CHECK_CLASSES[row?.verification] ?? "check not recorded");
  return linux === metal ? null : `Not comparable · Linux ${linux} vs Metal ${metal}`;
}

export function verificationIssue(row) {
  // Rows without a recorded check count as valid until they are remeasured.
  return row?.verification === "failed" ? "Output check failed" : null;
}

export function indexRows(rows, keyFor = (row) => row.depth) {
  const entries = new Map();
  for (const row of rows) {
    const key = keyFor(row);
    const previous = entries.get(key);
    if (!previous) entries.set(key, { row, multiple: false });
    else if (row.status === "ok" || row.status !== previous.row.status ||
        row.unsupported !== previous.row.unsupported || row.exitCode !== previous.row.exitCode ||
        verificationIssue(row) !== verificationIssue(previous.row)) previous.multiple = true;
  }
  return entries;
}

export function unresolvedFailure(row) {
  return row.status === "fail" && row.depth === 0;
}

export function resultProblem(row, multiple = false, api) {
  if (multiple) return "Multiple results";
  if (verificationIssue(row)) return "Output check failed";
  if (row.status === "fail") return unresolvedFailure(row) ? "Execution failed at an unrecorded depth" : "Execution failed";
  if (row.status === "skip")
    return row.unsupported || (api === "metal" && metalPipelineUnsupported(row)) ? "Unsupported" : "Skipped";
  return null;
}

function indexResults(runs) {
  const index = new Map();
  for (const run of runs.toSorted((a, b) => b.date.localeCompare(a.date))) {
    const entries = indexRows(run.rows, (row) => JSON.stringify([run.device, workloadKey(row), row.depth]));
    for (const [key, result] of entries) {
      if (!index.has(key)) index.set(key, new Map());
      const byApi = index.get(key);
      const sources = byApi.get(run.api) ?? {};
      const entry = { run, ...result };
      sources.latest ??= entry;
      if (canCompare(run)) sources.eligible ??= entry;
      byApi.set(run.api, sources);
    }
  }
  return index;
}

function metricFor(entry) {
  if (!entry || entry.multiple || entry.row.status !== "ok") return null;
  return entry.row.metrics[entry.row.primary];
}

export function metalPipelineUnsupported(row) {
  // The Metal executor emits a skip for Vulkan ray-tracing pipeline scenes.
  return row.status === "skip" && row.lane === "rt" &&
    row.test === "rt.scene" && row.params.trace === "pipeline";
}

function selectSource(sources) {
  const latest = sources?.latest;
  if (latest && !latest.run.comparisonIssue && resultProblem(latest.row, latest.multiple, latest.run.api)) return latest;
  return sources?.eligible ?? latest;
}

function sideProblem(source, hasRun, newerFailure) {
  if (newerFailure) return "Latest failure has no recorded depth";
  if (source) return resultProblem(source.row, source.multiple, source.run.api);
  return hasRun ? "Case not recorded" : "No published run";
}

function reasonFor(side, problem) {
  if (problem === "No published run") return `No published ${side} run`;
  if (problem === "Case not recorded") return `${side} case not recorded`;
  return `${side} ${problem.toLowerCase()}`;
}

function failureKey(run, row) {
  return JSON.stringify([run.device, run.api, row.lane, row.test]);
}

function compareSources(linuxSources, metalSources, hasLinux, hasMetal, unresolved) {
  const linux = selectSource(linuxSources);
  const metal = selectSource(metalSources);
  const blocked = (entry) => entry && unresolved.get(failureKey(entry.run, entry.row)) > entry.run.date;
  const linuxBlocked = blocked(linux);
  const metalBlocked = blocked(metal);
  const linuxMetric = linuxBlocked ? null : metricFor(linux);
  const metalMetric = metalBlocked ? null : metricFor(metal);
  const linuxProblem = sideProblem(linux, hasLinux, linuxBlocked);
  const metalProblem = sideProblem(metal, hasMetal, metalBlocked);
  const pair = { linux, metal, linuxMetric, metalMetric, linuxProblem, metalProblem, linuxBlocked, metalBlocked };
  let reason = linux?.run.comparisonIssue ?? metal?.run.comparisonIssue ??
    linux?.row.comparisonIssue ?? metal?.row.comparisonIssue;
  if (!reason && (informational(linux?.row) || informational(metal?.row)))
    reason = "Informational · includes solo submission overhead";
  let ratio = null;
  if (reason) return { ...pair, reason, ratio };
  if (linuxProblem || metalProblem)
    reason = [linuxProblem && reasonFor("Linux", linuxProblem), metalProblem && reasonFor("Metal", metalProblem)]
      .filter(Boolean).join(" · ");
  else if (!canCompare(linux.run) || !canCompare(metal.run)) reason = "Suite revision unavailable";
  else if (linux.row.primary !== metal.row.primary) reason = "Different primary metrics";
  else reason = checkMismatch(linux.row, metal.row);
  if (!reason && linuxMetric && metalMetric) ratio = relative(linuxMetric, metalMetric);
  return { ...pair, reason: ratio == null ? reason ?? "Incompatible measurements" : null, ratio };
}

export function buildComparisons(runs) {
  const results = [];
  runs = runs.filter((run) => !run.selectableOnly);
  const published = new Set(runs.map((run) => `${run.device}/${run.api}`));
  const unresolved = new Map();
  for (const run of runs) {
    if (run.comparisonIssue) continue;
    for (const row of run.rows.filter(unresolvedFailure)) {
      const key = failureKey(run, row);
      const prior = unresolved.get(key);
      if (!prior || run.date > prior) unresolved.set(key, run.date);
    }
  }
  for (const byApi of indexResults(runs).values()) {
    const metal = byApi.get("metal");
    const linux = [...byApi].filter(([api]) => api !== "metal");
    if (!linux.length) {
      results.push({ api: "metal", ...compareSources(null, metal, false, true, unresolved) });
    }
    for (const [api, sources] of linux) {
      results.push({ api, ...compareSources(sources, metal, true,
        published.has(`${sources.latest.run.device}/metal`), unresolved) });
    }
  }
  return results;
}

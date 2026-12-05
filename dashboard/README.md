# GPU dashboard

Production is [gpu.aurorasilicon.org](https://gpu.aurorasilicon.org), hosted on Cloudflare Pages. Site source and the public benchmark feed live on the `gpu-dashboard` branch of this repository. The dashboard follows the visitor's system appearance and uses the official [Aurora Silicon mark](https://aurorasilicon.org/brand/aurora-silicon-mark.svg).

## Update benchmark results

Start with the latest completed run in the M5 Pro, Neo or M4 mini development thread. Use its saved gpubench `meta.json` and `results.jsonl` as evidence. Preserve the measured parameters, kernel, driver and suite revisions. For a focused run, record its scope with `--note` and leave unknown revisions unset. Keep internal thread links in the workspace. Use `--source` to attach a public run record or measurement receipt.

To publish what `tools/bench.sh` recorded on a machine, copy its records here and run:

```sh
dashboard/publish.sh records/last-bench.txt
```

It imports every record in the list (the `gl-native` and `gl-zink` labels pick the GL path), runs the comparison tests, commits the feed and pushes this branch. Pass record directories instead of a list to import single runs, and `--no-push` to stop before the push. To import one record by hand:

```sh
python3 dashboard/import-record.py /path/to/run
python3 dashboard/import-record.py /path/to/gl-run --api gl-native
python3 dashboard/import-record.py /path/to/zink-run --api gl-zink
git add dashboard/site/data/benchmarks.json
git commit -s -m "dashboard: publish GPU benchmark results"
git push origin gpu-dashboard
```

Use `import-record.py --selectable-only` for a targeted run that should appear in Run Records while leaving all default comparison sources and coverage intact.

The importer replaces the entry for that device, API and UTC timestamp. It projects medians, percentiles, sample counts and record identifiers from the inputs. The feed omits hostnames, environment variables, system logs and raw samples. Focused runs extracted from mixed experiment logs retain the captured result rows and use the artifact capture time if the start time is unavailable. The SHA-256 covers the imported `results.jsonl`, including when it was extracted from an experiment log.

The site reads the public GitHub feed on page load, so data-only commits appear after GitHub's cache refresh without a Pages upload. A copy of the feed ships with each deployment. Future imports require the saved artifacts from a device thread.

The dashboard has separate Vulkan, OpenGL, Direct3D 11 and Direct3D 12 views. OpenGL shows one backend at a time. Direct3D measurements are collected on Linux through DXVK or vkd3d-proton and compare with native Metal only where the device, workload parameters, depth, mode, and primary metric match. Each API has its own scoreboard. The dashboard groups results by workload. Each section charts selected cases and includes a table of all results for that group. Average speed is the geometric mean across all matched cases in the current chip, API and search scope. A coverage chart appears when the selected results have no valid Metal ratios. Filters, open tables, and the workload inspector are stored in the URL so shared links restore the view.

The comparison table selects the newest explicit failure, skip or conflicting result for each chip, API and configuration. Otherwise it selects the newest run with a recorded, clean suite revision. A newer failure with no recorded depth prevents older timings for that test from counting as current. It counts each paired depth once for each Linux API and uses the primary metric. Coverage labels distinguish a missing run from an unrecorded case, an executor failure, a failed output check and an unsupported case. Repeated skips with the same outcome count once per case. Conflicting results stay visible in the measurements table and carry no ratio. The workload inspector defaults to the newest recorded failure or skip and lets readers select older runs in Run Records. Metal-relative values require matching device, lane, test, params, mode, depth, metric, unit, improvement direction and output check state, including any RT sweep tag and timestamp mode.

Legacy Direct3D records can have one generic depth-0 failure per crashed invocation. Import a verified per-depth TSV with `import-record.py --failed-depths /path/to/failed-invocation-depths.tsv` to project the failures at their planned configurations. Use `--rt-plan /path/to/rt/plan.txt` for a complete RT capture when failed or skipped rows lack sweep tags or timestamp modes. Supply the captured plan in execution order. The feed keeps the original JSONL hash and records the evidence hashes. Use `--source` to link public evidence.

The importer records each row's output check (`verified`, `failed`, `exempt` for workloads with no output such as empty submissions, or `unchecked`) from the same capture as the timing. A failed check removes a result from Metal ratios. `--verify` changes the workload: it fills copy and bandwidth sources and orders reuse of shared outputs. So a checked row is scored only against a checked Metal row, and an unchecked row only against an unchecked one. A mismatched pair keeps its timings, shows "Not comparable" with both check states, and has no ratio. Rows imported before the check state was recorded are a third class that only matches itself. Exempt rows match any state.

Rows with a `comparisonIssue` remain available as measured values and are excluded from Metal ratios. The archived Neo Metal single-queue triangle cases at depths 8 and 32 need recapture with matching attachment ordering and a verified image. The archive has no image check for those cases, and the published equivalent Metal workload reuses an untracked attachment across in-flight submissions.

The archived Neo Metal single-queue `compute.light` cases at depths 2, 4, 8, 16, 32 and 64 need recapture. These cases have no readback check, and the archived executor writes to the same untracked destination across in-flight dispatches. The recapture should use matched per-slot buffers, FIFO retirement, and validation of each slot's output.

Archived Vulkan `render.postfx` rows with concurrent submissions on one queue need recapture. Synchronization validation found shared-attachment write-after-write hazards at 1× and 4× MSAA despite matching output CRCs. A fresh paired baseline is needed for comparisons using the corrected attachment dependencies.

## Deploy the site

Bump the version query on changed CSS and JavaScript URLs before deploying UI changes. This lets browsers pick up the new files on the custom domain. From this repository's `gpu-dashboard` branch, run:

```sh
cd dashboard
npx --yes wrangler@4.166.0 pages deploy --branch gpu-dashboard
```

Run the matching and ratio checks with `node --test dashboard/comparison.test.mjs`.

To serve a local copy:

```sh
python3 -m http.server 8891 --bind 127.0.0.1 --directory dashboard/site
```

The local copy also reads the live feed when reachable. Start offline to inspect the bundled snapshot on its own.

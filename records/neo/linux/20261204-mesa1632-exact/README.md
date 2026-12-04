# J700 Mesa #1632 scoped GPU measurements

This Dec 4 run compared [the exact candidate](https://github.com/aurora-silicon/mesa/commit/7edd7c64960b903a4cc99fb6f1e942fe749532db) to [its matched base](https://github.com/aurora-silicon/mesa/commit/4b45185f7f1268301a9fd8a0799b4dfcd43327c6) at GPUBench [`7a0dfcf8`](https://github.com/aurora-silicon/gpubench/commit/7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2). A1 and A2 ran on stock Fedora `7.3.0-41.fc44.aurora.aarch64`. B ran on trial kernel `7.3.0-pr3681-c1fae1db` with feature word `0x397a6001fc07`. Variant v1 uses the unmasked base, v0 uses the base with bit 30 masked, and f1 uses the unmasked candidate.

The official timing verdict is **NOT DECIDED** (kit exit 5). All three arms exited 0, with zero GPU faults and a verified stock return. The feature-bit comparison is **MIXED**. The judge did not qualify the Vulkan controls, which lack the `executor.api` field its qualification requires. The raw rows remain available for inspection and carry no dashboard score. The [separate CTS slice](cts-summary.txt) passed all 155 cases on each of its three Mesa arms, with identical statuses.

On trial arm B, checked D3D11 `compute.light` at depth 1 measured 133.55 µs per submit on f1, 151.98 µs on v1 and 133.20 µs on v0. These are Linux-only observations. The mechanism probes [with timestamps](mech.tsv) and [with timestamps disabled](mechu.tsv) are instrumented separately and remain outside the timing records. A checked native Metal comparison is pending.

The [run list](runs.json) identifies all 72 targeted runs. The [source manifest](sources.tsv) maps all 234 unedited source JSONL files and their SHA-256 digests to the corresponding lines in the published runs. There are 378 timing rows, with the boot arm, round, variant and check phase retained. The original kit verdict SHA-256 is `fd80d5e2857414aba6634d6b115fcd8ade320d54c1b9df67e96ba6c5bc2f8944`.

## Independent replay of the timing qualification

The original sealed judge returned **NOT DECIDED** (exit 5). A separate offline replay of the same sealed A1/B/A2 records returned **PASS** (exit 0) for the Mesa #1632 fix. The original verdict and replay report reproduced byte for byte. All judge self-tests passed with the [replay patch](replay-judge.patch).

The patch accepts older native Vulkan suite rows without an `executor` object. The sealed command logs, native Vulkan binary hash and loaded ICD evidence identify those rows. The four native controls passed the judge's timing criteria, and the exact CTS slice still had 155 matching passing statuses per arm. The D3D11 feature-bit comparison remains **MIXED**. The replay changed no measured values. The published runs retain their original check states and comparison scope.

| Native Vulkan control | Base v1 (µs/submit) | Candidate f1 (µs/submit) |
| --- | ---: | ---: |
| `compute.light` depth 1, checked | 104.694 | 106.203 |
| `compute.light` depth 1, unchecked | 105.080 | 105.955 |
| `render.light kind=tri` depth 8, checked | 28.872 | 28.920 |
| `render.light kind=tri` depth 8, unchecked | 28.754 | 29.066 |

The table uses the median of the two trial-arm rounds for each variant. The replay report SHA-256 is `0c60079e3948a50b901001336bcb72383a26938dee488a5f889aff2e3b9d7097`.

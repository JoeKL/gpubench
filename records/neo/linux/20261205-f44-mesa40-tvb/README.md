# J700 focused TVB captures on signed Fedora Mesa -40

Three targeted Neo blocks used stock Fedora 44 kernel `7.3.0-41.fc44.aurora.aarch64` and GPUBench `7a0dfcf8`. Vulkan loaded the signed Mesa `26.3.0-40.fc44.aurora.aarch64` private ICD at `932669a560f1`. The driver reported that source revision during capture, and the transport hashes matched the exact package library. Both timing blocks and the checked block used a 300 ms warmup and five 250 ms windows with timestamps off.

The saved stock fingerprint, boot ID and reciprocal route matched after the run. PMU stayed at `00`, no GPU faults were recorded, and capture and cleanup both exited zero. The checked block passed all four Vulkan output checks.

Both Linux timing blocks had the same reported median as the October Metal reference at depth 4 for both triangle counts and at depth 1 for 131,072 triangles. These are windowed timing observations. The October Metal record is timing-only and uses GPUBench `3a13953`. The three Linux records are selectable and carry no default comparison score.

| Block | Run ID | Rows | Verified | Original JSONL SHA-256 |
| --- | --- | ---: | ---: | --- |
| [timing-block-1](timing-block-1/results.jsonl) | `neo/vulkan/2026-12-05T15:28:00Z` | 4 | 0 | `fb621e69f7a106a4aa6a2f9d53c174e4230663cf47c54d94218ac44d6deef438` |
| [timing-block-2](timing-block-2/results.jsonl) | `neo/vulkan/2026-12-05T15:28:07Z` | 4 | 0 | `43fa98f2727b5d8ec4dbb23ff0db9629c4cca7428f3d88cb57b168557b093b25` |
| [checked](checked/results.jsonl) | `neo/vulkan/2026-12-05T15:28:13Z` | 4 | 4 | `d7b04e9ebb1a225f5a8f3e54f0130ffffbc866cf594f82cc9ad5251107cc2c89` |

Each block's verification file contains the original invocation-file hashes in capture order.

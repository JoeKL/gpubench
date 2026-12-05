# J700 focused native OpenGL fill on signed Fedora Mesa -40

The three Neo blocks used stock Fedora 44 kernel `7.3.0-41.fc44.aurora.aarch64`, GPUBench `7a0dfcf8`, and a private native OpenGL overlay from signed Fedora Mesa `26.3.0-40.fc44.aurora.aarch64` at `932669a560f1`. The loaded EGL and Gallium libraries matched transport hashes. All invocations used 300 ms warmup, five 250 ms windows, and the stated queue depths. Stock, boot ID, PMU, reciprocal route and cleanup receipts passed, with no GPU faults.

Both timing blocks recorded lower medians than the October Metal observations at the same resolution, queue depth and window settings. They showed repeat spread. The historical Metal result uses GPUBench `3a13953` and has no output checks. These rows are selectable in the dashboard and carry no default comparison score.

| Fill case | Timing block 1, µs/submit | Timing block 2, µs/submit | October Metal, µs/submit |
| --- | ---: | ---: | ---: |
| 720p, depth 4 | 238.778 | 261.506 | 303.767 |
| 1080p, depth 2 | 527.426 | 559.284 | 642.673 |
| 1080p, depth 4 | 526.316 | 570.776 | 652.741 |
| 2160p, depth 4 | 2155.172 | 2314.815 | 2659.575 |

The separate checked block passed all four output checks. At 1080p depth 4, CRC `35c255bd` differs from the expected-image CRC `ec66fc8f` and the image passed the pinned OpenGL executor's per-channel tolerance.

| Block | Run ID | Rows | Verified | Original JSONL SHA-256 |
| --- | --- | ---: | ---: | --- |
| [timing-block-1](timing-block-1/results.jsonl) | `neo/gl-native/2026-12-05T15:31:03Z` | 4 | 0 | `ca8df68819dc43dfb19923b6f40038ba31e70f206e74e8c441f7ced0aba8efb4` |
| [timing-block-2](timing-block-2/results.jsonl) | `neo/gl-native/2026-12-05T15:31:13Z` | 4 | 0 | `01e153d309058dd0f023d9699528f53e7f9c891864651eb23645f050ddee36f7` |
| [checked](checked/results.jsonl) | `neo/gl-native/2026-12-05T15:31:23Z` | 4 | 4 | `f9974f6e8ae3a291152cab747d0bb9306a3d43d9b8f3e603c6c4b643af037f49` |

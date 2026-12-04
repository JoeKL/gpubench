# J516s full-clock Linux GPUBench baseline

J516s MacBook Pro with Apple M3 Pro (G15S B1), captured on 2026-12-04. GPU DVFS reached the S8 limit (1380 MHz) before the benchmark. The boot log recorded no subsequent S1 clamp. S8 is the permitted ceiling; the GPU can vary its operating frequency.

| Component | Revision |
| --- | --- |
| Linux | [cf66a34212f5](https://github.com/aurora-silicon/linux/commit/cf66a34212f5891484c9ba6cd062e03dfa7b0ec7), `7.3.0-j516s-hvmain+` |
| Aurora | [2cf23900](https://github.com/aurora-silicon/aura/commit/2cf23900914a36d3f702e3c45540276f77d904d8), `1.0.0b19-40-g2cf23900` |
| Stock Mesa and Vulkan packages | `1:26.3.0_devel.202611150611.d4ad4a4dce6-1`, [d4ad4a4dce6](https://github.com/aurora-silicon/mesa/commit/d4ad4a4dce6d1d23ecd897d6d73fadf9ab618614) |
| GPUBench | [7a0dfcf8](https://github.com/aurora-silicon/gpubench/commit/7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2), `GB_VERIFY=1` |

Vulkan completed all 111 standard configurations, with 104 passing output checks and seven exemptions. Stock Borealis lacks Vulkan acceleration structures and ray queries, so 98 ray-tracing configurations have explicit unsupported skips. Native OpenGL and Zink each completed 43 configurations, with 22 verified, three exempt and 18 timing-only. The capture recorded no new GPU faults. Stock `7.3.0-f3822` and the original boot-file hash were verified after the run.

The raw records retain the runner's `m3-pro` label. The dashboard lists the same Mac under `j516s` and retains the earlier stock-kernel records. The Vulkan dashboard projection recovers omitted RT sweep tags and timestamp modes from the [verified execution plan](rt-plan.txt). The original JSONL remains byte-identical. This Linux capture precedes the same-suite native Metal baseline.

| API | Dashboard run ID | Rows | Original JSONL SHA-256 |
| --- | --- | ---: | --- |
| [vulkan](vulkan/results.jsonl) | `j516s/vulkan/2026-12-04T20:27:20Z` | 209 | `0cb38e07c0c63823a0acc5ca97ac2673d43e8199411b325b7e611e3dbdc03ba0` |
| [gl-native](gl-native/results.jsonl) | `j516s/gl-native/2026-12-04T20:32:16Z` | 43 | `e4b72c2b44815ec3d5ddd25810eebe4726bc6ffbab8d9522cb5eb09e19455954` |
| [gl-zink](gl-zink/results.jsonl) | `j516s/gl-zink/2026-12-04T20:33:21Z` | 43 | `edb7d34994b1116243955e9be82ee4f78f5f0dedfb581ade2347d6e97bcd2414` |

# J773g stock RGBA32F at 1080p

These two records cover `compress.bw` with RGBA32F, 1920×1080, and single-queue depth 4 on Apple M4 G16G B0. The runs used stock `7.3.0-j773g-w4248`, Mesa `d4ad4a4dce`, and GPUBench `7a0dfcf8`, with 300 ms warmup and five 250 ms windows. The boot did not change and the GPU fault, recovery and hang-kill deltas were zero.

The Vulkan row passed its inline output check with CRC `b6c2cef0`. The OpenGL timing row retains its original unchecked state. A separate seed-zero readback at the same resolution matched the CPU reference CRC `388d90ab`. A same-suite 1080p Metal reference is unavailable. Both records are selectable in Run Records.

| API | Run ID | Original JSONL SHA-256 |
| --- | --- | --- |
| [gl-native](gl-native/results.jsonl) | `m4-mini/gl-native/2026-12-05T17:46:28Z` | `42e6714037ff6592491ce664c6ac26ba4f128a1f2af0483d08804d8d0369e440` |
| [vulkan](vulkan/results.jsonl) | `m4-mini/vulkan/2026-12-05T17:46:28Z` | `d915994182a37a47c1ef28aa0a24564bd1f1835657a11631d3574a10cac0c3f4` |

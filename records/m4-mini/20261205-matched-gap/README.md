# J773g matched GPUBench Vulkan, native OpenGL and Metal

Stock J773g / Apple M4 (G16G B0), GPUBench `7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2` on all arms. Linux used `7.3.0-j773g-w4248` with stock Borealis/native Mesa `d4ad4a4dce`. Native Metal used macOS 27.2 `26B123`. All throughput measurements used 300 ms warmup and five 250 ms windows at the stated single-queue depth. The Linux GPU fault, recovery and hang-kill counter deltas were zero.

| Case | Linux median (range), µs/submit | Metal median (range), µs/submit |
| --- | ---: | ---: |
| Vulkan `compute.light` d64 | 20.3699 (20.3368–20.6050) | 19.2901 (19.1806–19.3140) |
| Native OpenGL `compress.bw`, RGBA32F 2560×1440 d4 | 1322.7513 (1302.0833–1336.8984) | 181.6860 (181.5541–181.6860) |
| Vulkan `compress.bw`, same settings | 1315.7895 (1308.9005–1322.7513) | 181.6860 (181.5541–181.6860) |
| Vulkan `render.tvb`, 131,072 triangles d4 | 16666.6667 (15625.0000–16666.6667) | 9615.3846 (9615.3846–10000.0000) |

The historical Vulkan `compute.light` result was 35.2609 µs/submit. Its new pacing is 5.6% slower than fresh Metal. Both executors matched their output oracles, with different accumulated observation CRCs. The unmodified OpenGL executor provides timing for RGBA32F. A separate fixed-seed readback used the same GL shaders and matched the CRC of Metal and an independently generated CPU image at `87c97823`. No timing from the readback build is used in the comparison. The Vulkan RGBA32F timed GPU interval was 1306.833 µs, compared with 487.3333 µs for Metal. Close Vulkan and GL throughput puts the next diagnostic on the shared RGBA32F render/write and sample passes. The TVB reference checks passed on both APIs, with the Vulkan floating-point output accepted by the suite's tolerance rather than a byte-exact CRC match.

The macOS one-shot returned to the Aura proxy. The first RAM-only saved-boot attempt stopped at NVMe readiness before handoff. A verified M5 Left-front VDM reset and the hash-checked stock kit restored boot `02617363-33b5-4cec-a95a-3161ead07f29`. Both boot selectors report Trace. Boot files and kernel/module identities matched, and Neo's Back Middle command route was verified. Follow-up Linux runs used that same restored boot with zero new failures. The retired watchdogs and target staging were cleaned up.

The Vulkan and Metal RGBA32F timing executors validate opacity and nonblank output. The separate seed-0 OpenGL readback provides the fixed-frame CRC evidence. The dashboard retains the OpenGL timing row’s original unchecked state.

[Original invocation hashes](sources.tsv) · [Fixed-frame readback](gl-fixed.stderr)

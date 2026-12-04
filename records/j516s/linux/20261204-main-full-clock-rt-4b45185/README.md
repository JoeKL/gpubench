# J516s full-clock Vulkan RT on Borealis aurora-wip

J516s MacBook Pro with Apple M3 Pro (G15S B1). The trial used [Linux main cf66a34212f5](https://github.com/aurora-silicon/linux/commit/cf66a34212f5891484c9ba6cd062e03dfa7b0ec7), kernel `7.3.0-j516s-hvmain+`, and Aurora Stage 2 `1.0.0b19-40-g2cf23900` per the owner's boot receipt. DVFS unlocked to the S8 ceiling (1380 MHz) before the benchmark. The boot log showed no subsequent clamp.

GPUBench [`7a0dfcf8`](https://github.com/aurora-silicon/gpubench/commit/7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2) ran the 81 default RT invocations across 21 chunks. All **98 configurations completed**, including 65 scenes with passing CPU-reference output checks. Two scenes passed with differences within GPUBench's tolerance. Raw line 9 (Extreme) recorded two sample and four ray differences. Raw line 80 (4,096-instance sweep) recorded one sample, one ray and one hit difference. The 18 ray-throughput and 15 AS build/refit rows are timing-only. The run recorded zero new GPU faults, recoveries, or hang kills. Stock `7.3.0-f3822` and the original boot-file hash were verified after the run.

The process used [Borealis `4b45185f7f12`](https://github.com/aurora-silicon/mesa/commit/4b45185f7f1268301a9fd8a0799b4dfcd43327c6) through `VK_DRIVER_FILES`. The loaded ICD advertised acceleration structures, ray queries and ray-tracing pipelines. This RT-only record is selectable separately from the [stock Mesa Linux baseline](../20261204-main-full-clock/README.md). The native Metal baseline is pending.

| Artifact | Identity |
| --- | --- |
| Dashboard run | `j516s/vulkan/2026-12-04T20:53:22Z` |
| [Original results](results.jsonl) SHA-256 | `2fec447be4ab949e80cb8b2c92c3a5ed58e94ea88c78a8f19156eb9717ec9bec` |
| ICD library SHA-256 | `e7411a7f6d1d6f78e0428d192da0a936fc8366b087feb250b823f36ae564bbc2` |
| ICD library ELF build ID | `3846bf2e189ecefe99c53bcb8ba8df023869d56f` |
| RT executor SHA-256 | `a7693a54d9a867112a1efead4786239e264782310a755e8bcec6cafe979e98bd` |

The archived metadata retains the runner's device label `m3-pro`. The dashboard identifies the same machine as `j516s`. The [RT plan](rt-plan.txt) was verified against all logged commands. The original metadata, results and runner log are unchanged.

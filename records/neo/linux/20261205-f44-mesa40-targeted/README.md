# J700 focused GPUBench captures on signed Fedora Mesa -40

This Neo capture used Fedora Linux 44 stock kernel `7.3.0-41.fc44.aurora.aarch64` and GPUBench `7a0dfcf8`. The Vulkan and native OpenGL processes loaded the per-process Mesa `26.3.0-40.fc44.aurora.aarch64` overlay at `932669a560f1`. The two RPM hashes matched the signed Fedora package manifest. Stock before and after matched byte for byte, the PMU counter stayed at `00`, and the run and cleanup exited zero with no GPU faults.

Vulkan covers two depth-1 `rt.asbuild kind=tlas build=fasttrace` rows (256 and 65,536 triangles) and one checked `rt.scene` row (Medium, depth 1, CRC `7242d0b0`). Its historical Metal TLAS references are timing-only and use an older suite. Native OpenGL covers 1080p `render.postfx` with 4× MSAA at depths 1 and 2, both verified with CRC `9d7ff6f3`. There is no matched native Metal result for those configurations on Neo. The focused records are selectable and carry no default comparison score.

| API | Run ID | Rows | Verified | Original JSONL SHA-256 |
| --- | --- | ---: | ---: | --- |
| [vulkan results](vulkan/results.jsonl) | `neo/vulkan/2026-12-05T15:15:45Z` | 3 | 1 | `16fb86f8d0ad6f49a9d0ed88c66c7457a409617567d7395863099858e52dbe41` |
| [gl-native results](gl-native/results.jsonl) | `neo/gl-native/2026-12-05T15:15:54Z` | 2 | 2 | `d0e396e58d46345ede06024f4fc27e08ffe49794b3fc6b8e55b385183cb6a149` |

The verification files preserve the individual source hashes and order, RPM hashes and stock receipt digest.

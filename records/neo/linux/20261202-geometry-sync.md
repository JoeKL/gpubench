# Neo Vulkan geometry and queue synchronization ABBA

J700 Apple A18 Pro (G17P B1), Fedora 44 kernel `7.3.0-41.fc44.aurora.aarch64`, GPUBench `7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2`. Stock Mesa `d4ad4a4dce` is arm A. The isolated source-built ICD at freeze commit `d1c183b2c39e8be2a5ffd3b99c350c241b793725` is arm B.

Each block ran 1080p `render.heavy kind=geom` at depths 1, 4 and 8 using one queue, plus `sync.signal kind=queue` at depth 2 with binary and timeline semaphores. All 20 output checks passed. Both stock and partner handback passed and the fault check reported zero GPU faults.

| Case | Depth | Metric | Stock A | Frozen B |
| --- | ---: | --- | ---: | ---: |
| 1080p geometry | 1 | µs per submit | 1033.058 | 1033.058 |
| 1080p geometry | 4 | µs per submit | 853.242 | 546.449 |
| 1080p geometry | 8 | µs per submit | 853.242 | 545.851 |
| Binary semaphore | 2 | µs per hop | 15.206 | 15.481 |
| Timeline semaphore | 2 | µs per hop | 18.599 | 16.246 |

Values are medians across the two blocks per arm. The geometry values use the pass without GPU timestamps. Raw records also retain the separate timestamped pass and its GPU metrics. The four blocks are selectable measured records and are excluded from the default Metal comparison. The [source manifest](20261202-geometry-sync-sources.tsv) gives the original input hashes.

- [Block 1, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-geometry-sync-b1)
- [Block 2, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-geometry-sync-b2)
- [Block 3, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-geometry-sync-b3)
- [Block 4, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-geometry-sync-b4)

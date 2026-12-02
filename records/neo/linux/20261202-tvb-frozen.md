# Neo Vulkan TVB on frozen Mesa

J700 Apple A18 Pro (G17P B1), Fedora 44 kernel `7.3.0-41.fc44.aurora.aarch64`, GPUBench `7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2`. This ABBA compares installed Mesa `d4ad4a4dce` with an isolated source-built ICD from freeze commit `d1c183b2c39e8be2a5ffd3b99c350c241b793725`. Each block ran `render.tvb` at three triangle counts (8,192, 32,768, 131,072) and depths 1 and 4 in one queue. Each invocation used a 300 ms warm-up and five 250 ms windows per timing pass. All 24 output checks passed. The run returned to verified stock with zero GPU faults.

At 131,072 triangles and depth 1, both arms measured 35.714 ms per submit. At depth 4, untimed throughput moved from 35.714 to 19.231 ms per submit. The separate timestamped pass measured 35.714 ms per submit in both arms at both depths. The numerical match to the [archived 19.231 ms Metal result](../macos/20261023-25G83) is historical context because that record uses suite `3a13953`.

The dashboard lists the four blocks as targeted records and excludes them from default Metal comparisons. The [source manifest](20261202-tvb-frozen-sources.tsv) gives the hashes of the original JSONL inputs. Each block file concatenates the three original inputs in invocation order.

- [Block 1, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-tvb-frozen-b1)
- [Block 2, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-tvb-frozen-b2)
- [Block 3, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-tvb-frozen-b3)
- [Block 4, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-tvb-frozen-b4)

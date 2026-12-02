# Neo Direct3D targeted ABBA

J700 Apple A18 Pro (G17P B1), Fedora 44 kernel `7.3.0-41.fc44.aurora.aarch64`, GPUBench `7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2`. Arm A used installed Mesa `d4ad4a4dce`. Arm B used the isolated source-built ICD from frozen Mesa `d1c183b2c39e8be2a5ffd3b99c350c241b793725`. Native DXVK 3.2 and native vkd3d-proton 3.2.0 build `71cae091b06571e` stayed fixed within each API and across both Mesa arms.

Each workload ran in A–B–B–A order with five throughput and five timestamped windows, a 300 ms warm-up, and output verification. The ALU windows were 500 ms. The fill and light compute windows were 250 ms. The ALU capture produced eight checks at depths 1 and 4. The second capture produced eight fill checks at depths 1 and 4 and four light compute checks at depth 1. All 20 checks passed. Both captures verified stock and cable handback and recorded zero GPU faults.

| Case | Depth | Stock block medians (µs per submit) | Frozen block medians (µs per submit) |
| --- | ---: | ---: | ---: |
| D3D11 compute ALU | 1 | 1,915.71, 2,369.67 | 1,333.33, 1,340.48 |
| D3D11 compute ALU | 4 | 1,908.40, 2,272.73 | 1,165.50, 1,165.50 |
| D3D11 1080p fill | 1 | 1,077.59, 1,111.11 | 737.46, 739.64 |
| D3D11 1080p fill | 4 | 899.28, 1,091.70 | 602.41, 639.39 |
| D3D12 light compute | 1 | 176.30, 173.73 | 176.06, 175.19 |

Each selectable record preserves one workload and ABBA block. The [source manifest](20261202-d3d-targeted-sources.tsv) records hashes of the original JSONL files. The default full-suite projection continues to use its existing records. Score these targeted rows separately after a checked, same-suite native Metal capture supplies matching workloads, parameters and depths.

- [D3D11 ALU block 1, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d11-alu-abba-b1)
- [D3D11 ALU block 2, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d11-alu-abba-b2)
- [D3D11 ALU block 3, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d11-alu-abba-b3)
- [D3D11 ALU block 4, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d11-alu-abba-b4)
- [D3D11 fill block 1, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d11-fill-abba-b1)
- [D3D11 fill block 2, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d11-fill-abba-b2)
- [D3D11 fill block 3, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d11-fill-abba-b3)
- [D3D11 fill block 4, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d11-fill-abba-b4)
- [D3D12 light compute block 1, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-light-abba-b1)
- [D3D12 light compute block 2, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d12-light-abba-b2)
- [D3D12 light compute block 3, arm B](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-d3d12-light-abba-b3)
- [D3D12 light compute block 4, arm A](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-light-abba-b4)

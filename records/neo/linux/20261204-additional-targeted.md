# Neo long-window and translator controls

The records preserve three separately checked experiments. The TVB and geometry run compares only Linux ICDs at matched longer windows. Mesa #1498 is a null control. The vkd3d placement experiment holds the kernel and Mesa fixed while varying translator libraries.

The placement candidate improved the two matched Linux blocks from about 176.74 and 177.24 µs to 155.82 and 155.81 µs. The separate Aurora translator arm measured 142.78 µs. Scoring against native Metal awaits comparable checked measurements.

[Original result hashes](20261204-additional-targeted-sources.tsv)

- [neo/vulkan/2026-12-02T07:43:09Z](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-tvb-long-b01) · tvb-long frozen
- [neo/vulkan/2026-12-02T07:43:47Z](20261202-7.3.0-41.fc44.aurora.aarch64-fc2bd32-tvb-long-b02) · tvb-long current
- [neo/vulkan/2026-12-02T07:44:25Z](20261202-7.3.0-41.fc44.aurora.aarch64-fc2bd32-tvb-long-b03) · tvb-long current
- [neo/vulkan/2026-12-02T07:45:03Z](20261202-7.3.0-41.fc44.aurora.aarch64-d1c183b-tvb-long-b04) · tvb-long frozen
- [neo/vulkan/2026-12-02T22:43:27Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b01) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T22:43:32Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b02) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:43:36Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b03) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:43:41Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b04) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T22:43:46Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b05) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T22:43:51Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b06) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:43:55Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b07) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:44:00Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b08) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T22:44:05Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b09) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T22:44:10Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b10) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:44:14Z](20261202-7.3.0-41.fc44.aurora.aarch64-1e9b58e-mesa1498-control-b11) · mesa1498-control head1498
- [neo/vulkan/2026-12-02T22:44:19Z](20261202-7.3.0-41.fc44.aurora.aarch64-725f2ab-mesa1498-control-b12) · mesa1498-control base1498
- [neo/vulkan/2026-12-02T08:46:27Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b01) · d3d12-placement control
- [neo/d3d12/2026-12-02T08:46:30Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b02) · d3d12-placement kit
- [neo/d3d12/2026-12-02T08:46:33Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b03) · d3d12-placement stock
- [neo/d3d12/2026-12-02T08:46:37Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b04) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:46:40Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b05) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:46:43Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b06) · d3d12-placement stock
- [neo/d3d12/2026-12-02T08:46:46Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b07) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:46:49Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b08) · d3d12-placement stock
- [neo/d3d12/2026-12-02T08:46:52Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b09) · d3d12-placement stock
- [neo/d3d12/2026-12-02T08:46:56Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b10) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:46:59Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b11) · d3d12-placement aurora
- [neo/d3d12/2026-12-02T08:47:02Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b12) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:47:05Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b13) · d3d12-placement cand
- [neo/d3d12/2026-12-02T08:47:08Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b14) · d3d12-placement aurora
- [neo/d3d12/2026-12-02T08:47:18Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b21) · d3d12-placement kit
- [neo/vulkan/2026-12-02T08:47:21Z](20261202-7.3.0-41.fc44.aurora.aarch64-d4ad4a4-d3d12-placement-b22) · d3d12-placement control

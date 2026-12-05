# J773g GPUBench Wave 3 compute chain

The m4-mini Vulkan feed at `a33edb200bc0` had no row for `compute.chain` with `mode=single_cb`, `passes=16`, `size=small`, queue depth 4. This capture fills that single Wave 3 plan row.

- J773g Apple M4 (G16G B0), saved kernel `7.3.0-j773g-w4248`, boot `17af5e42-e7ad-4e64-9d3a-3041df21f98b`.
- GPUBench source `7a0dfcf80cb1a186ad552d9a754f5dd7e61d19c2`. The AArch64 release executor was cross-built on Mini from the pinned source archive.
- Stock Borealis Mesa `d4ad4a4dce`. The Vulkan loader selected `/usr/lib/libvulkan_asahi.so`, build ID `9259abbdd791ff7c71ff36e7ca572738da023759`. The stock library and manifest hashes matched before and after.
- The GPU result and independently repeated CPU reference matched CRC `565ba704` across the 1,024-word output. The five uninstrumented windows measured 46.1425 µs/submit median, with samples ranging from 45.5705 to 46.4080 µs/submit. The timed pass had a 16.625 µs median GPU interval.
- Zero new GPU, render, or compute failures, recoveries, or hang kills. The kernel journal had no new matching fault messages. J773g kept the same boot, and target staging was removed.
- The original `results.jsonl` SHA-256 is `bf91fd68261dfca6cce6b3c259e2e722258e9e38965fa909130c68f0bae7fbda`.

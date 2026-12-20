# CPU direct/Gaussian selector controls

The original `../interval_reference/` is preserved. These eight binaries vary only the direct-list capacity, dispatch threshold and reported `direct_limit`. All exact arithmetic, factor preparation, target gates, witness persistence and timing boundaries remain unchanged. The library and 256-bit header are byte-identical to the original reference.

`interval_{tigerlake,broadwell}_limit{128,512,2048,8192}` use `g++ -O3 -std=c++17 -pthread -march=<architecture> -DDIRECT_LIMIT=<limit>u`. Full commands and binary/source hashes are in `manifest.json`; the source SHA256 is `7c61a93c6c995be8077064a6d5c6a97c0f62cd5ba68747988d8b987b62992375`.

All builds and controls ran on CPU0 under a 1 GiB memory cap. No timed corpus, GPU or remote job was started. Each binary's tiny-domain selftest output exactly matches the original reference (`4c71d4c07b4d4e76b341ea5bb035b5e19575c8f342093fdc41fd9ee7690aff32`), whose independent oracle already checked 252 cases. Expanded-capacity controls exercise the actual direct helper at `limit` and `limit+2`: the 3/4/5 positive pair and a separate target `5+2^64` must both survive the low64 hash with their distinct labels. `limit+3` must reject before enumeration. These are explicitly synthetic controls, not cuboids.

Run each binary on the same contiguous corpus with `--body-min 9007199254740992`. Report the best **tested** CPU selector; this limited sweep cannot establish an optimal CPU algorithm. Across selectors, completed input endpoints/counts, whole-x exclusions and full leg counts must agree. Direct/Gaussian counts, representation counts and false modular probes can legitimately differ because the algorithms perform different work. Compare those internal counters only within a fixed selector.

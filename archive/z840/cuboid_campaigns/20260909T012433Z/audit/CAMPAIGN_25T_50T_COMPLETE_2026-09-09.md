# 25T–50T campaign completed; 50T–75T successor launched

Campaign `20260906T011140Z` completed its requested interval with **12,500,000,000,000 odd inputs**, **29,573 completed jobs**, **two modular probes**, and **zero verified perfect cuboids or pending candidate alerts**. Its last accepted completion was **2026-09-09 01:16:45 UTC** (September 8, 8:16:45 p.m. Central). The ledger has no unfinished jobs or coverage gaps.

The exact interval was `25,000,000,000,001 <= odd x < 50,000,000,000,001`. The last checked odd value was `49,999,999,999,999`; the reported numeric frontier is 50T. Search scope retains the configured body-diagonal threshold `2^53` and the production engine's proved reductions. This is completion of that specified search domain; it does not independently reproduce the earlier published searches whose bounds the campaign uses.

The campaign started September 6 at 01:55:25 UTC and finished after **71 hours, 21 minutes, 20 seconds**, including interruptions, testing, and hardware changes. Two modular probes are not two perfect cuboids. Their retained exact-check evidence is part of the completion archive.

| Worker group | Credited odd inputs |
|---|---:|
| Three V100 GPUs | 5,668,673,381,499 |
| RTX 5070 Ti | 3,110,726,288,555 |
| RTX 3050 Laptop | 694,863,119,230 |
| Quadro P600 | 89,280,274,180 |
| Eight rental workers, before disconnection | 2,936,456,936,536 |
| **Total** | **12,500,000,000,000** |

The read-only completion audit checked exact interval adjacency, counts, each selected attempt's receipt, one successful completion event per job, and executable/source/configuration hashes against the corresponding historical build revision. All 18,876 historical receipts and 10,697 receipts under the final identity were attributed. The historical 21 failed attempts, 30 lease expirations, and 27 worker recoveries received no false coverage credit and left no unfinished work. All accepted receipts report zero unresolved flags or fallbacks.

The consistent SQLite backup passed `integrity_check`; both the uncompressed and compressed copies were downloaded and independently hash-verified. **All 29,573 accepted raw logs were found and freshly matched their recorded SHA-256 hashes**, with zero missing files or mismatches. This includes all 6,304 rental logs retained by the home gateway; the rental machine did not need to be contacted. The logs total 86,543,742 bytes and remain on the three trusted machines. Both probe logs were additionally copied into the archive and rechecked with exact Python/GMP arithmetic; both were rejected as perfect cuboids. Hash validation is distinct from rerunning every historical search chunk.

- [Completion archive](../campaigns/20260906T011140Z/archive_20260909/)
- [Ledger and historical receipt audit](../campaigns/20260906T011140Z/archive_20260909/ledger_audit.json)
- [Backup and transfer verification](../campaigns/20260906T011140Z/archive_20260909/transfer_receipt.json)
- [All accepted raw-log hashes](../campaigns/20260906T011140Z/archive_20260909/raw_log_audit.json)
- [Fresh exact verification of both probes](../campaigns/20260906T011140Z/archive_20260909/probes/fresh_exact_verification.json)
- SQLite SHA-256: `b60c84d709c1bd4b522054e2a124b06a2c8a178c29a2f2ffb2a1a1b2cca0670c`
- Compressed SQLite SHA-256: `5646ecba24f8baa1a9930ca2bd0e6e2d2b2e515e686b04759b8efb6697b4a2e1`

Successor campaign **`20260909T012433Z`** covers exactly `50,000,000,000,001 <= odd x < 75,000,000,000,001`, another **12.5 trillion odd inputs**. The boundary is immediately adjacent to the completed interval. It has a new ledger, credentials, checkpoints, alerts directory, manifest, and service names. Old campaign services, including the obsolete rental gateway and rental tunnel, were stopped and disabled after the archive was secured.

The successor uses all six trusted GPUs: three V100s and the P600 on the Z840, the laptop's RTX 3050, and the RTX 5070 Ti on the Zen 5 machine. It retains the approved `math_profiles_20260907` binaries and CPU assistance settings. The coordinator retains the deployed retry-routing fix that prevents oversized work from being repeatedly assigned to a slow device. No new mathematical filter or GPU executable was introduced for this interval.

The initial empty ledger was verified while paused. Configuration review passed 73 checks; installed binaries matched their approved hashes; service files passed the systemd parser on all three hosts. Coordinator and actual HTTP worker protocol controls passed, including disjoint claims, restart recovery, stale completions, failed work, and candidate alert handling. Fresh campaign identity was verified through the collector before the visible Windows command-shell dashboard was opened.

All six workers' first accepted chunks passed an independent audit of actual installed executable/verifier hashes, ledger ownership, raw-log hashes, native summaries, and exact ranges/counts. These first six jobs cover **3,133,295,740 odd inputs**, with zero probes, unresolved flags, or fallbacks. At 01:33:42 UTC the successor had completed 12 jobs and 6,262,834,798 odd inputs, with a continuous frontier of 50,012,525,669,596, no errors, and all six workers active. Initial aggregate throughput was approximately **56.4 million odd inputs/second**, corresponding to about **2 days 14 hours** for the remaining interval if that rate holds.

Independent exact Python/GMP checks, coordinator verification, durable candidate markers, desktop notification, and stopping new claims on candidate review remain enabled. The safety deadline is **2026-09-19 01:27:48 UTC**; it stops new claims and permits in-flight work to drain. The dashboard's ETA uses current worker rates and will change as the interval proceeds. The Matson comparison remains against the published 25T bound; campaign completion percentage starts at zero for the new interval, and the prior two probes remain in the old campaign archive.

- [New campaign manifest](../campaigns/20260909T012433Z/campaign_manifest.json)
- [Preparation review](../campaigns/20260909T012433Z/audit/independent_preparation_review_01.json)
- [Protocol controls](../campaigns/20260909T012433Z/protocol_review.json)
- [Installation checks](../campaigns/20260909T012433Z/audit/installation.json)
- [First accepted receipt from every GPU](../campaigns/20260909T012433Z/audit/first_receipts/result.json)
- [New service health and old service retirement](../campaigns/20260909T012433Z/audit/service_health.json)
- [Visible dashboard launch receipt](../campaigns/20260909T012433Z/audit/dashboard_launch.json)

Reopen the dashboard from the project directory with `./gpu_job.sh --loop --compact`.

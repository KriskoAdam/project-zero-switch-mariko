
> **Corrections 2026-12-28 (alfredo36101, Phase 5 report review):** NFC debug read-all closed debug-only (nfp:dbg>IDebug cmd200>0xfbaf0>0x570c0>0x53850>0x54c18>0x594e0>0x557b0>0x58330>0x5fb00; user stops cmd25, sys cmd106). fsp-srv/csrng = FS.kip1/spl.kip1 in INI1/package2 title 0100000000000819, no own NCAs, also 23.0.0. Probes survived (1-11 on 23.5.0, 1-12 on console listed as 23.6.0 (firmware not in log) babyninja logs now text in website repo); do not say WC-01 survived without reachability evidence. I18N ALL_CODECS_COHERENT not proven ([x29,#0x68] stack arg, save/restore swapped, per-function table). Pasteboard guarded, all 9 null-check incl IsFormatAvailable 0xe174 core_3; core_0 files not identical (hashes differ).

> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# Console tests — WC-01 DNS lab crash probes (2026-12-12 – 2026-12-24)

Consolidated 2026-12-25 by Muse (AI agent) for Adam. This documents the probe
packages, the lab builds sent to the team, and every console test result known
to the project. **Evidence status:** the raw log files (`Simpled.log`,
`Elspeedrunistalog.log`, `Ciberd3log.log`, `Sks.log`) and the lab zips are no
longer in the project workspace; the results below are the summaries recorded
in the project conversation at the time, labelled as summaries. No log lines
are reconstructed. If the team re-uploads the raw `.log` files they should be
added here verbatim. Earlier WC-01 lab evidence (2026-12-11) is in
`reports/wc01-console-tests-2026-12-11/`.

## Probe packages received from the team

- **`js_exploits_probably.zip`** (15,776 B, SHA-256
  `9e62ca382955a316e5fe65bb14d6d67cac737aa486d84d3f39e538683e0d62b7`), received
  from a team member 2026-12-12. Twelve files: `index.html`, `probe-common.js`
  and ten generic WebKit UAF/type-confusion crash probes (01
  detach-during-mutation-callback, 02 detach-during-event-dispatch, 03
  revoked-objecturl-reuse, 04 detached-arraybuffer-race, 05
  iframe-destroy-pending-callback, 06 timer-into-removed-node, 07
  listener-removed-during-dispatch, 08 gc-pressure-stale-reference, 09
  worker-transfer-race, 10 media-element-teardown-race). Nothing
  NetFront/WKC- or Mariko-specific, no memory primitive. `probe-common.js`
  logs numbered checkpoints to an on-screen overlay and to localStorage key
  `probe_last_checkpoint`; reporting was manual (last checkpoint / photo), no
  server beacons in the original.
- **`files.zip`** (4,661 B, SHA-256
  `be2752c4df73191081e690b8d62b353db47166dfd1dd51f5f275b83c6d86fe67`), from
  Arumarine, received 2026-12-13. Four files: `index.html`, `probe-common.js`
  (same logger), `detach-stress.html` (6 pending async operations stacked on
  one iframe, frame removed sync/microtask/macrotask in rotation, 60 rounds)
  and `detach-churn.html` (2,000 iframe create/destroy cycles with a pending
  1 ms timer). The accompanying FrameLoaderClientWKC claim had no attached
  proof and is recorded as a hypothesis only.

## Lab builds sent to the team

- **WC-01 DNS lab v2.7** (2026-12-12): probes 01–10 integrated under menu
  "3. Crash probes", each checkpointing via beacons into `wc01_lab.log`,
  localStorage kept as backup. Repacked build with PDF guide: 141,133 B,
  SHA-256 `9e901aec59f0e9d57df04a50e70f2cbf54f935e890d747e775557419783501aa`.
  Rules: baseline first, one probe at a time in order, stop on crash/freeze,
  report photo + log + model + firmware.
- **WC-01 DNS lab v2.8** (2026-12-13): Arumarine probes added as 11
  detach-stress and 12 detach-churn with beacons; 147,323 B, SHA-256 begins
  `7e0e335e` and ends `ed15c0` (full hash not recorded). Same rules; expected
  both new probes to survive like the first ten.

## Results (summaries recorded at the time)

- **OBSERVED, physical_device — simpled, v2.7, 2026-12-12** (`Simpled.log`,
  three sessions): two full rounds of probes 01–10 survived completely; the
  middle session ran only probes 01, 02, 06 plus serialize/XPath. XPath/
  serialize 6/6 steps OK twice. Probe 10 completed 8 rounds. The applet opened
  via ctest every time; conntest was never queried. **New observation:**
  localStorage checkpoints persist inside the applet across pages; persistence
  across applet close/reboot was not tested. Firmware 23.6.0 per tester
  inventory (not in the log); console model unconfirmed. No crash, no WC-01
  reachability evidence.
- **OBSERVED, physical_device — ciberd3lincu3nt3 (Elspeedrunista), v2.7,
  2026-12-12 17:07–17:13 CET** (`Elspeedrunistalog.log`): baseline OK, XPath
  5/5 steps OK (nodes 4,1,3,4,4), crash probes 01–10 all survived, no crash.
  Firmware 23.5.0 per inventory.
- **OBSERVED, physical_device — ciberd3lincu3nt3, v2.8, 2026-12-13 11:02 CET**
  (`Ciberd3log.log`): baseline + XPath 5/5 only, then the server stopped. No
  crash probes run in this session.
- **OBSERVED, physical_device — ciberd3lincu3nt3, v2.8, 2026-12-13
  13:18–13:22 CET** (`Sks.log`): complete run — baseline, XPath 5/5, probes
  01–10 all survived, probe 11 detach-stress completed all 60 rounds six
  times without a crash. Probe 12 detach-churn was not run.
- **OBSERVED, physical_device — ian_bs, v2.8, 2026-12-24:** standard Mariko,
  firmware 23.0.1: the console repeatedly called `ctest.cdn.nintendo.net` and
  received 200 responses, eShop ended in an error, and joining the network
  prompted a console update instead of opening the test page. No crash probes
  run, no log file. Assessed as partial confirmation that DNS redirection works
  and the console loops on ctest; not a new discovery. Do not retry over
  Christmas was the team instruction; next steps come with the Phase 5 tasks.

Corrected coverage statement (2026-12-13): probes 01–10 survived on
simpled's 23.6.0 and ciberd's 23.5.0; probe 11 so far only on ciberd's
23.5.0; probe 12 had not run anywhere at that time (superseded: later babyninja log listed as 23.6.0 shows probes 1-12 finishing; probe 12 still has no recorded 23.5.0 run, shutdown untested, WC-01 reachability unknown). An earlier same-evening summary claiming
all 12 survived on both firmwares was wrong and must not be used.

## What is missing / not tested

- **NOT TESTED (updated 2026-12-28):** shutdown phase; probe 12 on 23.5.0; WC-01 reachability unknown. Probe 12 did run in babyninja log listed as 23.6.0. any
  probe result on 23.0.1 (ian_bs attempt blocked by the update prompt);
  localStorage persistence across applet close/reboot.
- **Missing evidence files:** raw logs `Simpled.log`, `Elspeedrunistalog.log`,
  `Ciberd3log.log`, `Sks.log` and lab zips v2.7/v2.8 are not in the workspace;
  model/firmware were absent from all logs (firmwares come from the tester
  inventory: simpled 23.6.0, ciberd 23.5.0, Winelciaoo 23.0.1, Valtranx
  22.5.0).
- **Verdict:** no crash or freeze was ever observed in any probe run; every
  completed probe survived. The console tests provide no reachability evidence
  for WC-01 and no vulnerability. Phase 5 Task 2.0 completes the unfinished
  probe coverage under the same lab rules.

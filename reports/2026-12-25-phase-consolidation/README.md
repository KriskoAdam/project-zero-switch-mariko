> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# Phase 1–4 website task consolidation (2026-12-20 – 2026-12-25)

Consolidated 2026-12-25 by Muse (AI agent) for Adam, per his instruction of
2026-12-25. This folder documents everything from the four team task phases run
on the Project Zero Research website (https://project-zero-research.vercel.app/tasks)
that was not yet in [RESEARCH_SUMMARY.md](../../RESEARCH_SUMMARY.md), whose last
consolidation was 2026-12-16. The full team reports live in the website
repository `KriskoAdam/project-zero-website` under `reports/`; exact paths are
given per task below. All Phase 1–4 reports are static analysis; none claims a
runtime vulnerability or jailbreak. The summary verdict is unchanged:
**NO REPRODUCIBLE VULNERABILITY OR JAILBREAK DEMONSTRATED.**

## Phase 1 (2026-12-20, Tasks 1.0–7.0, all submitted by ciberd3lincu3nt3)

- **CONFIRMED, target_artifact_static — DHCP:** LDN 23.6.0 parser reads one byte
  past the declared packet end (minimal case 241 bytes, option 0x35 at the end).
  Verdict `CONFIRMED STATIC DEFECT`; network reachability and runtime impact
  were unconfirmed at that point, path ends in packet rejection.
  Report: website repo `reports/dhcp-vulnerability/DHCP_FINAL_STATIC_ANALYSIS.md`.
- **UNKNOWN — Proxy TLS, Certificate Blocklist, Peer_WKC, IPC, NFC/NFP, I18N:**
  asymmetric curl option setting with possible stale state on handle reuse;
  `serial: null` blocklist entries match by issuer only at matcher level plus a
  callback-entry anomaly at +0x80; Peer_WKC global callback table without a
  concrete lifecycle defect; IPC ACL mapped (systemWeb 44, openWeb 37 services)
  without server binaries; NFC copy guards `length <= 0xd8` without an
  RF/IPC input link; I18N encoder snapshot API without state validation.
  No task was REFUTED.

## Phase 2 (2026-12-21, Tasks 8.0–14.0; 8.0–12.0 ciberd3lincu3nt3, 13.0–14.0 Johnny)

- **UNKNOWN — DHCP network reachability** at that point; **WITHIN_ALLOCATION**
  for the allocation bounds (the one-byte read does not cross the physical
  allocation boundary).
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

- **CALLBACK_MISMATCH — certificate blocklist callback:** the registered
  callback entry is offset +0x80 into the matcher function.
- **UNKNOWN — Peer_WKC lifecycle/ownership, IPC command/authorization mapping,
  NFC/NFP input reachability** (the NFC Task 13 report is also in this repo at
  `reports/2026-12-20-task13-nfc-reachability/`).
- **INVARIANTS_VALIDATED — I18N encoder state invariants.**

## Phase 3 (2026-12-22, Tasks 1.0–7.0; Johnny 1.0/2.0/5.0/7.0, rubent 3.0/4.0/6.0)

- **HANDLE_ORIGIN_RESOLVED — DHCP:** descriptor is a BSD BPF fd from
  `/dev/bpf<N>` (`nn::dhcps::detail::BpfManager`) bound to the LDN interface via
  `BIOCSETIF` with a 15-instruction BPF filter; the DHCP server activates on
  retail HOS 23.6.0 when hosting a local wireless multiplayer session, so the
  reachability chain is closed. The one-byte read stays within the 4096-byte
  buffer and the packet is rejected.
  Report: website repo `reports/dhcp-descriptor-origin/DHCP_DESCRIPTOR_ORIGIN.md`.
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

- **CALLBACK_EFFECT_CONFIRMED — certificate callback:** the +0x80 interior
  entry (23.0.0 and 23.5.0) cannot execute the intended matcher logic under the
  standard ABI; runtime crash vs blocklist skip was undecided statically.
  Report: `reports/cert-callback-invocation/CERT_CALLBACK_INVOCATION_EFFECT.md`.
- **UNKNOWN — Peer_WKC:** provider is `webkit_wkc.nro` for four of five tables;
  table construction via CFI veneers unresolved.
- **UNKNOWN — IPC:** value 7 in systemWeb is the HIPC transport message type
  (ControlWithContext), not a CMIF command ID — the earlier interpretation is
  refuted. Full client map and server binaries were missing.
- **EXTERNAL_INPUT_CONFIRMED — NFC:** physical NTAG215 data reaches the copy
  wrappers, bounded by caps 0xd8/0x21c and state gates.
- **INVARIANTS_VALIDATED — I18N decode:** capacity checks dominate all store
  operations; 23.6.0 peer_wkc byte-identical to 23.5.0 for the decode peer.
- **UNKNOWN — Proxy TLS stale state:** asymmetry confirmed, but no retail
  caller, sticky semantics or HTTPS proxy use in retail proven.

## Phase 4 (completed by 2026-12-25, reports dated 2026-12-22; Johnny 1.0–2.0, rubent 3.0–7.0)

- **NO_IMPACT — DHCP OOB read consequence (Task 1.0, Johnny):** the byte past
  the declared end reads zero from the zeroed buffer, the sender cannot control
  it, and for every value 0x00–0xFF the parser rejects the packet and clears the
  byte. A 283-byte trigger frame from any LDN-segment sender passes the BPF
  filter; consequence is silent rejection. Adjacent Ethernet/IPv4/UDP handlers
  have no similar mismatch. Residual: auxiliary routine `0xa5520` reachability
  UNKNOWN. The DHCP line is closed benign.
  Report: `reports/dhcp-oob-consequence/DHCP_OOB_CONSEQUENCE.md`.
- **UNKNOWN — BrowserDll callback registration sweep (Task 2.0, Johnny):** the
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

  cert blocklist callback +0x80 mismatch is confirmed in both 23.0.0 and
  23.5.0, but (1) the `SSL_CTX_set_verify` mode argument (w1) is still unknown —
  if `SSL_VERIFY_NONE`, the callback is never invoked and the defect is inert;
  (2) other NRO-internal callback registrations were never enumerated directly
  in the binary (this report synthesizes prior reports), so SYSTEMATIC vs
  ISOLATED is undecidable. If invoked, most likely outcome is a crash; secondary
  possibility is a swallowed fault skipping the blocklist check. This is the
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

  only genuinely open security-relevant line.
  Report: `reports/browserdll-callback-sweep/BROWSERDLL_CALLBACK_SWEEP.md`.
- **TABLE_LITERAL_RECOVERED — Peer_WKC table construction (Task 3.0, rubent):**
  tables are constructed and registered by the host applets (systemWeb/openWeb),
  core_3 is the shipping variant; the Phase 3 "relocation slots" are refuted as
  dynsym/rela metadata. No heap context pointers, so no ownership/UAF
  obligation. Pasteboard is registered by neither applet; other hosts and
  null-dispatch reachability remain open.
  Report: `reports/peer-wkc-table-construction/PEER_WKC_TABLE_CONSTRUCTION.md`.
- **PARTIAL_MAP — IPC acquisition completion (Task 4.0, rubent):** client
  acquisition survey complete for all 81 ACL entries, build-stable; value 7
  resolved at two different benign sites. 39 of 45 services resolve to a
  build-matched 23.6.0 server; per-command dispatch/authorization decode of
  those 39 servers is not done, and `fsp-srv`/`csrng` servers are absent at
  every build (hard blocker). No authorization defect demonstrated.
  Report: `reports/ipc-acquisition-completion/IPC_ACQUISITION_COMPLETION.md`.
- **BOUNDED_CONSUMERS — NFC application area consumers (Task 5.0, rubent):**
  every consumer reads a fixed offset or caps at 0xd8; no tag-controlled
  length/offset; gated by mounted flag and access-ID match. Residuals:
  `nfp:dbg`/`nfp:sys` dispatch trees, numeric command IDs, commands beyond
  idx 14–28. Report: `reports/nfc-application-area-consumers/NFC_APPLICATION_AREA_CONSUMERS.md`.
- **STATE_COHERENT — I18N stateful codec state (Task 6.0, rubent):** ISO-2022-JP
  live state is ~15 bytes inline and the 64-byte checkpoint is a complete
  superset; ESC/SO/SI map to U+FFFD so web content cannot inject designation
  shifts via the encode peer. Scope 23.0.0/23.5.0 only; other codecs not
  exhaustively traced; 23.6.0 BrowserDll absent.
  Report: `reports/i18n-stateful-codec-state/I18N_STATEFUL_CODEC_STATE.md`.
- **NO_RETAIL_CALLER — proxy preference caller hunt (Task 7.0, rubent):**
  `verifyProxyCert(false)` and `setProxyRootCAFile()` have no retail caller;
  retail `setProxy` leaves verification enabled. Sticky wkc_curl options are
  real but retail-unreachable. Side finding: prior reports used a −0x80
  ELF/NRO address convention, so the cert callback must be re-derived under one
  explicit NRO-VA convention in Phase 5 to exclude a convention artifact.
  Report: `reports/proxy-preference-caller-hunt/PROXY_PREFERENCE_CALLER_HUNT.md`.

## Net state after Phase 1–4

- **Closed / negative:** DHCP (reachable, NO_IMPACT), Proxy TLS
  (NO_RETAIL_CALLER), Peer_WKC ownership (host literals, no context pointers),
  NFC consumers (BOUNDED), I18N (INVARIANTS_VALIDATED + STATE_COHERENT).
- **Partially closed:** IPC (client map complete, server authorization decode
  outstanding).
- **Open:** cert blocklist callback +0x80 (mode argument, systematic vs
  isolated, 23.6.0 presence), WC-01 runtime reachability and unfinished console
  probes (see [CONSOLE_TESTS.md](CONSOLE_TESTS.md)), missing artifacts
  (unpacked 23.6.0 BrowserDll/applets, `fsp-srv`/`csrng` servers, runtime
  traces, debug symbols).
- **Phase 5** tasks on the website /tasks page follow exactly these open
  questions.

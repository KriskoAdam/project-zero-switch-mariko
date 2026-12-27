> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# D3 — CertBlocklist ABI, Serial Semantics, and TLS Callback

**Date:** 9 December 2026
**Status:** static paths revalidated; requested observed TLS result remains **NOT TESTED — BLOCKER**.
**Jailbreak status:** **NO JAILBREAK DEMONSTRATED.**

## Executive result

This review independently confirms the argument transformation in the available systemWeb and `webkit_wkc` artifacts for HOS 23.0.0 and 23.5.0. systemWeb supplies two data pointers. The `WKCWebKitSSLRegisterBlackCert` thunk moves the low 32 bits of the second pointer into an integer-length register, moves the first pointer into the DER-data register, and calls an internal routine that passes those values to `d2i_X509`. A false return is checked by systemWeb. The route into the recovered issuer/serial table is conditional on DER parsing succeeding.

For the JSON records inspected in the 23.0.0 archive, `serial: null` takes a tag-1 path that passes a pointer to an empty string as argument two. It does not pass a null pointer to the recovered pair helper. The helper’s isolated “no serial means issuer-only” behavior therefore does not establish wildcard behavior for the JSON route.

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

The verify callback pointer is also statically anomalous. In both WebKit builds, the pointer passed to `SSL_CTX_set_verify` targets an interior `bl X509_get_issuer_name` instruction, immediately after the instruction that loads `x0` from the candidate certificate. In the available 23.0.0 `oss_wkc`, the corresponding setter stores its callback argument unchanged. This supports a static callback-entry/ABI mismatch under the standard OpenSSL callback contract; it does **not** show that the callback runs or establish a TLS outcome. The matching 23.5.0 `oss_wkc` artifact and any target-compatible TLS trace were not available.

**D3 conclusion:** static argument and callback paths are better resolved; the card’s requested “observed TLS behavior” has not been obtained. No registration result, callback invocation, certificate block/accept result, handshake failure, bypass, crash, or other runtime effect was observed. No vulnerability is confirmed.

## Scope, artifact identity, and method

The checked target artifacts are labeled HOS 23.0.0 and 23.5.0 by their `systemWeb` `buildinfo.dat` (`nup_version`). This does not independently authenticate them against signed NCAs or associate them with a particular installed console. No result is transferred to the owner-reported HOS 23.0.1 device.

| Input | Version / identity evidence | SHA-256 | Review use |
|---|---|---|---|
| `systemWeb/main_text.elf` | 23.0.0 `nup_version` | `eaf589a19a485f99e92ee204f4d21e0c3ce90ea91380259f4805a2d02bbf6f9f` | JSON worker call paths |
| `systemWeb/main.nso` | 23.0.0 `nup_version` | `ae5b4f0ffb9f76fa0d46658b6cdd95eb3ce11e15593ccd093f725b42051b2f2b` | Empty-string literal address |
| `certBlocklistCommon.json` | Entry from supplied 23.0.0 BrowserDll ZIP | `1421c5425272ef959a8b935429ffc7cc5bac43d0f6d1b4d5d703e2a21e4649bc` | Record/type counts |
| `webkit_wkc core_3 NRO` | 23.0.0; decoded hash matches B4 manifest | `dc479958895617558fc27893af5498d01719f68f9eda4c0693b3feb25792db9a` | Export thunk and DER path |
| `oss_wkc core_3 NRO` | 23.0.0; LZ4 member decoded in memory from supplied ZIP | `ade3a61de0e54a8aab85e3b0f63968e2d56133b03bfd958d0fd4ad63c1567adf` | Verify-setter stores |
| `systemWeb/main_text.elf` | 23.5.0 `nup_version` | `ee6fd9b8ec05d7ad257c3c085328abf759e10143087c4d331655890811a76208` | JSON worker call paths |
| `systemWeb/main.nso` | 23.5.0 `nup_version` | `0a6422bdc6a53ff018b970201dd2baa94e537b9c90313ca3bbbc716cc420a957` | Empty-string literal address |
| `webkit_wkc core_3 NRO` | 23.5.0; decoded hash matches B4 manifest | `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892` | Export thunk and DER path |
| `oss_wkc core_3 NRO` | 23.5.0 | **Not present in checked extracted files or ZIPs** | Setter behavior cannot be independently rechecked |
| `certBlocklistCommon.json` | 23.5.0 | **Not present in checked files** | Prior report’s “eight additions” was not revalidated against JSON bytes in this pass |

The 23.0.0 BrowserDll archive SHA-256 is `0f24fbb4c1b1264ea804f97c3abb07ce86ba3058ef7416327ae79225ced2021f`. The compressed `oss_wkc` ZIP member SHA-256 is `2bdcc896ee947225018dd4990933eb522266f03d7daa27c7a04846437d94bdae`.

Static disassembly used Python 3.12.0, Capstone 5.0.9, pyelftools 0.33, and lz4 4.4.5. The original ZIP was read only; the `oss_wkc` member was decompressed in memory. No original artifact was changed. No Horizon firmware, console, TLS endpoint, or Nintendo callback was executed.

### API contract reference

The callback signature and its role are described in the [OpenSSL 3.5 `SSL_CTX_set_verify` documentation](https://docs.openssl.org/3.5/man3/SSL_CTX_set_verify/). This is the public API contract used for the conditional argument comparison above; it does not identify the exact OpenSSL version, implementation, or runtime behavior shipped in the Nintendo module.

### Address convention

- The supplied `systemWeb/main_text.elf` has `.text` virtual address 0 and file offset `0x40`; the reported `.text` VA maps to file offset `VA + 0x40`.
- For decoded `webkit_wkc`/`oss_wkc` NRO code, this review records ELF VAs and maps code bytes to NRO file offsets at `VA + 0x80`.
- Addresses below are not interchangeable between ELF VA, NRO file offset, and runtime-loaded address.

## Registration and serial semantics

### JSON evidence

The 23.0.0 `certBlocklistCommon.json` contains **29** records: **26** string-valued serials and **3** null-valued serials; it has no empty-string serial in those records. The 23.5.0 JSON bytes were not present, so no independent count or null/string distribution is asserted for that version.

### systemWeb caller → WKC thunk → DER parser

The worker’s tag-1 branch in both systemWeb builds calls the import stub with the issuer value in `x0` and `x22` in `x1`; the `x22` value is a pointer to a NUL byte in each corresponding `main.nso` (`0x91a61e` in 23.0.0 and `0x920775` in 23.5.0). Identifying tag 1 as JSON `null` is supported by the parsed 23.0.0 resource and prior parser analysis. For string-valued serials, the tag-6 branch passes the serial data pointer in `x1`. These are pointer arguments, not an integer length argument.

In both `webkit_wkc` thunks, the instructions perform `mov w2,w1; mov x1,x0`, load the WKC context into `x0`, and branch to the internal registration routine. The internal routine sign-extends `w2` and calls the imported `d2i_X509` path with `x1` as DER data and `x2` as length. A null parser result takes the false-return path; the recovered pair insertion call is downstream of successful parsing.

Therefore, under the statically identified symbol binding, the second applet pointer is treated as a pointer-derived signed length, not as a serial string. The null-like branch passes an empty-string pointer, not a zero pointer. Ordinary text in the issuer field is consequently presented to a DER parser. Parse failure is a strong static inference, but the actual parser return and registration state were not observed. A hidden loader or runtime adapter is not excluded because live symbol resolution was unavailable.

The prior helper model reports that a direct null serial pointer can create an issuer-only matcher record. That is a property of the recovered helper model only. The observed JSON route reaches the helper only after the DER parse succeeds, and the applet does not directly pass its JSON serial pointer to that helper. **`serial: null` is not demonstrated to create a wildcard blocklist entry.**

systemWeb tests the low result bit after the import call and branches to a diagnostic/error-handling region on false. This shows static error handling at the call site; it does not reveal the actual return value or exact user-visible diagnostic.

## TLS callback path

The WebKit setup computes the callback pointer and passes it in `x2` to the imported `SSL_CTX_set_verify` call:

| Build | Setup call | Callback pointer | Instructions at target |
|---|---:|---:|---|
| 23.0.0 | `0x193c0b4` | ELF VA `0x1940010` | `0x1940010: bl X509_get_issuer_name` |
| 23.5.0 | `0x193d044` | ELF VA `0x1940ffc` | `0x1940ffc: bl X509_get_issuer_name` |

In each scanner body, the instruction immediately before that target is `mov x0,x21`; earlier code initializes `x21` with a candidate certificate. A direct callback entry skips that assignment and the routine’s setup. Under the standard OpenSSL verify callback contract, `w0` is the preverification result and `x1` is `X509_STORE_CTX *`; the target instruction instead calls `X509_get_issuer_name` with the incoming `x0` value. This is a static argument mismatch **if** the registered pointer is invoked directly under that contract.

For 23.0.0, the `oss_wkc` routine previously identified as the verify setter is at NRO file offset `0x3b2e18` (ELF VA `0x3b2d98`). The raw instructions are `str w1,[x0,#0x180]`, `str x2,[x0,#0x1b0]`, `ret`: the mode and callback argument are stored without a pointer adjustment in that setter. The NRO was decoded from the supplied archive and its hash is recorded above. The matching 23.5.0 `oss_wkc` file is absent, so the prior report’s analogous 23.5.0 setter mapping remains inherited, not independently reverified here.

These static facts do not show that OpenSSL invokes the stored pointer for a handshake, which chain certificate is examined, what value the callback returns, or whether TLS accepts/rejects a connection. There is **no observed TLS behavior** in the available evidence.

## Runtime evidence and verdict

| Runtime question | Result |
|---|---|
| Live systemWeb import resolution to the analyzed WKC export | NOT OBSERVED |
| Actual `d2i_X509` result for packaged string/null entries | NOT OBSERVED |
| `context+0x50` before/after registration | NOT OBSERVED |
| Callback invocation, live argument registers, and certificate-chain element | NOT OBSERVED |
| TLS handshake result or certificate block/accept outcome | NOT OBSERVED |
| Retail or target-faithful compatible TLS run/log/pcap in checked folders | NOT FOUND |

**Final D3 status: NOT TESTED — BLOCKER for the requested runtime/TLS conclusion.** The statically confirmed caller/thunk behavior and the 23.0.0 setter bytes narrow the question, but do not substitute for an observed target-compatible handshake.

## Required evidence to close the runtime portion

1. A matching 23.5.0 `oss_wkc` artifact, with its source/hash provenance, to finish the version comparison.
2. A controlled target-compatible trace of import resolution, argument registers, parser result, and `context+0x50` changes for one textual serial and one null serial.
3. A controlled TLS trace showing whether the registered callback is invoked, its entry registers and chain object, its return, and the final handshake/certificate decision.

Until those observations exist, describe the ABI/register-flow inconsistency as **confirmed static**, and the parser failure/TLS consequence as **unverified**. No certificate bypass, denial of service, memory-safety vulnerability, code execution, privilege escalation, or jailbreak is demonstrated.

## Deliverables

- `D3_CertBlocklist_TLS_Assessment.md`
- `D3_CERTBLOCKLIST_EVIDENCE.csv`

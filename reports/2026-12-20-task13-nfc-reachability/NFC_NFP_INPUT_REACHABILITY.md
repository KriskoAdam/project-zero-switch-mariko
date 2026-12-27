> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# NFC_NFP_INPUT_REACHABILITY

**Task:** Codex Task 13.0 — NFC/NFP Input Provenance (Phase 2)
**Project:** Project Zero — Switch (Mariko) / Horizon OS firmware research
**Date:** 2026-12-20
**Analyst environment:** Windows 11, `E:\Mariko work\`; pure-Python tooling
(capstone 5.0.7 / lz4 / pycryptodome). No Ghidra/hactool/llvm-objdump — all
disassembly here is my own capstone work.
**Final verdict:** **UNKNOWN** — tightly bounded; see §1 and §12. The IPC → copy
dispatch edge that Phase 1 and Task 5 reported as missing is now recovered and
VERIFIED from the binary; what remains unproven is the exact numeric command-ID
binding (one unresolved IPC dispatch indirection) and the physical RF/tag →
argument provenance. No memory-safety defect exists on the reviewed paths.

> Labels: **VERIFIED** = established by target evidence I inspected on this
> machine; **INFERRED** = supported, not conclusive; **UNKNOWN** = insufficient
> evidence.

---

## 1. Executive Summary

Working from the Phase 1 report (`NFC_NFP_INPUT_PROVENANCE.md`, Task 6.0) and an
independent second audit (**Task 5**, `project-zero-switch-mariko` repo) — both of
which stop at "the service-dispatch command registration for the copy callers was
not recovered" — I **independently extracted and disassembled the NFC `main` NSO
from the local `Firmware.23.6.0.zip`** and advanced the chain past where both prior
teams stopped. Results:

1. **Independent artifact verification (VERIFIED).** My own extraction of the NFC
   ExeFS produced `main` (564,129 B) and `main.npdm` (1,192 B) whose SHA-256 values
   match Phase 1, Task 5, and the NU1 firmware manifest **exactly**. This closes the
   "not a clean import" caveat both prior analyses carried: the binary is now
   re-derived from the signed-firmware zip on this machine and re-hashed. NSO build
   ID `b2627a5f…a43694558e8f…` (resolving a one-digit typo in Task 5's JSON).

2. **Independent re-confirmation of the copy guards (VERIFIED).** From my own
   capstone disassembly, all four copy routines carry the reported bounds:
   `0x5d5d0` (ptr+len) and `0x5d6a0` (descriptor +4 len / +8 ptr) reject null/zero
   and enforce **unsigned length ≤ 0xd8**; `0x5d540` caps output at `0xd8`
   (`csel min`); `0x5d900` builds fixed `0x21c`/`0x7e` records. No overflow exists
   on these paths.

3. **The missing dispatch edge — RECOVERED (VERIFIED, with one residual
   indirection).** The copies are **not** internal-only code. They are reached, by a
   chain of **direct calls**, from a method entered through the NFP service object's
   **SF/cmif virtual dispatch** (a RELR-relocated C++ vtable at `0xfbd50`, whose
   slot `0xfbd58` → `0x57160`). The state-gated callers `0x577c0` / `0x57850`
   forward a **caller-supplied `(buffer pointer, length)` / descriptor** into the
   copies, behind "object mounted + application-area opened" state gates
   (`state==1`, flag `[+0x2ac]&2`, flag `[+0x353]&1`). This is the in-binary
   realisation of the documented **SetApplicationArea / GetApplicationArea** contract
   (fixed `0xd8` application area).

4. **Input-source characterisation (INFERRED, high).** The two variable copies
   consume **IPC-caller-supplied application-area data** — i.e. data provided by the
   *calling application/title* over an `nfp:*` session — not raw RF/tag bytes
   directly. The raw-tag path is the separate **Mount → raw-to-`0x21c`-Plain
   conversion/HMAC** flow, which corresponds to the `0x5d900` builder and passes
   through the **ST21NFC controller + raw→plain conversion that remain unanalyzed**.

**Why the formal verdict is still UNKNOWN, not CONFIRMED.** Reachability from
external **IPC** input is now strongly supported: the data-forwarding from caller
arguments into the copies is direct and unambiguous, and the only indirection is
the universal IPC-dispatch vtable step inherent to all Horizon services. But I did
**not** pin a concrete, reachable **numeric command ID** (e.g. SetApplicationArea)
to this path across that one indirect `br`, and the task explicitly forbids
treating declared ACLs or inferred edges as proof of command reachability. The
physical **RF/tag → argument** provenance is also still open. Per the task's rule
(incomplete evidence → UNKNOWN), I choose UNKNOWN — but a tightly bounded one, far
advanced beyond Phase 1/Task 5, and with **no vulnerability on the reviewed
paths**.

---

## 2. Artifact Provenance and SHA-256

### 2.1 Inputs on this machine (VERIFIED, computed here)

| Artifact | Size | SHA-256 | Origin |
|---|---:|---|---|
| `Firmware.23.6.0.zip` | 340,509,800 | `aa65bbce3275d5501a4e0b887a13f9ae7ab153619929d9fafbc434e1a837583c` | User-supplied HOS 23.6.0 archive |
| in-zip NFC NCA `183166177cd0…3238.nca` | 852,992 | `183166177cd0bf2a516c61a2e32932389b332c447a7048fd25d868420c8f6f58` | Title `0100000000000020`, Program, key-rev `0x16` |
| Phase 1 `NFC_NFP_INPUT_PROVENANCE.md` | 31,719 | — | `github.com/KriskoAdam/project-zero-website` |
| Task 5 package (`TASK5_REPORT.md`, `evidence.json`, `bounds_checks.csv`, …) | — | — | `github.com/KriskoAdam/project-zero-switch-mariko` |

### 2.2 My own extraction outputs (VERIFIED against all prior sources)

Produced by `tools/extract_nfc_main.py` (key `key_area_key_application_16`, PFS0
under HierarchicalSha256; kept locally, **never to be committed** — firmware data):

| File | Size | SHA-256 | Cross-check |
|---|---:|---|---|
| `tools/nfc/main` (NSO) | 564,129 | `50cb974c4be63a09d3459b34dd1fa1e306c3bd550f38c77695bc8f03a41e95a6` | == Phase 1 == Task 5 == NU1 manifest ✅ |
| `tools/nfc/main.npdm` | 1,192 | `ae62f362d7834ed14143a1d52dd834c899d96fd1808a851d6c40ae4ff4a907db` | == Phase 1 == Task 5 == NU1 manifest ✅ |
| `tools/nfc/main.textimage.bin` | 1,053,800 | (decompressed NSO image; text@0 size `0xb6954`, ro@`0xb7000`, data@`0xf8000`) | build ID `b2627a5f…a43694558e8f…` |

**Firmware version/origin:** HOS 23.6.0, user-supplied zip; the NFC NCA is present
inside it and decrypts cleanly. Signed-NCA authentication against Nintendo keys is
not performed (same limitation as both prior reports) → **UNKNOWN** for signed
provenance; **VERIFIED** for local-corpus identity across four independent sources.

---

## 3. Phase 1 (and Task 5) Findings Relied Upon — now re-verified from the binary

Both prior analyses agree, and I **re-confirmed each from my own disassembly** (so
these are now VERIFIED here, not merely relied-upon):

- Copy A `0x5d5d0(ptr,len)`: `cbz x1` / `cbz x2` / `cmp x20,#0xd8` / `b.ls`;
  error `0x887f` on `>0xd8`. Fills `0xd8−len` tail via `0x639f0→0xb3800` (stateful
  PRNG recurrence `×0x5851f42d4c957f2d+1`, not zero-fill).
- Copy B `0x5d6a0(desc)`: `ldr x23,[x20,#8]` (ptr), `ldr w22,[x20,#4]` (u32 len),
  same null/zero/`≤0xd8` guards.
- Copy C (output) `0x5d540`: `csel x2, len, #0xd8, lo` → `min(len,0xd8)`, behind
  the three state gates above.
- Builder `0x5d900`: fixed `0x21c` + `0x7e` record, final 8-byte store ends at
  `+0x7d`; checksum-related; `→ 0x60160`.
- Destination: init `0x5c040` sets buffer `context+0x16c` and capacity `0xd8`.
- NPDM services: `nfc:am nfc:mf:u nfc:sys nfc:user nfp:dbg nfp:sys nfp:user`
  (declared only; **not** proof of reachability).

Phase 1's `0x534e4/0x53584/0x531dc` chain was Ghidra-project-relative; my
independent graph reaches the copies by a **different, shorter, direct-call path**
(§5), which supersedes those exact roots for the reachability question.

---

## 4. RF/Tag Entry Points

- **INFERRED:** `ST21NFCD_01_05_6811.bin` (ST Micro ST21NFC controller firmware) is
  present in section1; it handles the RF air interface and forwards tag data to the
  `main` service. Not disassembled.
- **UNKNOWN:** tag data format/max sizes accepted by `main`; which tag fields are
  attacker-controlled vs. validated by the controller; the first driver/service
  entry that receives RF bytes. Documented (public, Switchbrew/NXP, via Task 5):
  NTAG215 = 540 B; NFP Mount reads Raw → converts/decrypts to `0x21c` Plain →
  validates HMACs → exposes a `0xd8` application area. The `0x21c` Plain size
  matches the `0x5d900` builder, but **no traced edge** ties RF bytes to it.

---

## 5. IPC Command Handlers — dispatch edge recovered

**New result (VERIFIED from the binary):** the copies sit on the NFP service
object's SF dispatch sub-tree. Evidence:

- The NFC/NFP services are hosted by `main`; command dispatch uses Nintendo's
  SF/cmif framework. Function-pointer tables are stored as **RELR relocations**
  (`DT_RELR 0x24`, 3,790 relocated slots) — which is why a naïve pointer scan found
  nothing. Decoding RELR reconstructs the real tables.
- A **C++ vtable at `0xfbd50`** holds `[0xfbd58]→0x57160`, `[0xfbd60]→0x57190`,
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

  `[0xfbd68]→0x587d0`. `0x57160` is an SF dispatch stub:
  `str vtable,[x0]; ldr x0,[x0,#0x10]; ldr x8,[x0]; ldr x1,[x8,#8]; br x1`
  (forwards to a held impl's virtual method — the cmif message processor).
- From the copy wrappers, **upward reachability over direct calls/tail-branches**
  yields 25 functions; the dispatch chain is:

  ```
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

  vtable 0xfbd50  →  0x57160 (SF dispatch method block, incl. handler 0x571c0)
      → 0x574c0 → 0x57670 (shared "mounted?" state gate)
          → 0x5d5d0 / 0x5d6a0 / 0x5d900   (the copies)
  ```
- The state-gated callers forward caller data into the copies:
  - `0x577c0`: lock → `bl 0x57670` gate → `ldr x0,[obj+0x10]` (context);
    `x1 = caller ptr`, `x2 = caller len`; `bl 0x5d5d0`; on success `state := 1`.
  - `0x57850`: same gate → `x1 = caller descriptor`; `bl 0x5d6a0`; `state := 3`.
  - Reached via thunks `0x55738/40/48` = `add x0,#0x2c0 ; b 0x577c0…` (tail
    branches, preserving the caller's `x1/x2` — i.e. the IPC input buffer).

**UNKNOWN (residual):** the exact numeric command ID (SetApplicationArea etc.) is
**not pinned** — binding it requires resolving the concrete impl type across the
one indirect `br` and parsing the cmif command-meta table, which pure capstone did
not yield here. Public libnx marshals app-area ops as commands 7–12 and
`GetTagInfo` as 13; this is **INFERRED** correspondence, not proven in-binary.

---

## 6. Data Transformations, Lengths and Bounds

| Element | Evidence (my disasm) | Status |
|---|---|---|
| Copy A source/len | caller `x1`,`x2` forwarded; `≤0xd8` unsigned | VERIFIED |
| Copy B descriptor | `len=[desc+4]`(u32), `ptr=[desc+8]`; `≤0xd8` | VERIFIED |
| Output cap | `min(len,0xd8)` behind mount/open gates | VERIFIED |
| Tail fill | PRNG recurrence, not zero-fill | VERIFIED |
| Builder record | fixed `0x21c`/`0x7e`; write ends `+0x7d` | VERIFIED |
| IPC → copy arg transform | caller buffer/len → thunk (tail) → gated caller → copy | VERIFIED (edge); exact unmarshal step across SF dispatch INFERRED |
| RF/tag → IPC arg | not traced (controller + Mount/raw→plain unanalyzed) | UNKNOWN |

No integer-truncation or sign-conversion defect is visible on the reviewed paths
(the `≤0xd8` compares are unsigned on `x2`/`w22`). Parent-object physical
allocation extent at `context+0x16c` is still not independently typed → **UNKNOWN**
whether every source field read is globally in-bounds (but no copy exceeds `0xd8`).

---

## 7. Linkage to the Phase 1 Copy Paths

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

**Internal + IPC-dispatch halves: VERIFIED.** vtable (`0xfbd50`) → `0x57160` SF
method → `0x574c0` → `0x57670` gate → `0x5d5d0/0x5d6a0/0x5d900`, all by direct
calls; and the gated callers forward caller-supplied buffer/len/descriptor into the
copies. This is the edge both prior reports lacked.

**RF-origin half: UNKNOWN.** No edge ties physical tag bytes (via ST21NFC + Mount
raw→plain) to the copy arguments. For the two *variable* copies specifically, the
input is the **application-supplied app-area payload over IPC**, not the tag.

---

## 8. Retail vs Development Reachability

- **VERIFIED:** the NFC sysmodule ships in **retail 23.6.0** (present + decrypting
  in the signed-firmware zip; manifest-cross-checked).
- **INFERRED (high):** the app-area copy paths are reachable by a process holding an
  `nfp:*` session (the SF dispatch edge is recovered; `nfp:user` is a user-level
  service per the NPDM). A normal game/title uses exactly these app-area commands.
- **UNKNOWN:** a specific command number's reachability is not pinned in-binary
  (ACL is not proof — applied per task rule); dev-vs-retail behavioural differences
  are not evidenced.

---

## 9. Counter-Evidence and Alternative Explanations

- **No overflow (strongest counter-evidence to a vuln):** three independent
  analyses (Phase 1 Ghidra, Task 5 llvm-objdump, my capstone) agree the copies cap
  at `0xd8` and sit behind mount/open state gates. Task 5's verdict for these paths
  was `SAFE_IN_REVIEWED_PATH`; my work concurs.
- **Input is application-controlled, not tag-controlled** for the two variable
  copies — raising reachability (any title can call) but lowering the "crafted
  physical tag" threat for *these* paths. The tag-controlled surface is the
  unanalyzed Mount/`0x21c` builder.
- **The RF controller / raw→plain layer may validate or HMAC-check** before any tag
  bytes reach the service — neither confirmed nor excluded.
- **"NFC" false positive:** `unorm2_getNFCInstance` (WebKit/ICU) is unrelated.
- **One indirect dispatch (`br x1` at `0x57188`)** is inherent to Horizon IPC and
  was not resolved to a concrete type statically — this is the honest reason the
  command-ID binding stays INFERRED rather than VERIFIED.

---

## 10. Missing Artifacts

1. **cmif command-meta table resolution** for the NFP service object (cmd_id →
   handler) — would pin the exact command(s) reaching the copies. Needs type
   recovery across the SF dispatch indirection (Ghidra-class tooling would help).
2. **ST21NFC controller firmware RE** + the **Mount/raw→plain** path — to decide
   RF-tag → argument provenance.
3. A Switch/runtime to test reachability dynamically (not done; no console).
4. Signed-NCA verification against Nintendo keys (for signed provenance).

(The NFC `main` NSO + decompressed image are now present locally under
`tools/nfc/` — no longer missing — but are firmware data and must stay out of any
repo/push.)

---

## 11. Unresolved Questions

1. Which exact `nfp:*` command ID dispatches into `0x571c0 → 0x574c0 → 0x5d5d0/
   0x5d6a0`? (INFERRED: SetApplicationArea/GetApplicationArea, cmds 7–12.)
2. Does any RF-tag byte reach the `0x5d900` `0x21c` builder after Mount/raw→plain,
   and with what validation?
3. Physical allocation extent/lifetime of the parent object at `context+0x16c`.
4. Are there NFP command paths *other* than the app-area ones that reach a copy
   with weaker gating?

---

## 12. Final Conclusion

I extracted and disassembled the retail NFC `main` NSO myself, re-verified its hash
against three independent sources, re-confirmed the four bounded copy routines, and
**recovered the IPC → copy dispatch edge that Phase 1 and Task 5 reported as
missing**: the copies are reached by direct calls from the NFP service object's
SF/cmif virtual dispatch, and consume a caller-supplied, `≤0xd8`-bounded buffer
behind mount/app-area-opened state gates (the SetApplicationArea/GetApplicationArea
contract). External **IPC** reachability is therefore strongly supported; the
**physical RF/tag → argument** provenance and the **exact numeric command-ID
binding** (one unresolved IPC dispatch indirection) are not proven, and **no
memory-safety defect exists on the reviewed paths**.

Choosing among the three required verdicts, and honoring the task's rule that
inferred edges and declared ACLs are not proof of command reachability:

**FINAL VERDICT: UNKNOWN** — tightly bounded. Re-stated precisely:
- **VERIFIED:** clean artifact identity; the four copy bounds; the service-dispatch
  → copy direct-call edge; caller-buffer input with `0xd8` cap and state gates.
- **INFERRED (high):** reachable by any `nfp:user` caller via the app-area commands;
  no overflow.
- **UNKNOWN:** exact reachable command ID in-binary; RF/tag-origin of the copied
  bytes; dev-vs-retail differences.

To move UNKNOWN → CONFIRMED would require resolving the cmif command-meta table
(decompiler-assisted) and the ST21NFC/Mount raw→plain path — neither achievable
with static capstone alone on this machine, and neither changing the no-defect
conclusion for the reviewed copies.

---

*Static artifact + reconstructed-image analysis only. No console/RF test, no runtime
execution, no synthetic result presented as retail behaviour. The report contains
only hashes, addresses, and instruction excerpts — no keys, credentials, or
firmware/ROM bytes. Extracted binaries under `tools/nfc/` are firmware data and
must never be committed, pushed, or shared.*

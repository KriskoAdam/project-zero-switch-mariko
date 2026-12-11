# Nintendo Switch Bluetooth Research — Consolidated Final Report

**Prepared:** 2026-12-11  
**Scope:** BT1 stack map, BT2 hardware/firmware research, BT3 attack-surface assessment, BT4 offline Bluetooth standards framework, plus the project's prior BTM static-analysis statements.  
**Target context:** owner-reported Mariko / HOS 23.0.1. The physical unit's SoC identity and exact installed Bluetooth firmware are not independently verified.  
**Overall verdict:** **No Bluetooth vulnerability, exploit chain, or jailbreak is confirmed. Switch-specific runtime behavior is NOT TESTED.** The most plausible unauthenticated input candidate is BLE advertising at protocol level, but there is no evidence that the Switch is actively scanning in a given stock state or that a peer-controlled advertisement reaches an unsafe HOS parser.

## Executive summary

The supplied reports provide useful, well-scoped public research, but they do not prove a Switch vulnerability. Nintendo's documentation establishes ordinary user-visible Bluetooth audio pairing and saved-device reconnect behavior. Switchbrew's reverse-engineered references describe BTM/`btdrv`, Bluetooth services and registered protocol surfaces; those are not an end-to-end retail call trace. Bluetooth SIG specifications explain protocol behavior, not Nintendo's selected configuration. The BT4 code is a standards-education/reporting tool using synthetic examples; it does not exercise a Switch.

The main security-research distinction is **potential protocol exposure vs. demonstrated Switch reachability**. BLE advertising can be connectionless in the standard. Switch-specific scan activation, data routing, parser identity, validation, and resulting behavior remain unknown. Controller and first-time audio pairing are documented user-mediated flows. Saved audio reconnect is documented after a device has previously been paired; its internals and data processing path remain unknown.

The earlier project's “BTM NCA byte-identical across HOS 23.0.0, 23.0.1 and 23.5.0” statement remains **repository-reported only**. The report bundle does not provide the NCA/extracted module artifacts, per-build hashes, or a reproducible comparison manifest. A separate public Switchbrew BSA version table currently lists a configuration through HOS 23.0.0, not 23.0.1. Neither statement authenticates radio/controller firmware for the reported console.

## Evidence conventions

- **CONFIRMED — public_source:** directly supported by the linked public source, within its scope.
- **OBSERVED — supplied_report:** statement or test result contained in the supplied report bundle; not necessarily independently reproduced.
- **CONFIRMED — host_experiment:** locally reproduced in this task on the current Mac, with exact commands/results below.
- **INFERRED:** interpretation beyond direct source statements; its basis and limit are stated.
- **UNKNOWN / NOT TESTED:** evidence needed to answer the question is absent.

A source-register row, API name, service table, or host test does not establish a retail caller, peer-input reachability, vulnerability, or exploitability.

## BT1 — Bluetooth stack and API map

**CONFIRMED — public_source, secondary reverse engineering:** Switchbrew describes the Switch Bluetooth driver as implementing protocol over H4/UART and interfacing with the UART service. It attributes a Broadcom/Cypress `brcm BSA` stack, lists BTM and driver service APIs, and names dynamic L2CAP services including SDP, ATT/GATT, RFCOMM and HID; later-version/feature-dependent audio services are also noted. Its service tables describe documented software capability, not a fully traced runtime path or active service state on the target. [Switchbrew Bluetooth Driver services](https://switchbrew.org/wiki/Bluetooth_Driver_services), [Switchbrew BTM services](https://switchbrew.org/wiki/BTM_services).

**CONFIRMED — public_source, open-source wrapper scope:** libnx has public wrappers/types for `bt`, `btdrv`, and `btm` interfaces. That is reliable evidence for what libnx declares and wraps, not Nintendo's internal service implementation, retail ACLs, or a specific program's call behavior. [libnx BTM API](https://switchbrew.github.io/libnx/btm_8h.html), [libnx changelog](https://github.com/switchbrew/libnx/blob/master/Changelog.md).

**UNKNOWN:** Exact HOS 23.0.1 retail callers and permissions; whether scan/connection features are active in a particular console state; call-level handoff from radio/controller to BTM, `btdrv`, HID or profile parser; authentication ordering; and whether data is accepted before pairing. The package's BT1 report reaches the same boundary and explicitly does not claim a complete peer-to-parser path.

## BT2 — Hardware and controller firmware

| Claim | Finding | Evidence status |
|---|---|---|
| HAC-001(-01) radio operation | FCC test report is for model HAC-001(-01) and reports Bluetooth test modes/frequency coverage. It does not identify a chip part or firmware loaded by a particular console. | **CONFIRMED — public_source**, limited to test sample/report. [FCC report](https://fccid.io/m/3c533249cc3b47efb377134a77726cfb0ead3648cc53f1625dcfa92125c3370b.pdf#page=1) |
| Original HAC-001 wireless chip | iFixit teardown identifies Broadcom/Cypress BCM4356 for the teardown sample. | **CONFIRMED — public_source**, sample-specific. [iFixit teardown](https://www.ifixit.com/Teardown/Nintendo%2BSwitch%2BTeardown/78263) |
| 2019 refresh chip family | iFixit says Bluetooth/Wi-Fi chips were retained compared with the original revision. Combining that with its original teardown supports a family-level inference, not exact part identification on any Mariko unit. | **INFERRED**, medium at most. [iFixit comparison](https://www.ifixit.com/News/32540/we-tore-down-the-new-nintendo-switch-whats-different) |
| BSA version/configuration | Switchbrew lists `BSA0106_01.60.00_`, `Hayward_T3_RC_20210224`, and a `BCM4356A3 UART 37.4 MHz wlbga_bu` config string for HOS 15.0.0–23.0.0. | **CONFIRMED as a Switchbrew table entry**, not independently verified against a console or a signed artifact. [Switchbrew table](https://switchbrew.org/wiki/Bluetooth_Driver_services) |
| HOS 23.0.1 radio firmware | The supplied BT2 report found no direct 23.0.1 controller-firmware identification. The older HOS 19.0.0 WLAN metadata is not Bluetooth firmware evidence. | **UNKNOWN** |
| Specific target silicon | No direct evidence identifies the owner-reported console's wireless chip or controller revision. | **UNKNOWN** |

Do not equate BTM (Horizon host-side software), `btdrv`, BSA strings, the wireless chip, and the chip's firmware. They are distinct evidence subjects.

## BT3 — Reachability and attack-surface map

| Stage | What is documented | Reachability assessment | Security conclusion |
|---|---|---|---|
| First-time Bluetooth audio pairing | Nintendo requires a discoverable peer and user selection in System Settings; supported audio is A2DP/SBC and no Bluetooth microphone input is supported. | **CONFIRMED, user-mediated.** [Nintendo audio support](https://www.nintendo.com/ph/support/switch/accessories/bluetooth_audio.html), [pair/manage instructions](https://en-americas-support.nintendo.com/app/answers/detail/a_id/55973/) | Ordinary supported behavior, not a defect. Internal parser path unknown. |
| Saved audio reconnect | Nintendo says a saved device may automatically reconnect when powered on and in range. | **CONFIRMED at user-facing level**, but requires prior pairing; internal reconnect sequence unknown. | Could expose protocol processing during reconnect, but this is an **INFERENCE**, not proof of unauthenticated parser reachability. |
| Controller discovery/pairing | Nintendo documents controller pairing UI/physical workflows. Switchbrew and Linux references document relevant interfaces/reports in their respective scopes. | **CONFIRMED at UI level**; exact Horizon handshake, authentication sequence, and report parser remain unknown. | No vulnerability evidence. Linux behavior does not transfer to Horizon. |
| BLE advertisements/scanning | Bluetooth SIG defines connectionless advertising modes; Switchbrew/prior project static report documents BLE-related interfaces/events. | **Protocol-level no-pair exposure is plausible**, but Switch scan triggers, filters, and delivery to HOS consumers are **UNKNOWN**. [Bluetooth SIG LE primer](https://www.bluetooth.com/bluetooth-le-primer/) | Highest-value pre-pair question, not a finding. |
| SDP/L2CAP/HID/audio service dispatch | Secondary Switchbrew service tables list protocol registrations/capabilities. | Service presence does not establish that a service is active, reachable by an unpaired peer, or used in the target state. | No concrete parser-to-unsafe-sink evidence. |
| Remote input to unsafe parser | No complete call/data trace in supplied BT1–BT3 reports. | **NOT TESTED / UNKNOWN.** | No confirmed defect, crash, memory corruption, code execution, or jailbreak. |

The supplied BT3 ranking uses P1 for documented user-mediated paths, P2 for static/service capability with uncertain trigger, and P3 for untraced remote-data-to-parser reachability. These are evidence priorities, not severity ratings.

## BT4 — Offline standards framework

BT4 provides a small Python framework for BLE standards education: one synthetic Complete Local Name advertising-data example (`Demo`) and one synthetic read-only GATT service/characteristic example (`Hi`). The checker validates data lengths/UTF-8, citation metadata, service/characteristic UUID relations, handles, and permissions. These examples contain no Switch data, do not connect to a radio, and establish no HOS parser behavior.

**CONFIRMED — host_experiment, independently reproduced here:** the archive's BT4 inputs were reconstructed under their expected paths in a temporary directory on **macOS 27.2 arm64, Python 3.14.7**. The CLI returned 0 and the BT4 unit suite passed **7/7** tests. The temporary directory and outputs were discarded. This validates only the supplied synthetic tool and its test suite.

**OBSERVED — supplied_report, not independently reproduced:** BT4 reports Linux x86_64/Python 3.14.6 with 7 BT4 tests and 10 knowledge tests passing. The ZIP includes the seven BT4 tests but does not include a complete matching repository/test environment for reproducing the stated 10-test knowledge run. The separate BT1/BT2 review logs also report their own CSV/fixture checks; these remain contributors' reported results unless otherwise stated above.

The Bluetooth Core 7.0 GAP/GATT references are published by Bluetooth SIG. BT4 itself records the Supplement v14 as a historical withdrawn edition and the Assigned Numbers document revision as partly unverified. These caveats are retained; its report does not imply full standards conformance testing. [Bluetooth Core 7.0](https://www.bluetooth.com/specifications/specs/core-specification-7-0/), [GAP](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v7.0/out/en/host/genericaccess-profile-gap--specification.html), [GATT](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v7.0/out/en/host/genericattribute-profile-gatt--specification.html).

## Repository BTM claim reconciliation

The previous `RESEARCH_SUMMARY.md` says a reviewed BTM Program NCA was byte-identical across supplied 23.0.0, 23.0.1 and 23.5.0 collections. BT1 and BT3 in the supplied archive repeat that claim but also state it was not revalidated for those reports and that NPDM signature authenticity was not established. The ZIP itself has no BTM NCA, extracted binary, build identifiers, per-version SHA-256 values, or byte-comparison output. Therefore the defensible status is:

> **OBSERVED — repository/report-reported, not independently reproduced or authenticated.** Do not use this claim to transfer static behavior across builds or to assert exact Mariko/HOS 23.0.1 code identity.

Switchbrew's BSA version table ending at HOS 23.0.0 is a separate public-source metadata statement, not corroboration of the NCA byte-match. It is not evidence that the controller firmware on HOS 23.0.1 is identical.

## Archive review and exclusions

Input archive: `/Users/adamkrisko/Documents/bt reports.zip`  
SHA-256: `b98aa7ed16082615111ae9a478d550525c4241356c0f65e42bdc036a830f5244`  
ZIP member CRC check: passed.

Key reviewed member hashes:

| Member | SHA-256 |
|---|---|
| `BT1_BLUETOOTH_STACK.md` | `6e7d77acb150950c07eaab5583b88111e39338bf6ef73a25184c474f835b0a4b` |
| `BT2_HARDWARE_FIRMWARE.md` | `e501efd3d030888e0d6bb5d0a1946acb7a870451823a26b18598c1a450c51c2c` |
| `BT3_ATTACK_SURFACE.md` | `572c47a03b6c289be5afe9ec6b92b9ada73e8272d9b8cb88ebe107780f4eb290` |
| `BT4_RESEARCH_FRAMEWORK.md` | `2ec02788c2c0415fa769546e6c10c70716a22f2adc668c8f842f74d0145b1d97` |
| `BT3_ATTACK_SURFACE.csv` | `2d8516aeccb7b3dccfc5477dfdee169f8119fd34ae87d4e40d11a33282af4a0b` |
| `BT3_SOURCE_REGISTER.csv` | `296f9ae524099503a684a540c645ac671856f45115666513ba1ea0f697189362` |

The ZIP also contains one `FINDINGS.md` about the separate WC-01 web-applet lab, including local network details. It is unrelated to Bluetooth and was excluded from this report and repository changes. macOS metadata, duplicate guide renders, and bytecode caches were likewise not imported. The bundle contains BT1–BT4 evidence; this report does not imply that BT5–BT7 materials were present or reviewed.

## What would close the remaining gaps

1. **Artifact identity:** obtain exact, lawful BTM and controller-firmware artifacts for each claimed build, record provenance/build IDs and SHA-256, verify NCA/signature chain where possible, and produce a repeatable comparison. Keep BTM software separate from radio firmware.
2. **Call/data path:** identify the target-build BTM/driver modules and trace a captured BLE advertisement or BR/EDR frame from controller input through IPC/event delivery to the concrete parser. Record authentication state, caller, length fields, allocation and cleanup.
3. **Runtime observation:** use an identified device/build and benign controlled peer, first baseline then one variable at a time; collect radio capture, system logs/state, and repeatability. Do not send malformed payloads until the receive path and safe bounds are reviewed.
4. **Outcome standard:** a UI rejection is not a vulnerability; a one-off disconnect is not proof of memory corruption. A security finding needs reproducible target evidence tied to the input and demonstrated security impact.

## Final status

- Public Bluetooth architecture and user-facing pairing behavior: **documented with scoped sources**.
- Chip/controller and exact HOS 23.0.1 radio firmware: **UNKNOWN**.
- BTM byte identity across the named builds: **repository-reported only; not independently verified**.
- Switch-specific unauthenticated BLE input reachability: **UNKNOWN / NOT TESTED**.
- Target runtime tests: **NOT TESTED — no physical Switch was available for this work**.
- Confirmed vulnerability / exploit / jailbreak: **none**.

**Conclusion:** the strongest next research question is whether and when stock HOS actively scans for BLE advertisements and which target-build function consumes their fields. Existing reports establish capability hints, not an unsafe path or vulnerability.

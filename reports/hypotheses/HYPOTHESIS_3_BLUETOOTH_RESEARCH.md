# Hypothesis 3 — Bluetooth input / malformed packet research

**Date:** 2026-12-11  
**Scope:** Public Bluetooth/Switch documentation, repository evidence review, and offline BLE advertising-data corpus. No radio transmission, console interaction, pairing, or firmware execution was performed.  
**Verdict:** **NOT TESTED — BLOCKER: no console and no target packet-to-parser trace. No vulnerability demonstrated.**

## Public stack and reachability

**CONFIRMED — public_source:** Switchbrew documents Bluetooth Manager (`btm`) services, Bluetooth mode/state and profile-related interfaces, along with Bluetooth driver services. It also describes BLE-related interfaces. See [BTM services](https://switchbrew.org/wiki/BTM_services) and [Bluetooth driver services](https://switchbrew.org/wiki/Bluetooth_Driver_services). These are community reverse-engineering references; they do not prove which external packet types a given UI state accepts or which exact HOS 23.0.1 functions parse them.

**CONFIRMED — public_source:** Bluetooth LE advertising is a connectionless broadcast mechanism that scanners in range may receive without establishing a paired connection; see the [Bluetooth SIG LE primer](https://www.bluetooth.com/bluetooth-le-primer/). This protocol fact makes advertisements a plausible first-stage exposure surface in general. It does **not** prove that the Switch is scanning, that arbitrary fields are passed to the target BTM path, or that an attacker can trigger the examined code in stock state.

**UNKNOWN:** Exact Mariko Bluetooth controller/SoC model and controller firmware for the reported console; HOS 23.0.1 BTM binary identity and hash; which profiles/services are externally reachable without pairing in each UI/system state; discovery filter configuration; transport-to-BTM parser call chain; and whether malformed advertising data reaches an unsafe sink. Do not infer the chip/firmware from the Mariko SoC label.

## Repository identity claim audit

The canonical `RESEARCH_SUMMARY.md` and `FINAL_RESEARCH_REPORT.md` assert that the reviewed BTM Program NCA is byte-identical across supplied 23.0.0, 23.0.1 and 23.5.0 collections. **This review confirms that the repository contains that assertion, not the underlying equality.** The current repository search did not locate the compared NCA files, per-version SHA-256 values, comparison manifest, or raw diff evidence. Therefore independent byte-identity validation is **NOT TESTED / NOT REPRODUCIBLE from checked-in material**. Report this as “repository-reported; hashes/artifacts missing,” not as a newly confirmed comparison. Needed: each exact NCA or legally distributable extracted BTM artifact, firmware/build provenance, SHA-256 manifest, and reproducible byte comparison.

A separate repository statement reports historical BTM BLE/IPC static review with no concrete parser-to-unsafe-sink path confirmed. The underlying binary/evidence is not supplied in this working tree, so this is also source-reported. A public Switchbrew system-flaw index mentions a Bluetooth sysmodule information leak across HOS 13.0.0–13.1.0; it is historical, secondary, and not evidence for HOS 23.x or malformed-packet code execution. See [Switch System Flaws](https://switchbrew.org/wiki/Switch_System_Flaws).

## Offline corpus

`scripts/hypotheses/generate_ble_advertising_cases.py` emits BLE Advertising Data (AD) bytes, not a Bluetooth Link Layer packet, HCI frame, L2CAP payload, or RF waveform. Cases cover a valid Flags/name sequence, declared-length overrun, missing Flags value, reserved AD type, truncated name field, and a a single appended manufacturer-data AD structure taking payload over the legacy 31-byte limit. All stay offline; the script never opens a radio device.

```sh
python3 scripts/hypotheses/generate_ble_advertising_cases.py --out /tmp/t4-ble
```

**Limitation:** The corpus reaches only the generic AD structure boundary. It cannot test BTM code until the actual Switch receive path and radio controller handoff are identified. Do not convert these into over-the-air tests without a reviewed target-specific protocol harness and authorization.

## Exact confirmation and refutation criteria

**Confirmation:** On an identified HOS 23.0.1 device/build, capture an individual over-the-air advertisement and show that the target accepted that exact AD payload at the relevant BTM parser; establish reproducible abnormal behavior with baseline/control advertising, device logs or equivalent trace, and a reset/recovery record. A missed scan or user-interface glitch is not enough. Any memory-safety claim additionally requires target fault evidence or a reproducible state corruption/execution impact.

**Bounded refutation:** In a controlled identified build and known scanning state, show via instrumentation/capture that each tested AD variant is rejected or safely ignored before the suspect parser, or reaches it and returns normally. This only refutes those variants and conditions. “No visible crash” without visibility into parser reachability is not a refutation.

## Required tools/data for a real test

- Exact console model/SoC and HOS build evidence, plus BTM NCA provenance/hash.
- Static disassembly/symbol map for relevant `btm` and Bluetooth driver binaries, imports, IPC commands, and controller-facing interfaces.
- BLE-capable test transmitter/sniffer and timestamped capture (only after the parser path and safe test plan are reviewed); a known baseline peripheral; repeatable receiver state.
- Debug logs/instrumentation or a reliable crash/restart signal. Without system observability, a no-crash outcome remains weak.
- Hashes for generated payload corpus and a mapping from each case to the captured transmitted AD field.

## Status

| Question | Status | Evidence |
|---|---|---|
| BTM service surface exists | CONFIRMED — public_source | Switchbrew reverse engineering |
| BLE advertisements can be received without pairing at protocol level | CONFIRMED — public_source | Bluetooth SIG; Switch reachability remains separate UNKNOWN |
| BTM NCA byte identity across 23.0.0/23.0.1/23.5.0 | UNKNOWN / repository-reported only | Summary assertion; hashes/artifacts missing |
| Exact Mariko Bluetooth chip/controller firmware | UNKNOWN | No target-identifying evidence in checked inputs |
| Offline corpus generation | CONFIRMED — host experiment | CLI smoke run emitted six corpus files plus manifest into a temporary directory, then discarded them; no transmission |
| Over-the-air or Switch runtime test | NOT TESTED | Explicitly not transmitted; no console |
| Vulnerability / jailbreak | NOT DEMONSTRATED | no reproducible target evidence |

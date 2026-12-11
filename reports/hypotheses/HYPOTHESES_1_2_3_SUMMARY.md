# T1 / T3 / T4 — Hypothesis summary

**As of 2026-12-11.** Public-source review and offline generator preparation only. Every Switch runtime hypothesis remains **NOT TESTED — BLOCKER: no physical console available**. No vulnerability or jailbreak is demonstrated.

| Hypothesis | Publicly known | Unknown | Needed to test | Confirmation criterion | Bounded refutation criterion | Verdict |
|---|---|---|---|---|---|---|
| **T1 NFC / malformed amiibo** | NTAG215 is 540 bytes / 504 data bytes; Switchbrew documents NFP/NFC service commands and `0xD8` app-area size. Repository D5 report has bounded copy-path claims; canonical summary separately reports `0x5d980`/`0x7e` record builder. | No mapping for `0x22d8`/`0x2f1c`; no proven link among those offsets, D5 copy routines, and `0x5d980`; no complete RF/tag → parser call path; no authenticated malformed fixture. | Exact D5 binaries/build IDs/disassembly, raw-tag field mapping, authorized integrity-valid fixture method, identified Switch, NFC capture/instrumentation. | Exact malformed field reaches exact target check and causes repeatable parser-linked abnormal behavior against baseline. | Trace proves rejection/normalization before target check or safe handling for the tested corpus/build. | **NOT TESTED; no vuln demonstrated.** |
| **T3 USB HID** | USB-IF HID 1.11 specifies descriptor structure; Switchbrew documents USB/HID APIs; Pi Zero 2 W supports OTG gadget on USB data port. | Exact Switch report-descriptor parser/process and the stock state that causes it to accept external HID descriptors. Existing USB observations do not test inbound peripheral parsing. | Target binary/call trace, Switch hardware/build, descriptor capture, controlled host/device, device logs. Pi/Mac/Linux host guide and offline corpus are prepared. | Capture proves exact descriptor reached target parser; reproducible parser-specific abnormal behavior with baseline and controls. | For named build/corpus, all variants rejected safely or processed normally with path evidence. | **NOT TESTED; no vuln demonstrated.** |
| **T4 Bluetooth** | BTM/driver and BLE interfaces are publicly documented by Switchbrew; BLE advertising is connectionless at protocol level. Repo summary asserts BTM equality across three collections but supplies no hashes here. | Exact external reachability/state, controller/chip firmware, BTM parser chain, independent NCA equality. | Provenanced BTM artifacts/hashes, reverse-engineered call path, BLE transmitter/sniffer and system observability, identified target. Offline AD corpus prepared only. | Captured payload reaches identified parser and causes reproducible target abnormality with controlled baseline. | Capture proves safe reject/ignore/normal return for tested corpus in identified state/build. | **NOT TESTED; no vuln demonstrated.** |

## Evidence boundary

- Public standards/references establish format and protocol facts only.
- Repository text records prior static claims; where binaries/manifests are absent, they are labeled **repository-reported** rather than independently confirmed here.
- Python scripts generate offline test inputs. No generated corpus was transmitted to NFC, USB, Bluetooth, or a Switch.
- REA MCP tools were not available in the active tool set; no REA evidence is claimed. This limited public-source/repository review proceeded without it.

See [T1](T1_NFC_AMIIBO_RESEARCH.md), [T3](T3_USB_HID_RESEARCH.md), and [T4](T4_BLUETOOTH_RESEARCH.md). New unique findings and limitations are added to the canonical [RESEARCH_SUMMARY.md](../../RESEARCH_SUMMARY.md).

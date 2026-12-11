# WC-01 DNS lab — first console test results (2026-12-11)

**Lab version:** v2.6 ("Phase 12 mode") — no `X-Organization: Nintendo`
header on any HTTP response, DNS forwarding ON by default with an
auto-detected upstream resolver, both `conntest.nintendowifi.net` and
`ctest.cdn.nintendo.net` answered with the lab machine's LAN IP.
**Date:** 2026-12-11. **Scope:** delivery of the test page into the Switch
WifiWebAuthApplet, baseline page, and the bounded 5-step XPath probe
(`pages/xpath_probe.html` + `probe.js`: simple path, predicate,
XPathEvaluator `createExpression`, `count()` function, axes).

**Overall verdict: the applet opens and the probe completes normally.
No crash, no freeze, no reachability evidence for WC-01. No vulnerability
confirmed, no jailbreak demonstrated.**

## What v2.6 proved (and what it did not)

- **Proved:** the v2.6 portal method delivers our test page into the
  WifiWebAuthApplet on three different tester setups (macOS, Windows,
  Linux). Baseline + full 5-step XPath probe completed normally on two
  consoles.
- **Not proved:** WC-01 reachability. A normal probe finish only shows
  XPathEvaluator works; it does not show the `evaluatePredicate` path
  from the static WC-01 finding was reached. A crash/freeze/error would
  have been reachability evidence — none occurred.
- **Not established:** firmware attribution for the successful runs. The
  three logs state no console model or firmware version, so those results
  cannot be attributed to any firmware, including 23.0.1.

## Successful runs (logs in this folder)

| Tester setup | Lab | Result |
|---|---|---|
| macOS (`wc01_lab-macos.log`) | v2.6, started 13:31:49 | Applet opened. Baseline loaded 13:32:09. Probe loaded 13:32:14. All 5 steps ok, three full runs, probe-finished 13:32:23, 13:33:06, 13:36:54. Step results: step-1 nodes=4, step-2 nodes=1, step-3 nodes=3, step-4 nodes=4, step-5 nodes=4. No crash, no freeze. Forwarding confirmed: `receive-lp1.dg.srv.nintendo.net -> FORWARDED`. |
| Windows (`wc01_lab-windows.log`) | v2.6, started 16:26:46 | Applet opened. Baseline loaded 16:31:41. Probe loaded 16:32:08. All 5 steps ok, one full run, probe-finished 16:32:17. Same step results (4, 1, 3, 4, 4). No crash, no freeze. Note: upstream auto-detection found no system resolver on this Windows machine and fell back to 8.8.8.8. |
| Linux (`wc01_lab-linux.log`) | v2.6, started 21:41:26 | Applet opened, test page loaded repeatedly (ctest ANSWERED, GET / 200, 21:41:35–21:43:51). No baseline, no probe, no beacons — the tester did not run the test steps. Applet-open confirmed only. |

## Key finding: `conntest` was never queried

In **none** of the three logs does `conntest.nintendowifi.net` appear at
all. Every HTTP request is `host=ctest.cdn.nintendo.net`. The applet opened
through **ctest alone** — the Switch's portal detection keyed on ctest's
response carrying NO `X-Organization` header (v2.6 Phase 12 mode), not on
conntest. The v2.1–v2.5 assumption that conntest is the trigger host was
wrong; the header on ctest was the actual blocker. This matches the Phase 12
setup (no `X-Organization` header on any response), which also opened the
applet on a physical Switch.

## Blocked testers (filled CSVs in this folder)

| Tester | Console | Firmware | Outcome |
|---|---|---|---|
| Valtranx (`results_valtranx-switch-v2-22.5.0.csv`) | Switch V2 | 22.5.0 | Page opens, but the Switch requests a system update to proceed (step ~4.3). Blocked unless he updates. |
| Winelciaoo (`results_winelciaoo-switch-v2-23.0.1.csv`) | Switch V2 | **23.0.1** | Test page NOT reached; "not target, empty"; blocked for now. This symptom matches v2–v2.5 behaviour (no forwarding), not v2.6 — he likely used an old lab version. He is the only 23.0.1 tester so far, so **there is still no 23.0.1 probe result**. |
| Arumarine (`results_arumarine-switch-oled-23.6.0.csv`) | Switch OLED | 23.6.0 | Page opens, "This feature is not available" — an unavoidable error message. On 23.6.0 the applet path appears blocked at the feature level, at least via this trigger. |

Other blocked reports from the same day (no CSV): a tester whose Switch
"connects to the internet just fine" at guide step 4.3 (v2.4, header on
ctest, no forwarding), and a tester reporting error 2160-8006 ("server
does not respond") from the account flow on v2–v2.5 (empty answers for
Nintendo service hosts). Both are explained by the v2.6 fix.

## Limits and notes

- Repeated `HEAD /` requests every ~3 seconds in the logs are the Switch
  polling the connection — normal, not a test step.
- Two CSVs date the test "11.09.2026", which in European format is
  11 September 2026 — before this lab existed; most likely a typo for
  11 December (the third CSV says 11/12/2026). CSV dates should not be
  relied on.
- Private LAN addresses in the logs were replaced with `<lab-ip>`,
  `<switch-ip>` and `<upstream-ip>` (same replacement throughout each
  log, so laptop vs Switch lines stay distinguishable); local usernames
  in log file paths were replaced with `tester`. All other log content
  is verbatim as received. This follows the same redaction rule as PR #21
  (private lab/console addresses stay out of committed reports).
- The lab package itself (v2.6 ZIP, guide PDF) is not committed here; only
  the test evidence is preserved.

## Files

- `README.md` — this summary.
- `wc01_lab-macos.log`, `wc01_lab-windows.log`, `wc01_lab-linux.log` —
  server logs from the three successful v2.6 runs (verbatim except for the
  username redaction noted above).
- `results_valtranx-switch-v2-22.5.0.csv`,
  `results_winelciaoo-switch-v2-23.0.1.csv`,
  `results_arumarine-switch-oled-23.6.0.csv` — filled result templates
  from the three blocked testers, verbatim.

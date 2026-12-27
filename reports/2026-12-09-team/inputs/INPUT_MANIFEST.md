> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# Team-report input manifest

**Source archive:** reports xyz.zip (user-supplied)
**Archive SHA-256:** e649c7239e2528fd20175922c8838f69ce622fc4aca5414d8d2793053667e2a1
**Scope:** text documents only. No executable attachment was run, no firmware binary was present in the archive, and no key material was read or copied.

| Archive member | Local retained form | Source-member SHA-256 | Notes |
|---|---|---|---|
| reports xyz/WC01_PRIORITY_RESULT_2026-12-09_v2.md | WC01_PRIORITY_RESULT_2026-12-09_v2.md | ab2cbc746ff5c36191980598db90af658ada66eb0ad91b5f72f8f886c3706214 | Retained as Markdown; trailing whitespace normalized |
| reports xyz/D2_Research_Report.md | D2_Research_Report.md | dc5821998fcdad0cd5b2127fc8c620ab2bc5c6c853318cd013123bc1b223fafb | Retained as Markdown; trailing whitespace normalized |
| reports xyz/certblocklist-resource-loading-evidence.md | certblocklist-resource-loading-evidence.md | 7e66d1a5463fd837cf2b7ee92b7d384afddaf063c8a32bc508738fb085ffe750 | Retained as Markdown; trailing whitespace normalized |
| reports xyz/D3_CertBlocklist_TLS_Assessment.md | D3_CertBlocklist_TLS_Assessment.md | f364065e763abcd8c59d9830896fe37ce8ea2961001ced70ed14eecd20bbcd36 | Retained as Markdown; trailing whitespace normalized |
| reports xyz/D5_Research_Report.md | D5_Research_Report.md | 66f1f54648800a7ebf6ef50c347c0693e732adc633bb232c7144989d90cec4c3 | Retained as Markdown; trailing whitespace normalized |
| reports xyz/Pasted 09-12-2026 at 22.45.28.textClipping | D4_STATUS_NOTE.md | 7a37bcff57a41e126d6fda97674c5f7f7baf52c5fb9c19fb7c52205dca6c4d0a | Transcribed from Apple TextClipping; it is a status note, not the underlying report/tests |

The archive also contained macOS __MACOSX resource-fork entries; they are not research evidence and were not retained.

## Declared but missing companion evidence

- D2_WC01_REACHABILITY_EVIDENCE.csv
- D3_CERTBLOCKLIST_EVIDENCE.csv
- The WC01_PRIORITY report’s companion wc01_synthetic_harness.py
- D5’s named evidence CSV / analysis outputs
- D4 desktop test source, fixtures, logs, evidence matrix, and coverage matrix

The consolidated report treats claims requiring those absent companions as source-reported rather than independently reproduced. The archive was not copied into the repository.

## Q11 companion-evidence search (2026-12-09)

**Evidence label:** OBSERVED; **evidence class:** host_experiment (repository/archive inventory).

The missing names listed above were rechecked against the clean repository checkout, the retained members of the user-supplied `reports xyz.zip` (SHA-256 above), and `reports/raw/discord-reports-2026-12-08.zip` (SHA-256 `445e191b015d1749ed95f40d9685a51ab1ee91e05c380c7706ce280db4b7828f`). No exact named companion file was located in those scopes. This is a bounded inventory result, not a claim that the files do not exist elsewhere.

The Discord archive does contain related older CRL material under `reports-4/ssl-crl` and `reports-4/crl-followup`, including scripts, TSV outputs with 11 direct-issuer cases and 11 chain cases, and a follow-up evidence matrix. These are **not established as the D4 desktop test package** and must not be substituted for its reported 25-test source/fixtures/logs/matrices.

| Requested evidence | Status in checked scopes | Needed to promote dependent claims |
|---|---|---|
| `D2_WC01_REACHABILITY_EVIDENCE.csv` | MISSING | Original CSV plus provenance/hash and build-to-address mapping |
| `D3_CERTBLOCKLIST_EVIDENCE.csv` | MISSING | Original CSV plus artifact hashes, call-site evidence and provenance |
| `wc01_synthetic_harness.py` | MISSING | Exact harness source, fixture inputs, command and output |
| D5 evidence CSV / analysis outputs | MISSING | Named source outputs and hashes/provenance |
| D4 desktop test source, fixtures, logs, evidence matrix, coverage matrix | MISSING | Exact test package and fixture/log hashes; related older CRL files are insufficient |

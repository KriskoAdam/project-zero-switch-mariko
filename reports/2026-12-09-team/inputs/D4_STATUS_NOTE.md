> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# D4 supporting research — supplied status note

> Source: Apple TextClipping member from reports xyz.zip. This is a transcribed status note, not the underlying report, fixture, or test evidence.

D4 supporting research completed.

Consolidated X1, B5, S1 and previous CRL research.

Reviewed the upstream OpenSSL 3.5.7–3.5.9 release differences.

Consolidated 25 desktop OpenSSL 3.6.3 test cases, all matching expected outcomes.

Added fixed-time validation of current, expired and wrong-issuer CRLs.

Prepared the final research report, evidence matrix, coverage matrix and reproducible desktop fixture.

Limitations:

Nintendo runtime CRL enforcement: NOT TESTED.

Direct OpenSSL 3.5.7–3.5.9 compatibility comparison: NOT TESTED.

Exact vendor patch equivalence: UNVERIFIED.

All supporting documentation is ready for delivery. The firmware-specific enforcement question remains unresolved.

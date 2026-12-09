# Controlled TLS and CRL runtime observation plan

**Purpose:** define the evidence needed to close the D3/D4 runtime blocker.
**Status:** protocol specification only; `NOT TESTED` on Nintendo firmware or a compatible Horizon runtime.
**Evidence classes:** planning; future observations must be labeled `target_artifact_static`, `host_experiment`, `synthetic`, or `physical_device` as applicable.

## Required compatible runtime capability

The current NHCR harness is insufficient. It does not boot Horizon, create the systemWeb process state, run constructors, reproduce the retail module order, expose FSP/SSL services, or resolve every import. For the examined WebKit NRO sets, the linker leaves 123 function imports and 14 untyped/ambiguous imports unresolved per build; the strict entry guard therefore refuses execution. In addition, `oss_wkc` retains unresolved imports. The Q4 trap policy does not supply successful service responses or a TLS implementation.

Before the trace can run, the environment must be an authorized, build-matched Switch-compatible runtime that can preserve the actual NRO and applet ABI, resolve or faithfully model the needed imports, reproduce context initialization, and record guest entry/return registers. Do not equate the current host loader with that runtime.

## Certificate-blocklist/TLS trace

Use only benign local test fixtures and a loopback endpoint. No external endpoint or physical-console OOM is needed.

1. Record provenance and SHA-256 for the exact `systemWeb`, BrowserDll JSON, `webkit_wkc`, `oss_wkc`, and peer artifacts for each build. Preserve the 23.0.0 and 23.5.0 scopes separately.
2. Start the applet's normal resource-registration path with a known local blocklist fixture. Trace the actual `/browser/certBlocklistCommon.json` open/read result, parser result, and each call to `WKCWebKitSSLRegisterBlackCert` or its build-specific counterpart.
3. At each call boundary capture PC, x0–x7, SP, LR, pointer/length validity, return value, and relevant memory before/after. Follow import relocation to its actual provider. Record any `d2i_X509` result and the exact table insertion/rejection result. Include valid issuer + serial, `serial:null`, empty serial, malformed serial, missing fields, and a benign nonmatching record; do not assume semantic equivalence among them.
4. Install a benign test CA hierarchy and a local TLS server. For each handshake capture the callback's actual entry PC and registers, callback function identity, certificate chain element passed, issuer/serial/fingerprint observed, callback return value, and final TLS verify result. Preserve the exact fixture certificate hashes.
5. Repeat a match and nonmatch with leaf and intermediate certificates where the test CA allows both, plus a cross-signed CA variant. Record the chain order actually delivered by the runtime; do not infer it from desktop OpenSSL.
6. Record handshake success/failure, error/result code, and any process termination. A registration call alone is not enforcement evidence.

## CRL enforcement trace

1. Register a benign, locally generated CRL through the actual retail caller if one exists. Record caller PC, arguments, parse result, `X509_CRL` creation result, `X509_STORE` insertion result, and cleanup/lifetime.
2. Capture actual verification flags and any mutations to `X509_VERIFY_PARAM`, including whether `CRL_CHECK` or `CRL_CHECK_ALL` is active at verification time.
3. Run a controlled matrix: unrevoked current certificate, revoked certificate, expired CRL, wrong-issuer CRL, absent CRL, and a chain with revocation at an intermediate. Reproduce each fixture hash and the final TLS verify code.
4. State explicitly if the verifier never requests a CRL or if no retail caller is reachable. Imported parser/store symbols are not enforcement proof.

## Stop conditions and output

Stop before guest invocation if import resolution, symbol type, function ABI, module initialization, or pointer bounds are unknown. Do not replace missing behavior with guessed success stubs. The result record must include tool/build versions, artifact hashes, trace file hash, exact commands, failures, and explicit `NOT TESTED` fields for every unavailable runtime stage. No TLS or CRL outcome may be claimed until callback entry and final handshake/verification result are both observed in the target-compatible runtime.

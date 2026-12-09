# NHCR Evidence Record

Copy this record for each claim or experiment. Do not combine model output and target/retail observations in one result row.

- **Record ID:**
- **Question / claim:**
- **Jailbreak stage addressed:** (stock entry point / candidate defect / reachability / capability / privilege transition / regression / infrastructure only)
- **Target scope:** (console revision/SoC, HOS, component/build; use `unknown` when not established)
- **Evidence class:** `synthetic` / `host_experiment` / `target_artifact_static` / `public_source` / `physical_device` / `inference`
- **Result status:** `CONFIRMED` / `OBSERVED` / `INFERRED` / `HYPOTHESIS` / `NOT TESTED / UNKNOWN` / `REFUTED`
- **Compatibility label:** `COMPATIBILITY-MODEL` / `HOST-TOOLING` / `TARGET-ARTIFACT` / `RETAIL-HARDWARE` / `NOT APPLICABLE`
- **Source artifact:** logical name, firmware/build, binary SHA-256 if available; never include private absolute paths or secrets in a public record
- **Address basis:** file offset / ELF virtual address / NRO offset / runtime guest address + load base / not applicable
- **Exact function, symbol, or location:**
- **Tool and version:**
- **Environment:** OS, host architecture, runtime/backend version, configuration
- **Procedure:** exact reproducible commands or test steps
- **Input fixture:** benign fixture identifier and hash; do not attach proprietary firmware or keys
- **Observed output:** sanitized trace/result; include run ID and stop reason
- **Interpretation:** what the observation supports
- **Limitations / non-claims:** what it does not establish (for a model, explicitly state it is not proof of retail behavior or exploitability)
- **Reproduction steps:**
- **Reviewer / independent check:** `pending` until completed
- **Next decision:** continue / refine / deprioritize / close, with reason

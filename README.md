# PROJECT ZERO — Software-Only Nintendo Switch Mariko Jailbreak Research

🌐 **[Project website](https://project-zero-research.vercel.app/en)**

**Independent AI-assisted research project** investigating whether a stock Nintendo Switch V2 / Mariko can reach unsigned native code and homebrew without a modchip or hardware modification.

> **Status (2026-12-09): no reproducible vulnerability or software-only jailbreak has been demonstrated by this project.** The target console is owner-reported as HOS 23.0.1; its exact Mariko/T210B01 silicon identity has not been independently verified. No vulnerability or complete exploit chain has been confirmed.

## Join the Project Zero Discord

Interested in Nintendo Switch Mariko security research? Join the community to discuss findings, share ideas, ask questions, and collaborate with other researchers.

**[Join Project Zero on Discord](https://discord.gg/XEMRZxgcY)**

## Support Project Zero

PROJECT ZERO is an independent, volunteer-led research initiative. If you find the work useful and want to help sustain it, you can make a voluntary contribution through either of the links below:

- **[Support via PayPal](https://www.paypal.me/AdamKr1sko)**
- **[Support via Revolut](https://revolut.me/adamdereck)**
- **[Project website — Support page](https://project-zero-research.vercel.app/en#support)**

Contributions help cover project operating costs, including AI service credits and API tokens used for code analysis, research assistance and documentation, as well as subscriptions to software and research tools.

Support is entirely voluntary. It does not purchase access, influence research conclusions, guarantee findings, or promise a jailbreak or any other specific outcome. PROJECT ZERO is independent and is not affiliated with, endorsed by, or sponsored by Nintendo.

## Research status

The project has investigated the Wi-Fi Web Auth applet, public browser/runtime metadata, USB/MTP behavior, public exploit claims, binary-inspection tooling, and synthetic differential models. The physical applet and MTP tests produced bounded observations, not an exploit. The parser and disassembler have been tested on synthetic fixtures and local homebrew—not Nintendo firmware..

The project now has static analysis of supplied BrowserDll and openWeb artifacts labeled HOS 23.0.0 and 23.5.0, plus bounded openWeb/system reviews for HOS 23.0.1. The strongest lead is a conditional allocation-failure null-use pattern in 23.5.0 WebCore; reachability and runtime impact are not established. Certificate/CRL enforcement and applet IPC paths also remain partly unresolved. A bounded host-side AArch64 compatibility harness maps and links selected NRO modules but does not execute target instructions or boot Horizon. See the [consolidated report](FINAL_RESEARCH_REPORT.md) and [9 December team synthesis](reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md) for scope, confidence, and limitations.

## One source of truth

All current findings, evidence boundaries, artifact status, closed leads, blockers, and priorities are maintained in **[RESEARCH_SUMMARY.md](RESEARCH_SUMMARY.md)**. The detailed cross-report synthesis is **[FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md)**. BrowserDll findings labeled HOS 23.0.0/23.5.0 are not automatically attributable to the owner-reported HOS 23.0.1 target. Preserve source code, tests, raw captures and machine-readable datasets as supporting evidence; avoid duplicate reports for each experiment.

## Shared AI research knowledge

The repository includes a metadata-only knowledge layer for AI-assisted contributors. Start with [AGENTS.md](AGENTS.md), then read [research/knowledge/README.md](research/knowledge/README.md) and [research/knowledge/index.json](research/knowledge/index.json) to locate existing work before starting a new analysis. The index is a navigation aid, not evidence; always inspect the underlying source documents. Authorized artifact metadata belongs in `research/knowledge/artifact_registry.json`. Proprietary firmware, keys, console dumps, and private captures must not be added to the public repository.

## Contributing

Reverse engineers, Switch homebrew developers, embedded developers, security researchers, and AI-agent builders are welcome. Read [AI_AGENTS.md](AI_AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [SECURITY.md](SECURITY.md). Contributions should add reproducible evidence, not speculative report volume.

## Repository map

- RESEARCH_SUMMARY.md — project source-of-truth summary.
- reports/2026-12-09-team/ — dated synthesis, preserved team inputs, and source/archive manifest.
- runtime/horizon-compat/ — NHCR-02 bounded synthetic AArch64 compatibility runtime, tests, and host-only result artifacts.
- FINAL_RESEARCH_REPORT.md — consolidated detailed findings from the 9 December 2026 research package.
- lab/, scripts/, tools/, tests/ — code, experiments, parsers, diagnostics and tests.
- reports/raw/ and reports/project-zero-local/raw/ — sanitized raw evidence.
- reports/vulnerabilities.json — machine-readable vulnerability research dataset.
- research/agents/ — research task briefs and agent work products.
- research/knowledge/ — knowledge index, metadata-only artifact registry, and usage guide.
- AGENTS.md — repository-wide AI agent instructions.
- references/ — third-party source excerpts and notices.

## Reproduce host-side checks

Create a virtual environment, install requirements.txt, then run:

```sh
python3 -m unittest discover -s lab/tests -v
python3 -m unittest discover -s tests/workspace-tests -v
python3 scripts/validate_knowledge.py
python3 -m unittest discover -s tests/knowledge -v
(cd tools/phase14-mtp && python3 -m unittest -v test_validate_phase14.py)
```

These checks validate host-side tooling and models. They do not test or jailbreak a Nintendo Switch.

## License

Project-authored code and scripts are MIT licensed; project-authored documentation is CC BY 4.0. Third-party excerpts retain their own license and notices. See [LICENSE](LICENSE).
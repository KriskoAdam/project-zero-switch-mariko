# Local Nintendo Switch Artifact Inventory (2026-12-08)

## Purpose and limits

This is a metadata-only inventory of Switch-related materials observed in one local workspace on 2026-12-08. It does not publish binaries, extracted firmware contents, keys, local absolute paths, or private account data. The local files' provenance and authorization for redistribution were not independently verified. Counts and byte totals are filesystem observations; they do not establish authenticity, device origin, runtime use, or research conclusions.

The repository is public. Nintendo firmware packages, NCA files, extracted firmware components, console dumps, and keys are intentionally excluded. Store any materials that the team is authorized to share through a separately approved access-controlled storage service.

## Observed local collections

| Logical collection | Observed contents | Count | Total bytes | Public repository |
| --- | --- | ---: | ---: | --- |
| BrowserDll 23.0.0 extracted collection | Mixed extracted resources; predominantly PNG assets, with ARC/MSBT/LZ4 and other files | 1,581 | 41,973,848 | Metadata only |
| BrowserDll 23.5.0 extracted collection | Mixed extracted resources; predominantly PNG assets, with ARC/MSBT/LZ4 and other files | 1,577 | 41,856,459 | Metadata only |
| BrowserDll candidate NCA collection | NCA files proposed for comparison; contents not independently verified | 2 | 84,241,920 | Metadata only |
| Firmware collection A | NCA files; exact firmware release not verified | 238 | 340,384,768 | Metadata only |
| Firmware collection B | NCA files; exact firmware release not verified | 238 | 340,438,016 | Metadata only |
| Switch firmware package collection | Two ZIP packages labelled 23.0.0 and 23.5.0, two NCA files, and one additional filesystem item | 5 | 765,145,812 | Metadata only |
| Analysis outputs | Mixed research and extraction outputs; mostly PNG files | 3,557 | 437,987,055 | Metadata only |
| Local tooling and supporting data | Mixed code and data; contents not reviewed | 1,024 | 13,709,156 | Excluded pending review |
| SystemWeb/OpenWeb extracted outputs, 23.0.0 | NSO/ELF, NPDM, NRR and build metadata for systemWeb/openWeb | 13 | 57,499,318 | Metadata only |
| SystemWeb/OpenWeb extracted outputs, 23.5.0 | NSO/ELF, NPDM, NRR and build metadata for systemWeb/openWeb | 15 | 57,621,165 | Metadata only |

The BrowserDll directories are labelled 23.0.0 and 23.5.0 locally. That folder label is not independently verified firmware provenance. Existing published analysis is catalogued separately in the [knowledge index](../knowledge/index.json), including the [BrowserDll progress report](../../reports/2026-12-04-browserdll-progress-report.md).

A local tooling collection was also observed, but is omitted from the artifact registry because its contents need a separate security and redistribution review. Local research text files and archives are not copied by this inventory; their contents need source-by-source review, redaction, and comparison with published reports before any additional public release.

## Integrity and provenance

No hashes are recorded here. The local files have not been independently authenticated, and the repository policy requires exact SHA-256 values calculated from the exact authorized bytes before registering a verified artifact. The registry therefore records the collections as local-only, with their provenance and hashes explicitly unverified.

## Scope of this inventory

The scan covered `Documents/switch` and `Documents/files`, plus Nintendo binary extensions across the user home while pruning system, application, cache, and dependency folders. It found additional extracted SystemWeb/OpenWeb outputs for 23.0.0 and 23.5.0. It cannot prove that every Switch-related file on the computer was found. No files were moved, modified, or uploaded.

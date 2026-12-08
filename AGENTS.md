# PROJECT ZERO — Repository Agent Instructions

These instructions apply to every AI coding/research agent working in this repository.

## Required first steps
1. Read `AI_AGENTS.md` for the project mission, research roles, required report fields, and safety/evidence rules.
2. Read `RESEARCH_SUMMARY.md` and `ROADMAP.md` before proposing a new research direction.
3. Read `research/knowledge/README.md` and `research/knowledge/index.json` before searching or analyzing existing work.
4. Check the index for an existing artifact, report, experiment, or unresolved question before creating duplicate work.

## Knowledge-system rules
- Treat `RESEARCH_SUMMARY.md` as the single narrative source of truth; supporting reports and raw evidence do not silently supersede it.
- Treat the knowledge index as a navigation/catalog layer, not as evidence and not as a substitute for reading cited sources.
- Treat artifact registry entries as metadata only. A path or hash does not prove authenticity, runtime use, or security impact.
- Never invent missing paths, hashes, firmware versions, callers, test results, or artifact availability. Use `unknown`, `not supplied`, or `not verified`.
- Preserve source files. Add or update metadata without deleting existing reports, evidence, or user data.
- Do not commit proprietary firmware, console dumps, keys, credentials, personal data, Discord exports, or unredacted private captures.
- Do not place secrets in prompts, reports, logs, test fixtures, or the index.
- Do not send confidential firmware, unpublished vulnerabilities, private member data, credentials, or exploit details to an external/free-tier model unless the project has explicitly approved the provider and disclosure.

## Evidence discipline
Every material claim must be labelled as one of:
- **CONFIRMED** — directly supported by reproducible evidence in the stated scope.
- **OBSERVED** — directly seen in a source or test, without implying broader behavior.
- **INFERRED** — interpretation supported by observations; explain the reasoning.
- **HYPOTHESIS** — a testable possibility, not established.
- **NOT TESTED / UNKNOWN** — evidence is absent or the required validation has not occurred.
- **REFUTED** — contradicted by reproducible evidence in the stated scope.

Always distinguish:
- physical Mariko device results;
- Nintendo/Horizon target artifact analysis;
- public-source/documentary research;
- host-side experiments;
- synthetic fixtures or simulations;
- inference.

An API, changed function, crash, string, import, or host-side result is not automatically a vulnerability or an exploit primitive. Erista, Mariko, and Switch 2 results are not interchangeable. Never claim a jailbreak or complete exploit chain unless the relevant path is independently reproducible.

## Change and review workflow
- Work on a dedicated branch; do not commit directly to `main`.
- Keep changes scoped, additive, and reviewable. Do not delete or rewrite historical evidence to make it fit a new interpretation.
- Add source metadata and validation tests when adding knowledge-system records.
- Run `python3 scripts/validate_knowledge.py` and `python3 -m unittest discover -s tests/knowledge -v` before proposing changes to the knowledge system.
- Report exactly what was and was not validated. Do not claim tests ran if they did not.
- Submit changes through a Pull Request for human review. The agent must not merge its own research conclusions or mark findings verified without independent human review.

For the full research protocol and specialist roles, follow `AI_AGENTS.md`.
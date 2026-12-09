# Horizon Compatibility Runtime

This local harness executes bounded AArch64 code with Unicorn, loads NRO images and applies supported dynamic relocations, links unique compatible symbols among local NRO sets, and provides explicit guest allocation, import hooks, deterministic allocation failure, callback dispatch, and JSON traces. It does not boot Horizon or provide a complete Switch system runtime. NRO imports without an explicit handler or unique local provider stop fail-closed; unresolved globals prevent normal function invocation.

The first executable slice is an intentionally small WC-01-shaped compatibility model: the synthetic guest requests an allocation; on an injected failure it selects configured force-termination/callback states, may yield at a notifier import, run a registered AArch64 callback fixture, resume, and fault on the subsequent null read. These semantics and instruction bytes were authored for this harness, not recovered Nintendo code behavior. See `NHCR-02_RUNTIME_REPORT.md` for the recorded run and evidence limits.

See `ARCHITECTURE.md`, `docs/adr/0001-execution-backend-selection.md`, `docs/EVIDENCE_TEMPLATE.md`, and `docs/WC01_SCOPE.md`.

From this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check PYTHON=.venv/bin/python
make info PYTHON=.venv/bin/python
make demo PYTHON=.venv/bin/python
make test PYTHON=.venv/bin/python
.venv/bin/python -m horizon_compat_runtime load-nro --nro /path/to/module.nro --base 0x100000000
.venv/bin/python -m horizon_compat_runtime load-nro-set --nro-dir /path/to/netfront/core_3/Default/cfi_nncfi
.venv/bin/python -m horizon_compat_runtime verify-nro-elf --nro /path/to/module.nro --elf /path/to/extracted.elf
```

`make demo` runs the bundled synthetic AArch64 fixture. Set `--fail-allocation 0` by invoking the CLI directly to observe the success branch. The output is always labeled `synthetic` and `COMPATIBILITY-MODEL`; it does not establish retail callback configuration, no-memory notifier behavior, termination, reachability, or exploitability.

`load-nro` maps one module and applies relocations but does not call its entrypoint, constructors, or a target function. `load-nro-set` links the five local NetFront NROs when there is exactly one compatible local export, using name, ELF function/object kind, visibility, and binding; it leaves other imports unresolved and does not claim equivalence to Nintendo's loader. `verify-nro-elf` checks the extracted `.text` byte mapping without executing target code. These target-artifact operations are local only.

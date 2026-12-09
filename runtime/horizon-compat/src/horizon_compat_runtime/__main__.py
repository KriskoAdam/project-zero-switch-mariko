"""CLI for the bounded synthetic compatibility runtime."""

import argparse
import json
import platform

import unicorn

from .wc01_model import SyntheticWC01Runtime
from .contracts import GuestAddress
from .nro import NroModuleLoader, verify_extracted_elf_text
from .registry import UnsupportedImportRegistry
from .trace import InMemoryTrace
from .unicorn_backend import UnicornAArch64Backend


def main() -> None:
    parser = argparse.ArgumentParser(prog="horizon-compat")
    parser.add_argument("command", choices=("info", "demo", "load-nro", "load-nro-set",
                                             "verify-nro-elf"), nargs="?", default="info")
    parser.add_argument("--fail-allocation", type=int, default=1,
                        help="1-based guest-allocation ordinal to fail; 0 disables injection")
    parser.add_argument("--force-terminate", action="store_true",
                        help="select the synthetic notifier force-termination branch")
    parser.add_argument("--no-callback", action="store_true",
                        help="leave the synthetic no-memory callback slot empty")
    parser.add_argument("--run-id", default="nhcr-demo-001")
    parser.add_argument("--output", help="write deterministic JSON result to a file")
    parser.add_argument("--nro", help="local NRO path for the load-nro command")
    parser.add_argument("--nro-dir", help="directory containing local NRO dependencies for load-nro-set")
    parser.add_argument("--elf", help="extracted ELF path for verify-nro-elf")
    parser.add_argument("--base", type=lambda x: int(x, 0), default=0x100000000)
    args = parser.parse_args()
    if args.command == "info":
        print("Nintendo Horizon Compatibility Runtime")
        print(f"backend: Unicorn {unicorn.__version__} / AArch64")
        print(f"host: {platform.system()} {platform.machine()} / Python {platform.python_version()}")
        print("target execution: bounded and explicit; NRO loading is available but not automatic")
        return
    if args.command == "load-nro":
        if not args.nro:
            parser.error("load-nro requires --nro PATH")
        trace = InMemoryTrace(args.run_id, "host_experiment/TARGET-ARTIFACT-LOAD")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        module = NroModuleLoader(backend, registry, trace).load(args.nro, GuestAddress(args.base))
        result = {"evidence_class": "host_experiment", "compatibility_label": "COMPATIBILITY-MODEL",
                  "execution_performed": False, "module": module.summary(), "trace": trace.to_dict()}
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as stream:
                stream.write(encoded)
        print(encoded, end="")
        return
    if args.command == "load-nro-set":
        if not args.nro_dir:
            parser.error("load-nro-set requires --nro-dir PATH")
        from pathlib import Path
        directory = Path(args.nro_dir)
        names = ("libfont.nro", "peer_wkc.nro", "cairo_wkc.nro", "oss_wkc.nro", "webkit_wkc.nro")
        paths = [directory / name for name in names]
        missing = [str(path) for path in paths if not path.is_file()]
        if missing:
            parser.error("module set is incomplete: " + ", ".join(missing))
        trace = InMemoryTrace(args.run_id, "host_experiment/TARGET-MODULE-SET-LOAD")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        loaded = NroModuleLoader(backend, registry, trace).load_set(paths, GuestAddress(args.base))
        result = {"evidence_class": "host_experiment", "compatibility_label": "COMPATIBILITY-MODEL",
                  "execution_performed": False, "module_set": loaded.link_report,
                  "modules": [module.summary() for module in loaded.modules]}
        loaded.unload()
        result["trace"] = trace.to_dict()
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as stream:
                stream.write(encoded)
        print(encoded, end="")
        return
    if args.command == "verify-nro-elf":
        if not args.nro or not args.elf:
            parser.error("verify-nro-elf requires --nro PATH --elf PATH")
        result = verify_extracted_elf_text(args.nro, args.elf)
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as stream:
                stream.write(encoded)
        print(encoded, end="")
        return
    failure = None if args.fail_allocation == 0 else args.fail_allocation
    result = SyntheticWC01Runtime(failure, args.run_id,
                                  force_terminate=args.force_terminate,
                                  callback_registered=not args.no_callback).run()
    result["environment"] = {"python": platform.python_version(), "platform": platform.platform(),
                             "backend": f"Unicorn {unicorn.__version__}", "evidence_class": "synthetic",
                             "compatibility_label": "COMPATIBILITY-MODEL"}
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as stream:
            stream.write(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()

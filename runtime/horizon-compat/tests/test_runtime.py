"""Self-contained tests for runtime boundaries and synthetic NRO linking."""

from __future__ import annotations

import struct
import unittest

from horizon_compat_runtime.contracts import (
    FaultPlan, GuestAddress, MemoryPermissions, StopReason,
)
from horizon_compat_runtime.faults import DeterministicFaultInjector
from horizon_compat_runtime.memory import GuestMemoryError, UnicornGuestMemory
from horizon_compat_runtime.nro import NroModuleLoader
from horizon_compat_runtime.registry import UnsupportedImportRegistry
from horizon_compat_runtime.trace import InMemoryTrace
from horizon_compat_runtime.unicorn_backend import UnicornAArch64Backend
from horizon_compat_runtime.wc01_model import SyntheticWC01Runtime


def minimal_nro(*, export_mock: bool = False) -> bytes:
    """Create a tiny NRO with one function import and RELA/RELR data relocations."""
    image = bytearray(0x3000)
    struct.pack_into("<I", image, 4, 0x100)  # NRO start -> MOD0
    image[0x10:0x14] = b"NRO0"
    struct.pack_into("<III", image, 0x14, 0, len(image), 0)
    struct.pack_into("<II", image, 0x20, 0x0000, 0x1000)
    struct.pack_into("<II", image, 0x28, 0x1000, 0x1000)
    struct.pack_into("<II", image, 0x30, 0x2000, 0x1000)
    struct.pack_into("<I", image, 0x38, 0x1000)

    image[0x100:0x104] = b"MOD0"
    struct.pack_into("<8i", image, 0x104, 0x500, 0x2E10, 0x3E10, 0, 0, 0, 0, 0)

    tags = [
        (6, 0x800), (5, 0x900), (10, 0x20), (11, 24),
        (7, 0xA00), (8, 24), (9, 24),
        (23, 0xA18), (2, 48), (20, 7),
        (36, 0xB00), (35, 8), (37, 8), (0, 0),
    ]
    for index, pair in enumerate(tags):
        struct.pack_into("<qQ", image, 0x600 + index * 16, *pair)

    struct.pack_into("<IBBHQQ", image, 0x818, 1, 0x12, 0, 1 if export_mock else 0,
                     0x80 if export_mock else 0, 4 if export_mock else 0)
    struct.pack_into("<IBBHQQ", image, 0x830, 0, 0x12, 0, 1, 0x200, 16)
    image[0x900:0x90D] = b"\0mock_import\0"
    struct.pack_into("<QQq", image, 0xA00, 0x2110, 1027, 0x80)
    struct.pack_into("<QQq", image, 0xA18, 0x2100, (1 << 32) | 1026, 0)
    struct.pack_into("<QQq", image, 0xA30, 0x2128, (2 << 32) | 1026, 0)
    struct.pack_into("<Q", image, 0xB00, 0x2120)
    struct.pack_into("<Q", image, 0x2120, 0x100)
    return bytes(image)


class RuntimeTests(unittest.TestCase):
    def test_synthetic_allocation_failure_executes_guest_callback(self) -> None:
        result = SyntheticWC01Runtime(1, "unittest-fail").run()
        self.assertEqual(result["stop_reason"], StopReason.INVALID_MEMORY.value)
        self.assertFalse(result["allocation_succeeded"])
        self.assertTrue(result["no_memory_callback_invoked"])
        kinds = [event["kind"] for event in result["trace"]["events"]]
        self.assertIn("callback_guest_marker", kinds)
        self.assertEqual(kinds[-1], "run_stop")

    def test_synthetic_allocation_success_skips_callback(self) -> None:
        result = SyntheticWC01Runtime(None, "unittest-success").run()
        self.assertEqual(result["stop_reason"], StopReason.RETURNED.value)
        self.assertTrue(result["allocation_succeeded"])
        self.assertFalse(result["no_memory_callback_invoked"])

    def test_synthetic_null_with_empty_callback_returns_then_faults(self) -> None:
        result = SyntheticWC01Runtime(1, "unittest-empty-slot", callback_registered=False).run()
        self.assertEqual(result["stop_reason"], StopReason.INVALID_MEMORY.value)
        self.assertFalse(result["no_memory_callback_invoked"])
        kinds = [event["kind"] for event in result["trace"]["events"]]
        self.assertIn("no_memory_callback_absent", kinds)

    def test_synthetic_force_terminate_stops_before_null_use(self) -> None:
        result = SyntheticWC01Runtime(1, "unittest-force", force_terminate=True).run()
        self.assertEqual(result["stop_reason"], StopReason.FORCE_TERMINATED.value)
        self.assertFalse(result["no_memory_callback_invoked"])
        kinds = [event["kind"] for event in result["trace"]["events"]]
        self.assertNotIn("callback_guest_marker", kinds)
        self.assertNotIn("callback_fault", kinds)

    def test_instruction_budget_applies_across_guest_callback(self) -> None:
        result = SyntheticWC01Runtime(1, "unittest-callback-limit").run(instruction_limit=14)
        self.assertEqual(result["stop_reason"], StopReason.LIMIT_REACHED.value)
        self.assertEqual(result["instructions_executed"], 14)

    def test_guest_memory_bounds_free_and_fault_ordinal(self) -> None:
        trace = InMemoryTrace("unittest-memory")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        faults = DeterministicFaultInjector(FaultPlan(fail_allocation_ordinal=2))
        memory = UnicornGuestMemory(backend, faults, trace, max_allocation_size=64)
        ptr = memory.allocate(16, tag="first")
        memory.write(ptr, b"0123456789abcdef")
        self.assertEqual(memory.read(ptr, 16), b"0123456789abcdef")
        with self.assertRaises(GuestMemoryError):
            memory.read(GuestAddress(int(ptr) + 15), 2)
        with self.assertRaises(MemoryError):
            memory.allocate(16, tag="injected-second")
        memory.free(ptr)
        with self.assertRaises(GuestMemoryError):
            memory.free(ptr)

    def test_unknown_import_stops_fail_closed(self) -> None:
        trace = InMemoryTrace("unittest-import")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        base = GuestAddress(0x41000000)
        backend.map_memory(base, 0x1000, MemoryPermissions.READ | MemoryPermissions.WRITE |
                          MemoryPermissions.EXECUTE)
        backend.write_memory(base, (0x94000004).to_bytes(4, "little"))
        backend.write_register("x30", int(base) + 0x100)
        backend.install_import_hook(GuestAddress(int(base) + 0x10), module="missing", symbol="api")
        result = backend.run(base, until=GuestAddress(int(base) + 0x100), instruction_limit=8)
        self.assertEqual(result.stop_reason, StopReason.UNSUPPORTED_IMPORT)

    def test_nro_rela_relr_import_thunk_and_unload(self) -> None:
        trace = InMemoryTrace("unittest-nro")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        loader = NroModuleLoader(backend, registry, trace)
        path = ".test-synthetic.nro"
        with open(path, "wb") as stream:
            stream.write(minimal_nro())
        try:
            module = loader.load(path, GuestAddress(0x50000000))
            self.assertEqual(module.relocation_counts["1026"], 2)
            self.assertEqual(module.relocation_counts["1027"], 1)
            self.assertEqual(module.relocation_counts["RELR"], 1)
            self.assertEqual(module.unresolved_functions, ["mock_import"])
            self.assertEqual(module.import_stub_addresses.keys(), {"mock_import"})
            self.assertEqual(int.from_bytes(backend.read_memory(GuestAddress(0x50002128), 8), "little"),
                             0x50000200)
            self.assertEqual(int.from_bytes(backend.read_memory(GuestAddress(0x50002100), 8), "little"),
                             int(module.import_stub_addresses["mock_import"]))
            self.assertEqual(int.from_bytes(backend.read_memory(GuestAddress(0x50002110), 8), "little"),
                             0x50000080)
            self.assertEqual(int.from_bytes(backend.read_memory(GuestAddress(0x50002120), 8), "little"),
                             0x50000100)
            self.assertEqual(backend.read_memory(GuestAddress(0x50002F10), 0x1000), b"\0" * 0x1000)
            module.unload()
            self.assertFalse(module.loaded)
            module2 = loader.load(path, GuestAddress(0x50000000))
            module2.unload()
        finally:
            import os
            os.unlink(path)

    def test_nro_module_set_resolves_unique_typed_export(self) -> None:
        trace = InMemoryTrace("unittest-nro-set")
        registry = UnsupportedImportRegistry()
        backend = UnicornAArch64Backend(registry, trace)
        loader = NroModuleLoader(backend, registry, trace)
        requester_path = ".test-requester.nro"
        provider_path = ".test-provider.nro"
        duplicate_path = ".test-provider-duplicate.nro"
        with open(requester_path, "wb") as stream:
            stream.write(minimal_nro())
        with open(provider_path, "wb") as stream:
            stream.write(minimal_nro(export_mock=True))
        with open(duplicate_path, "wb") as stream:
            stream.write(minimal_nro(export_mock=True))
        try:
            loaded = loader.load_set([requester_path, provider_path], GuestAddress(0x60000000),
                                     stride=0x10000)
            requester, provider = loaded.modules
            self.assertEqual(requester.linked_functions, ["mock_import"])
            self.assertTrue(requester.execution_ready)
            self.assertTrue(provider.execution_ready)
            self.assertEqual(int.from_bytes(backend.read_memory(GuestAddress(0x60002100), 8), "little"),
                             0x60010080)
            loaded.unload()
            ambiguous = loader.load_set([requester_path, provider_path, duplicate_path],
                                        GuestAddress(0x60000000), stride=0x10000)
            self.assertFalse(ambiguous.modules[0].execution_ready)
            self.assertIn("mock_import", ambiguous.modules[0].unresolved_functions)
            self.assertIn("mock_import", ambiguous.link_report["modules"][0]["ambiguous_imports"])
            ambiguous.unload()
        finally:
            import os
            os.unlink(requester_path)
            os.unlink(provider_path)
            os.unlink(duplicate_path)


if __name__ == "__main__":
    unittest.main()

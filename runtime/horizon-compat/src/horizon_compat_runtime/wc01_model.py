"""Small synthetic WC-01 state model; explicitly not Nintendo runtime logic."""

from __future__ import annotations

from .callbacks import CallbackDispatcherModel
from .coordinator import RuntimeCoordinator
from .contracts import FaultPlan, GuestAddress, ImportCall, ImportResult, MemoryPermissions, StopReason
from .faults import DeterministicFaultInjector
from .memory import UnicornGuestMemory
from .registry import UnsupportedImportRegistry
from .trace import InMemoryTrace
from .unicorn_backend import UnicornAArch64Backend


CODE_BASE = GuestAddress(0x10000000)
EXIT_SENTINEL = GuestAddress(0x10000300)
ALLOC_IMPORT = GuestAddress(0x10000080)
NOTIFY_IMPORT = GuestAddress(0x10000084)
CALLBACK_MARK_IMPORT = GuestAddress(0x10000088)
CALLBACK_ENTRY = GuestAddress(0x10000100)
CALLBACK_EXIT = GuestAddress(0x10000200)


class SyntheticWC01Runtime:
    """Runs one harmless guest fixture through modeled allocator/notifier/callback imports."""

    def __init__(self, fail_allocation_ordinal: int | None, run_id: str, *,
                 force_terminate: bool = False, callback_registered: bool = True) -> None:
        self.trace = InMemoryTrace(run_id)
        self.faults = DeterministicFaultInjector(FaultPlan(fail_allocation_ordinal))
        self.imports = UnsupportedImportRegistry()
        self.backend = UnicornAArch64Backend(self.imports, self.trace)
        self.memory = UnicornGuestMemory(self.backend, self.faults, self.trace)
        self.callbacks = CallbackDispatcherModel(self.trace)
        self.callback_observed = False
        self.force_terminate = force_terminate
        self.callback_registered = callback_registered
        self.alloc_result = 0
        if callback_registered:
            self.callbacks.register_guest("no_memory", CALLBACK_ENTRY)
        self.imports.register("wkc_model", "allocate", self._allocate)
        self.imports.register("wkc_model", "notify_no_memory", self._notify)
        self.backend.install_import_hook(ALLOC_IMPORT, module="wkc_model", symbol="allocate")
        self.backend.install_import_hook(NOTIFY_IMPORT, module="wkc_model", symbol="notify_no_memory")
        self.imports.register("wkc_model", "callback_marker", self._mark_callback)
        self.backend.install_import_hook(CALLBACK_MARK_IMPORT, module="wkc_model", symbol="callback_marker")

    def _allocate(self, call: ImportCall) -> ImportResult:
        size = call.argument_registers["x0"]
        try:
            address = self.memory.allocate(size, alignment=16, tag="wc01-synthetic")
        except MemoryError:
            self.alloc_result = 0
        else:
            self.alloc_result = int(address)
        return ImportResult({"x0": self.alloc_result})

    def _notify(self, _call: ImportCall) -> ImportResult:
        requested_size = _call.argument_registers["x0"]
        self.trace.emit("no_memory_notifier", source="synthetic guest branch",
                        requested_size=requested_size, force_terminate=self.force_terminate,
                        callback_registered=self.callbacks.is_registered("no_memory"))
        if self.force_terminate:
            self.trace.emit("force_terminate", origin="synthetic notifier model")
            return ImportResult({}, stop_reason=StopReason.FORCE_TERMINATED,
                                detail="force-termination flag configured in compatibility model")
        if not self.callbacks.is_registered("no_memory"):
            self.trace.emit("no_memory_callback_absent")
            return ImportResult({"x0": 0}, detail="synthetic notifier returns with an empty callback slot")
        self.callbacks.schedule("no_memory", (requested_size,))
        return ImportResult({"x0": 0}, yield_to_host=True,
                            detail="dispatch registered synthetic AArch64 callback")

    def _mark_callback(self, call: ImportCall) -> ImportResult:
        self.callback_observed = True
        self.trace.emit("callback_guest_marker", argument=call.argument_registers["x0"])
        return ImportResult({"x0": call.argument_registers["x0"]})

    @staticmethod
    def _fixture_words() -> tuple[int, ...]:
        # save LR; request 64 bytes; call allocator; preserve pointer; restore LR;
        # on null call notifier(request_size); then dereference original pointer.
        # Both success and non-null callback paths return to the original caller.
        # BLs enter intercepted import slots. Success skips the notifier/callback.
        return (0xAA1E03F4, 0xD2800800, 0xAA0003F5, 0x9400001D,
                0xAA0003F3, 0xAA1403FE, 0xB5000093, 0xAA1503E0,
                0x94000019, 0xAA1403FE, 0xF9400262, 0xD2800000,
                0xD65F03C0)

    def run(self, *, instruction_limit: int = 64) -> dict:
        self.backend.map_memory(CODE_BASE, 0x1000,
                                MemoryPermissions.READ | MemoryPermissions.WRITE | MemoryPermissions.EXECUTE)
        code = b"".join(word.to_bytes(4, "little") for word in self._fixture_words())
        self.backend.write_memory(CODE_BASE, code)
        # callback guest code: save LR; bl callback_marker; restore LR; ret.
        callback_words = (0xAA1E03F3, 0x97FFFFE1, 0xAA1303FE, 0xD65F03C0)
        callback_code = b"".join(word.to_bytes(4, "little") for word in callback_words)
        self.backend.write_memory(CALLBACK_ENTRY, callback_code)
        self.backend.write_register("x30", int(EXIT_SENTINEL))
        self.trace.emit("run_start", start=int(CODE_BASE), fixture="synthetic-wc01-alloc-notify-v1",
                        fail_allocation_ordinal=self.faults.plan.fail_allocation_ordinal)
        coordinator = RuntimeCoordinator(self.backend, self.callbacks, self.trace)
        result = coordinator.run(CODE_BASE, until=EXIT_SENTINEL, instruction_limit=instruction_limit)
        self.trace.emit("run_stop", reason=result.stop_reason.value,
                        instructions=result.instructions_executed, final_pc=int(result.snapshot.pc))
        return {"stop_reason": result.stop_reason.value,
                "instructions_executed": result.instructions_executed,
                "allocation_succeeded": self.alloc_result != 0,
                "no_memory_callback_invoked": self.callback_observed,
                "final_registers": dict(result.snapshot.registers),
                "trace": self.trace.to_dict()}

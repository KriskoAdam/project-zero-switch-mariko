"""Backend-neutral contracts for the local compatibility runtime."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntFlag
from typing import Callable, Mapping, NewType, Protocol, Sequence

GuestAddress = NewType("GuestAddress", int)
GuestRegister = str


class MemoryPermissions(IntFlag):
    READ = 1
    WRITE = 2
    EXECUTE = 4


class StopReason(str, Enum):
    RETURNED = "returned"
    LIMIT_REACHED = "limit_reached"
    UNSUPPORTED_IMPORT = "unsupported_import"
    INVALID_MEMORY = "invalid_memory"
    FAULT_INJECTED = "fault_injected"
    EXCEPTION = "exception"
    REQUESTED_STOP = "requested_stop"
    CALLBACK_PENDING = "callback_pending"
    FORCE_TERMINATED = "force_terminated"


class EvidenceClass(str, Enum):
    SYNTHETIC = "synthetic"
    HOST_EXPERIMENT = "host_experiment"
    TARGET_ARTIFACT_STATIC = "target_artifact_static"
    PUBLIC_SOURCE = "public_source"
    PHYSICAL_DEVICE = "physical_device"
    INFERENCE = "inference"


@dataclass(frozen=True)
class CpuSnapshot:
    pc: GuestAddress
    registers: Mapping[GuestRegister, int]


@dataclass(frozen=True)
class ExecutionResult:
    snapshot: CpuSnapshot
    stop_reason: StopReason
    instructions_executed: int
    detail: str | None = None


@dataclass(frozen=True)
class ImportCall:
    module: str
    symbol: str
    address: GuestAddress
    argument_registers: Mapping[GuestRegister, int]
    all_registers: Mapping[GuestRegister, int]


@dataclass(frozen=True)
class ImportResult:
    return_registers: Mapping[GuestRegister, int]
    stop_reason: StopReason | None = None
    detail: str | None = None
    yield_to_host: bool = False


ImportHandler = Callable[[ImportCall], ImportResult]


class ExecutionBackend(Protocol):
    """CPU backend contract. Implementations must impose bounded execution."""

    def map_memory(
        self, base: GuestAddress, size: int, permissions: MemoryPermissions
    ) -> None: ...

    def read_register(self, name: GuestRegister) -> int: ...

    def write_register(self, name: GuestRegister, value: int) -> None: ...

    def install_import_hook(
        self, address: GuestAddress, handler: ImportHandler | None = None,
        module: str = "model", symbol: str = "import",
    ) -> None: ...

    def run(
        self,
        start: GuestAddress,
        *,
        until: GuestAddress | None,
        instruction_limit: int,
    ) -> ExecutionResult: ...

    def request_stop(self, reason: StopReason) -> None: ...


class GuestMemory(Protocol):
    """Guest-address-space contract; guest pointers are never host pointers."""

    def allocate(self, size: int, *, alignment: int = 16, tag: str = "") -> GuestAddress: ...

    def free(self, address: GuestAddress) -> None: ...

    def read(self, address: GuestAddress, size: int) -> bytes: ...

    def write(self, address: GuestAddress, data: bytes) -> None: ...

    def validate(self, address: GuestAddress, size: int, permission: MemoryPermissions) -> bool: ...


@dataclass(frozen=True)
class FaultPlan:
    """Per-run deterministic controls; allocation ordinals are 1-based."""

    fail_allocation_ordinal: int | None = None
    rejected_pointer_ranges: Sequence[tuple[GuestAddress, int]] = ()


class FaultInjector(Protocol):
    def fail_allocation(self, ordinal: int, size: int, tag: str) -> bool: ...

    def reject_pointer(self, address: GuestAddress, size: int) -> bool: ...


class ImportRegistry(Protocol):
    def register(self, module: str, symbol: str, handler: ImportHandler) -> None: ...

    def dispatch(self, call: ImportCall) -> ImportResult: ...


class CallbackDispatcher(Protocol):
    def register(self, callback_id: str, address: GuestAddress) -> None: ...

    def schedule(self, callback_id: str, arguments: Sequence[int]) -> None: ...

    def cancel(self, callback_id: str) -> bool: ...

    def dispatch_next(self) -> bool: ...


@dataclass(frozen=True)
class TraceEvent:
    run_id: str
    sequence: int
    evidence_label: str
    kind: str
    payload: Mapping[str, object]


class TraceSink(Protocol):
    def emit(self, event: TraceEvent) -> None: ...


@dataclass(frozen=True)
class EvidenceRecord:
    record_id: str
    question: str
    target_scope: str
    evidence_class: EvidenceClass
    result_status: str
    compatibility_label: str
    source_artifact: str
    artifact_sha256: str | None
    address_basis: str
    location: str
    tool_versions: Mapping[str, str]
    procedure: Sequence[str]
    observation: str
    limitations: Sequence[str]
    reproduction_steps: Sequence[str]


@dataclass(frozen=True)
class MemoryRegion:
    base: GuestAddress
    size: int
    permissions: MemoryPermissions
    tag: str


class RuntimeErrorBase(RuntimeError):
    """Base class for explicit runtime model errors."""

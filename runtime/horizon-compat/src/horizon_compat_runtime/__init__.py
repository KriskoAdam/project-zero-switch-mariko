"""Backend-neutral contracts for the local Horizon compatibility harness."""

from .contracts import (
    CallbackDispatcher,
    CpuSnapshot,
    EvidenceClass,
    EvidenceRecord,
    ExecutionBackend,
    ExecutionResult,
    FaultInjector,
    FaultPlan,
    GuestAddress,
    GuestMemory,
    ImportCall,
    ImportHandler,
    ImportRegistry,
    ImportResult,
    MemoryPermissions,
    MemoryRegion,
    StopReason,
    TraceEvent,
    TraceSink,
)
from .registry import UnsupportedImport, UnsupportedImportRegistry
from .callbacks import CallbackDispatcherModel
from .coordinator import RuntimeCoordinator
from .faults import DeterministicFaultInjector
from .memory import GuestMemoryError, UnicornGuestMemory
from .trace import InMemoryTrace
from .unicorn_backend import UnicornAArch64Backend
from .nro import LoadedNro, NroFormatError, NroLinkError, NroModuleLoader, verify_extracted_elf_text

__all__ = [
    "CallbackDispatcher",
    "CpuSnapshot",
    "EvidenceClass",
    "EvidenceRecord",
    "ExecutionBackend",
    "ExecutionResult",
    "FaultInjector",
    "FaultPlan",
    "GuestAddress",
    "GuestMemory",
    "ImportCall",
    "ImportHandler",
    "ImportRegistry",
    "ImportResult",
    "MemoryPermissions",
    "MemoryRegion",
    "StopReason",
    "TraceEvent",
    "TraceSink",
    "UnsupportedImport",
    "UnsupportedImportRegistry",
    "CallbackDispatcherModel",
    "RuntimeCoordinator",
    "DeterministicFaultInjector",
    "GuestMemoryError",
    "UnicornGuestMemory",
    "InMemoryTrace",
    "UnicornAArch64Backend",
    "LoadedNro",
    "NroFormatError",
    "NroLinkError",
    "NroModuleLoader",
    "verify_extracted_elf_text",
]

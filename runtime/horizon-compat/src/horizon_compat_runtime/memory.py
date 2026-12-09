"""Bounded guest memory backed by the selected execution engine."""

from __future__ import annotations

from .contracts import GuestAddress, MemoryPermissions, MemoryRegion
from .faults import DeterministicFaultInjector
from .trace import InMemoryTrace


class GuestMemoryError(RuntimeError):
    pass


class UnicornGuestMemory:
    def __init__(self, backend, faults: DeterministicFaultInjector, trace: InMemoryTrace,
                 base: int = 0x30000000, *, max_allocation_size: int = 64 * 1024 * 1024,
                 max_mapped_bytes: int = 512 * 1024 * 1024) -> None:
        self.backend = backend
        self.faults = faults
        self.trace = trace
        self._next = base
        self._regions: dict[int, MemoryRegion] = {}
        self.max_allocation_size = max_allocation_size
        self.max_mapped_bytes = max_mapped_bytes
        self._mapped_bytes = 0

    @property
    def regions(self) -> tuple[MemoryRegion, ...]:
        return tuple(self._regions.values())

    def allocate(self, size: int, *, alignment: int = 16, tag: str = "") -> GuestAddress:
        if size <= 0 or alignment <= 0 or alignment & (alignment - 1):
            raise ValueError("size must be positive and alignment a positive power of two")
        ordinal = self.faults.allocation_count + 1
        if self.faults.next_allocation_fails(size, tag):
            self.trace.emit("allocation_failed", ordinal=ordinal, size=size, tag=tag)
            raise MemoryError(f"injected allocation failure at ordinal {ordinal}")
        page = self.backend.page_size
        mapped_size = (size + page - 1) & ~(page - 1)
        if size > self.max_allocation_size or self._mapped_bytes + mapped_size > self.max_mapped_bytes:
            self.trace.emit("allocation_rejected_by_budget", ordinal=ordinal, size=size, tag=tag,
                            mapped_bytes=self._mapped_bytes)
            raise MemoryError("guest memory budget exceeded")
        base = (self._next + alignment - 1) & ~(alignment - 1)
        base = (base + page - 1) & ~(page - 1)
        self.backend.map_memory(GuestAddress(base), mapped_size,
                                MemoryPermissions.READ | MemoryPermissions.WRITE)
        region = MemoryRegion(GuestAddress(base), size, MemoryPermissions.READ | MemoryPermissions.WRITE, tag)
        self._regions[base] = region
        self._mapped_bytes += mapped_size
        self._next = base + mapped_size
        self.trace.emit("allocation_succeeded", ordinal=ordinal, address=base, size=size, tag=tag)
        return GuestAddress(base)

    def free(self, address: GuestAddress) -> None:
        base = int(address)
        region = self._regions.pop(base, None)
        if region is None:
            raise GuestMemoryError(f"free of unknown allocation 0x{base:x}")
        mapped_size = (region.size + self.backend.page_size - 1) & ~(self.backend.page_size - 1)
        self.backend.unmap_memory(region.base, mapped_size)
        self._mapped_bytes -= mapped_size
        self.trace.emit("free", address=base, size=region.size, tag=region.tag)

    def validate(self, address: GuestAddress, size: int, permission: MemoryPermissions) -> bool:
        if size < 0 or self.faults.reject_pointer(address, size):
            return False
        start, end = int(address), int(address) + size
        for region in self._regions.values():
            region_start, region_end = int(region.base), int(region.base) + region.size
            if region_start <= start and end <= region_end and region.permissions & permission == permission:
                return True
        return False

    def read(self, address: GuestAddress, size: int) -> bytes:
        if not self.validate(address, size, MemoryPermissions.READ):
            raise GuestMemoryError(f"unmapped/out-of-bounds read at 0x{int(address):x} size={size}")
        return self.backend.read_memory(address, size)

    def write(self, address: GuestAddress, data: bytes) -> None:
        if not self.validate(address, len(data), MemoryPermissions.WRITE):
            raise GuestMemoryError(f"unmapped/out-of-bounds write at 0x{int(address):x} size={len(data)}")
        self.backend.write_memory(address, data)

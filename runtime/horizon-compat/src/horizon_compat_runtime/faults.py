"""Per-run deterministic fault injection."""

from __future__ import annotations

from .contracts import FaultPlan, FaultInjector, GuestAddress


class DeterministicFaultInjector(FaultInjector):
    def __init__(self, plan: FaultPlan) -> None:
        self.plan = plan
        self.allocation_count = 0

    def fail_allocation(self, ordinal: int, size: int, tag: str) -> bool:
        return ordinal == self.plan.fail_allocation_ordinal

    def next_allocation_fails(self, size: int, tag: str) -> bool:
        self.allocation_count += 1
        return self.fail_allocation(self.allocation_count, size, tag)

    def reject_pointer(self, address: GuestAddress, size: int) -> bool:
        start = int(address)
        end = start + size
        return any(start < int(base) + length and int(base) < end
                   for base, length in self.plan.rejected_pointer_ranges)

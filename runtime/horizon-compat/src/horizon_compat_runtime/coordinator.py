"""Run guest code while servicing explicit host callbacks at safe points."""

from __future__ import annotations

from dataclasses import replace

from .contracts import ExecutionResult, GuestAddress, StopReason
from .trace import InMemoryTrace


class RuntimeCoordinator:
    def __init__(self, backend, callbacks, trace: InMemoryTrace,
                 callback_instruction_limit: int = 1024) -> None:
        self.backend = backend
        self.callbacks = callbacks
        self.trace = trace
        self.callback_instruction_limit = callback_instruction_limit

    def run(self, start: GuestAddress, *, until: GuestAddress,
            instruction_limit: int) -> ExecutionResult:
        remaining = instruction_limit
        consumed = 0
        pc = start
        last: ExecutionResult | None = None
        while remaining > 0:
            last = self.backend.run(pc, until=until, instruction_limit=remaining)
            consumed += last.instructions_executed
            remaining -= last.instructions_executed
            if last.stop_reason == StopReason.CALLBACK_PENDING:
                dispatched, callback_instructions, _ = self.callbacks.dispatch_next_guest(
                    self.backend, last.snapshot.pc,
                    instruction_limit=min(self.callback_instruction_limit, remaining),
                )
                consumed += callback_instructions
                remaining -= callback_instructions
                if not dispatched:
                    self.trace.emit("callback_dispatch_failed", continuation_pc=int(last.snapshot.pc))
                    reason = self.callbacks.last_callback_stop_reason
                    if reason == StopReason.LIMIT_REACHED:
                        return replace(last, stop_reason=StopReason.LIMIT_REACHED,
                                       instructions_executed=consumed,
                                       detail="instruction budget exhausted in guest callback")
                    return replace(last, stop_reason=StopReason.EXCEPTION,
                                   instructions_executed=consumed,
                                   detail="callback was pending but no guest callback returned")
                if remaining <= 0:
                    snap = self.backend._snapshot()
                    return ExecutionResult(snap, StopReason.LIMIT_REACHED, consumed,
                                           "instruction budget exhausted after callback")
                pc = last.snapshot.pc
                continue
            return replace(last, instructions_executed=consumed)
        if last is None:
            raise ValueError("instruction_limit must be positive")
        return replace(last, stop_reason=StopReason.LIMIT_REACHED,
                       instructions_executed=consumed)

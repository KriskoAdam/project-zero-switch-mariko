"""Deterministic callback slot and queue model."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Sequence
from unicorn.arm64_const import UC_ARM64_REG_NZCV, UC_ARM64_REG_PC, UC_ARM64_REG_SP

from .contracts import GuestAddress, StopReason
from .trace import InMemoryTrace


class CallbackDispatcherModel:
    def __init__(self, trace: InMemoryTrace) -> None:
        self.trace = trace
        self._callbacks: dict[str, tuple[GuestAddress, Callable[[Sequence[int]], None] | None]] = {}
        self._queue: deque[tuple[str, tuple[int, ...]]] = deque()
        self._dispatching = False
        self.last_callback_stop_reason: StopReason | None = None

    def register(self, callback_id: str, address: GuestAddress,
                 callback: Callable[[Sequence[int]], None]) -> None:
        if callback_id in self._callbacks:
            raise ValueError(f"callback already registered: {callback_id}")
        self._callbacks[callback_id] = (address, callback)
        self.trace.emit("callback_registered", callback_id=callback_id, address=int(address))

    def register_guest(self, callback_id: str, address: GuestAddress) -> None:
        if callback_id in self._callbacks:
            raise ValueError(f"callback already registered: {callback_id}")
        self._callbacks[callback_id] = (address, None)
        self.trace.emit("callback_registered", callback_id=callback_id, address=int(address),
                        execution="guest_aarch64")

    def schedule(self, callback_id: str, arguments: Sequence[int]) -> None:
        if callback_id not in self._callbacks:
            raise KeyError(f"callback slot is empty: {callback_id}")
        args = tuple(int(value) for value in arguments)
        self._queue.append((callback_id, args))
        self.trace.emit("callback_scheduled", callback_id=callback_id, arguments=list(args),
                        queue_depth=len(self._queue))

    def cancel(self, callback_id: str) -> bool:
        before = len(self._queue)
        self._queue = deque(item for item in self._queue if item[0] != callback_id)
        cancelled = len(self._queue) != before
        self.trace.emit("callback_cancelled", callback_id=callback_id, cancelled=cancelled)
        return cancelled

    def is_registered(self, callback_id: str) -> bool:
        return callback_id in self._callbacks

    def dispatch_next(self) -> bool:
        if self._dispatching or not self._queue:
            return False
        callback_id, args = self._queue.popleft()
        address, callback = self._callbacks[callback_id]
        if callback is None:
            self._queue.appendleft((callback_id, args))
            raise RuntimeError("callback is a guest function; use dispatch_next_guest")
        self._dispatching = True
        self.last_callback_stop_reason = None
        self.trace.emit("callback_enter", callback_id=callback_id, address=int(address),
                        arguments=list(args))
        try:
            callback(args)
        finally:
            self._dispatching = False
        self.trace.emit("callback_return", callback_id=callback_id)
        return True

    def dispatch_next_guest(self, backend, continuation_pc: GuestAddress,
                            *, instruction_limit: int = 1024,
                            return_sentinel: GuestAddress = GuestAddress(0x10000200)) -> tuple[bool, int, int]:
        if self._dispatching or not self._queue:
            return False, 0, 0
        callback_id, args = self._queue.popleft()
        address, callback = self._callbacks[callback_id]
        if callback is not None:
            self._queue.appendleft((callback_id, args))
            raise RuntimeError("callback is a host model; use dispatch_next")
        saved = {f"x{i}": backend.read_register(f"x{i}") for i in range(31)}
        saved_sp = int(backend.uc.reg_read(UC_ARM64_REG_SP))
        saved_nzcv = int(backend.uc.reg_read(UC_ARM64_REG_NZCV))
        self._dispatching = True
        self.trace.emit("callback_enter", callback_id=callback_id, address=int(address),
                        arguments=list(args), execution="guest_aarch64")
        try:
            for i, value in enumerate(args[:8]):
                backend.write_register(f"x{i}", value)
            backend.write_register("x30", int(return_sentinel))
            result = backend.run(address, until=return_sentinel, instruction_limit=instruction_limit)
            if result.stop_reason != StopReason.RETURNED:
                self.last_callback_stop_reason = result.stop_reason
                self.trace.emit("callback_fault", callback_id=callback_id,
                                stop_reason=result.stop_reason.value, detail=result.detail)
                return False, result.instructions_executed, 0
            callback_return = backend.read_register("x0")
            self.last_callback_stop_reason = StopReason.RETURNED
            self.trace.emit("callback_return", callback_id=callback_id,
                            return_value=callback_return, execution="guest_aarch64")
            return True, result.instructions_executed, callback_return
        finally:
            for i in range(1, 31):
                backend.write_register(f"x{i}", saved[f"x{i}"])
            backend.write_register("x0", locals().get("callback_return", saved["x0"]))
            backend.uc.reg_write(UC_ARM64_REG_SP, saved_sp)
            backend.uc.reg_write(UC_ARM64_REG_NZCV, saved_nzcv)
            backend.uc.reg_write(UC_ARM64_REG_PC, int(continuation_pc))
            self._dispatching = False

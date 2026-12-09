"""Bounded AArch64 Unicorn backend with explicit import hooks."""

from __future__ import annotations

from unicorn import Uc, UcError, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
    UC_ARM64_REG_X6, UC_ARM64_REG_X7, UC_ARM64_REG_X8, UC_ARM64_REG_X9, UC_ARM64_REG_X10,
    UC_ARM64_REG_X11, UC_ARM64_REG_X12, UC_ARM64_REG_X13, UC_ARM64_REG_X14, UC_ARM64_REG_X15,
    UC_ARM64_REG_X16, UC_ARM64_REG_X17, UC_ARM64_REG_X18, UC_ARM64_REG_X19, UC_ARM64_REG_X20,
    UC_ARM64_REG_X21, UC_ARM64_REG_X22, UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X25,
    UC_ARM64_REG_X26, UC_ARM64_REG_X27, UC_ARM64_REG_X28, UC_ARM64_REG_X29, UC_ARM64_REG_X30,
    UC_ARM64_REG_NZCV)

from .contracts import (CpuSnapshot, ExecutionResult, GuestAddress, ImportCall, ImportHandler,
                        ImportResult, MemoryPermissions, StopReason)
from .registry import UnsupportedImport
from .trace import InMemoryTrace


_REGS = {f"x{i}": reg for i, reg in enumerate((UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6,
    UC_ARM64_REG_X7, UC_ARM64_REG_X8, UC_ARM64_REG_X9, UC_ARM64_REG_X10, UC_ARM64_REG_X11,
    UC_ARM64_REG_X12, UC_ARM64_REG_X13, UC_ARM64_REG_X14, UC_ARM64_REG_X15, UC_ARM64_REG_X16,
    UC_ARM64_REG_X17, UC_ARM64_REG_X18, UC_ARM64_REG_X19, UC_ARM64_REG_X20, UC_ARM64_REG_X21,
    UC_ARM64_REG_X22, UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X25, UC_ARM64_REG_X26,
    UC_ARM64_REG_X27, UC_ARM64_REG_X28, UC_ARM64_REG_X29, UC_ARM64_REG_X30))}
_REGS.update({"sp": UC_ARM64_REG_SP, "nzcv": UC_ARM64_REG_NZCV})


class UnicornAArch64Backend:
    page_size = 0x1000
    register_ids = _REGS

    def __init__(self, imports, trace: InMemoryTrace) -> None:
        self.uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.imports = imports
        self.trace = trace
        self._hooks: dict[int, tuple[str, str, ImportHandler | None]] = {}
        self._stop_reason: StopReason | None = None
        self._stop_detail: str | None = None
        self._executed = 0
        self.uc.hook_add(UC_HOOK_CODE, self._on_instruction)

    def map_memory(self, base: GuestAddress, size: int, permissions: MemoryPermissions) -> None:
        perms = 0
        from unicorn import UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC
        if permissions & MemoryPermissions.READ: perms |= UC_PROT_READ
        if permissions & MemoryPermissions.WRITE: perms |= UC_PROT_WRITE
        if permissions & MemoryPermissions.EXECUTE: perms |= UC_PROT_EXEC
        self.uc.mem_map(int(base), size, perms)

    def unmap_memory(self, base: GuestAddress, size: int) -> None:
        self.uc.mem_unmap(int(base), size)

    def read_memory(self, address: GuestAddress, size: int) -> bytes:
        return bytes(self.uc.mem_read(int(address), size))

    def write_memory(self, address: GuestAddress, data: bytes) -> None:
        self.uc.mem_write(int(address), data)

    def read_register(self, name: str) -> int:
        return int(self.uc.reg_read(_REGS[name.lower()]))

    def write_register(self, name: str, value: int) -> None:
        self.uc.reg_write(_REGS[name.lower()], value & 0xFFFFFFFFFFFFFFFF)

    def install_import_hook(self, address: GuestAddress, handler: ImportHandler | None = None,
                            module: str = "model", symbol: str = "import") -> None:
        key = int(address)
        if key in self._hooks:
            raise ValueError(f"import hook already installed at 0x{key:x}")
        self._hooks[key] = (module, symbol, handler)

    def uninstall_import_hook(self, address: GuestAddress) -> None:
        self._hooks.pop(int(address), None)

    def request_stop(self, reason: StopReason, detail: str | None = None) -> None:
        self._stop_reason, self._stop_detail = reason, detail
        self.uc.emu_stop()

    def _snapshot(self) -> CpuSnapshot:
        regs = {name: self.read_register(name) for name in _REGS}
        regs.update({"sp": int(self.uc.reg_read(UC_ARM64_REG_SP)),
                     "nzcv": int(self.uc.reg_read(UC_ARM64_REG_NZCV))})
        return CpuSnapshot(GuestAddress(int(self.uc.reg_read(UC_ARM64_REG_PC))), regs)

    def _on_instruction(self, uc, address, size, _user_data) -> None:
        self._executed += 1
        hook = self._hooks.get(address)
        if hook is None:
            return
        module, symbol, handler = hook
        registers = {name: self.read_register(name) for name in _REGS}
        call = ImportCall(module, symbol, GuestAddress(address),
                          {f"x{i}": registers[f"x{i}"] for i in range(8)}, registers)
        self.trace.emit("import_enter", module=module, symbol=symbol, address=address,
                        args={f"x{i}": registers[f"x{i}"] for i in range(8)})
        try:
            result = handler(call) if handler is not None else self.imports.dispatch(call)
            for name, value in result.return_registers.items():
                self.write_register(name, value)
            self.trace.emit("import_return", module=module, symbol=symbol,
                            registers=dict(result.return_registers), detail=result.detail)
            if result.stop_reason:
                self.request_stop(result.stop_reason, result.detail)
            elif result.yield_to_host:
                self.uc.reg_write(UC_ARM64_REG_PC, registers["x30"])
                self.request_stop(StopReason.CALLBACK_PENDING, result.detail)
            else:
                self.uc.reg_write(UC_ARM64_REG_PC, registers["x30"])
        except UnsupportedImport as exc:
            self.trace.emit("unsupported_import", module=module, symbol=symbol)
            self.request_stop(StopReason.UNSUPPORTED_IMPORT, str(exc))
        except Exception as exc:
            self.trace.emit("import_exception", module=module, symbol=symbol, error=type(exc).__name__)
            self.request_stop(StopReason.EXCEPTION, f"{type(exc).__name__}: {exc}")

    def run(self, start: GuestAddress, *, until: GuestAddress | None,
            instruction_limit: int) -> ExecutionResult:
        if instruction_limit <= 0:
            raise ValueError("instruction_limit must be positive")
        self._stop_reason = self._stop_detail = None
        self._executed = 0
        try:
            self.uc.emu_start(int(start), int(until or 0), count=instruction_limit)
        except UcError as exc:
            reason = StopReason.INVALID_MEMORY if "memory" in str(exc).lower() else StopReason.EXCEPTION
            self._stop_reason, self._stop_detail = reason, str(exc)
        if self._stop_reason is None:
            pc = int(self.uc.reg_read(UC_ARM64_REG_PC))
            if until is not None and pc == int(until):
                self._stop_reason = StopReason.RETURNED
            elif self._executed >= instruction_limit:
                self._stop_reason = StopReason.LIMIT_REACHED
            else:
                self._stop_reason = StopReason.REQUESTED_STOP
        return ExecutionResult(self._snapshot(), self._stop_reason, self._executed, self._stop_detail)

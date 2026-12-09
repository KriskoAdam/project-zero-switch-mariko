"""Fail-closed import registry; compatibility stubs must be explicit."""

from __future__ import annotations

from .contracts import ImportCall, ImportHandler, ImportResult, ImportRegistry


class UnsupportedImport(RuntimeError):
    """Raised when guest code invokes an import with no registered model."""


class UnsupportedImportRegistry(ImportRegistry):
    """Registry that refuses unknown calls instead of fabricating success."""

    def __init__(self) -> None:
        self._handlers: dict[tuple[str, str], ImportHandler] = {}

    def register(self, module: str, symbol: str, handler: ImportHandler) -> None:
        key = (module, symbol)
        if key in self._handlers:
            raise ValueError(f"import already registered: {module}!{symbol}")
        self._handlers[key] = handler

    def contains(self, module: str, symbol: str) -> bool:
        return (module, symbol) in self._handlers

    def dispatch(self, call: ImportCall) -> ImportResult:
        handler = self._handlers.get((call.module, call.symbol))
        if handler is None:
            raise UnsupportedImport(f"unsupported import: {call.module}!{call.symbol}")
        return handler(call)

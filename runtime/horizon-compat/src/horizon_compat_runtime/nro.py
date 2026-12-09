"""Bounded Nintendo NRO image parser, mapper, and AArch64 dynamic linker.

This implements the executable image subset needed for local static fixture runs:
NRO segments, MOD0 dynamic metadata, RELA, RELR, and explicit import thunks.
It does not emulate Horizon loading services or run constructors automatically.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import struct
from typing import Any

from .contracts import GuestAddress, MemoryPermissions, StopReason
from .trace import InMemoryTrace


PAGE = 0x1000
NRO_MAGIC = b"NRO0"
MOD0_MAGIC = b"MOD0"
ELF_MACHINE_AARCH64 = 183
DT_NULL, DT_RELA, DT_RELASZ, DT_RELAENT = 0, 7, 8, 9
DT_STRTAB, DT_SYMTAB, DT_STRSZ, DT_SYMENT = 5, 6, 10, 11
DT_JMPREL, DT_PLTRELSZ, DT_PLTREL = 23, 2, 20
DT_RELR, DT_RELRSZ, DT_RELRENT = 36, 35, 37
R_AARCH64_ABS64 = 257
R_AARCH64_GLOB_DAT = 1025
R_AARCH64_JUMP_SLOT = 1026
R_AARCH64_RELATIVE = 1027
SHN_UNDEF, SHN_ABS = 0, 0xFFF1
STT_NOTYPE, STT_OBJECT, STT_FUNC, STT_GNU_IFUNC = 0, 1, 2, 10
STB_GLOBAL, STB_WEAK = 1, 2
STV_DEFAULT, STV_PROTECTED = 0, 3
BRK0 = (0xD4200000).to_bytes(4, "little")


class NroFormatError(ValueError):
    pass


class NroLinkError(RuntimeError):
    pass


def _align(value: int, alignment: int = PAGE) -> int:
    return (value + alignment - 1) & ~(alignment - 1)


@dataclass(frozen=True)
class NroSegment:
    name: str
    file_offset: int
    size: int
    permissions: MemoryPermissions


@dataclass(frozen=True)
class DynamicSymbol:
    index: int
    name: str
    info: int
    other: int
    section_index: int
    value: int
    size: int

    @property
    def kind(self) -> int:
        return self.info & 0xF

    @property
    def binding(self) -> int:
        return self.info >> 4


@dataclass(frozen=True)
class NroExport:
    module: str
    name: str
    kind: int
    binding: int
    value: int
    size: int
    section_index: int


@dataclass(frozen=True)
class NroModuleIndex:
    path: Path
    sha256: str
    exports: tuple[NroExport, ...]
    imports: dict[str, str]
    mapped_ranges: tuple[tuple[int, int], ...]


def index_nro_symbols(path: str | Path) -> NroModuleIndex:
    """Read version-unqualified ELF dynamic symbols from one NRO for local linking.

    Only global/weak default/protected FUNC and OBJECT exports are candidates.
    Unknown import types and versioned symbol tables are deliberately excluded.
    """
    path = Path(path)
    data = path.read_bytes()
    if len(data) < 0x80 or data[0x10:0x14] != NRO_MAGIC:
        raise NroFormatError("NRO0 header not found while indexing dynamic symbols")
    mod_offset = struct.unpack_from("<I", data, 4)[0]
    if mod_offset + 0x20 > len(data) or data[mod_offset:mod_offset + 4] != MOD0_MAGIC:
        raise NroFormatError("invalid MOD0 while indexing dynamic symbols")
    mod = struct.unpack_from("<8i", data, mod_offset + 4)
    ranges: list[tuple[int, int]] = []
    for segment_index in range(3):
        segment_offset, segment_size = struct.unpack_from("<II", data, 0x20 + segment_index * 8)
        if not segment_size or segment_offset + segment_size > len(data):
            raise NroFormatError("invalid segment while indexing dynamic symbols")
        ranges.append((segment_offset, segment_offset + segment_size))
    bss_start, bss_end = mod_offset + mod[1], mod_offset + mod[2]
    if bss_end > bss_start:
        ranges.append((bss_start, bss_end))
    cursor = mod_offset + mod[0]
    tags: dict[int, int] = {}
    for _ in range(65536):
        if cursor + 16 > len(data):
            raise NroFormatError("unterminated dynamic table while indexing symbols")
        tag, value = struct.unpack_from("<qQ", data, cursor)
        cursor += 16
        if tag == DT_NULL:
            break
        tags[tag] = value
    else:
        raise NroFormatError("dynamic table exceeds symbol-index limit")
    versioned_tags = {0x6FFFFFF0, 0x6FFFFFFC, 0x6FFFFFFE}
    if versioned_tags.intersection(tags):
        raise NroLinkError("versioned ELF symbols found; automatic name-only binding is unsafe")
    if any(tag not in tags for tag in (DT_SYMTAB, DT_STRTAB, DT_STRSZ, DT_SYMENT)):
        raise NroFormatError("dynamic symbol/string tags missing")
    if tags[DT_SYMENT] != 24 or tags[DT_STRTAB] < tags[DT_SYMTAB]:
        raise NroFormatError("unsupported dynamic symbol layout")
    symbol_bytes = tags[DT_STRTAB] - tags[DT_SYMTAB]
    if tags[DT_STRTAB] + tags[DT_STRSZ] > len(data):
        raise NroFormatError("invalid dynamic symbol/string bounds")
    symbol_count = symbol_bytes // 24
    if symbol_count == 0 or tags[DT_SYMTAB] + symbol_bytes > len(data):
        raise NroFormatError("empty or out-of-file dynamic symbol table")
    strings = data[tags[DT_STRTAB]:tags[DT_STRTAB] + tags[DT_STRSZ]]
    symbols: list[DynamicSymbol] = []
    for index in range(symbol_count):
        pos = tags[DT_SYMTAB] + index * 24
        name_off, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", data, pos)
        if name_off >= len(strings):
            raise NroFormatError(f"dynamic symbol {index} name offset outside dynstr")
        end = strings.find(b"\0", name_off)
        if end < 0:
            raise NroFormatError(f"dynamic symbol {index} is not NUL terminated")
        name = strings[name_off:end].decode("utf-8", "replace")
        symbols.append(DynamicSymbol(index, name, info, other, shndx, value, size))

    plt_indices: set[int] = set()
    referenced: set[int] = set()
    for pointer_tag, size_tag in ((DT_RELA, DT_RELASZ), (DT_JMPREL, DT_PLTRELSZ)):
        pointer, size = tags.get(pointer_tag, 0), tags.get(size_tag, 0)
        if not pointer and not size:
            continue
        if size % 24 or pointer + size > len(data):
            raise NroFormatError("invalid relocation bounds while indexing imports")
        for pos in range(pointer, pointer + size, 24):
            _offset, info, _addend = struct.unpack_from("<QQq", data, pos)
            index, relocation = info >> 32, info & 0xFFFFFFFF
            if index >= symbol_count:
                raise NroFormatError("relocation symbol index exceeds dynamic symbol table")
            if index:
                referenced.add(index)
                if pointer_tag == DT_JMPREL and relocation == R_AARCH64_JUMP_SLOT:
                    plt_indices.add(index)

    imports: dict[str, str] = {}
    for index in referenced:
        symbol = symbols[index]
        if symbol.section_index != SHN_UNDEF or not symbol.name:
            continue
        if symbol.kind == STT_FUNC or index in plt_indices:
            category = "function"
        elif symbol.kind == STT_OBJECT:
            category = "data"
        else:
            category = "ambiguous"
        previous = imports.get(symbol.name)
        imports[symbol.name] = category if previous in (None, category) else "ambiguous"

    exports = []
    for symbol in symbols:
        if (not symbol.name or symbol.section_index in (SHN_UNDEF, SHN_ABS)
                or symbol.kind not in (STT_FUNC, STT_OBJECT)
                or symbol.binding not in (STB_GLOBAL, STB_WEAK)
                or (symbol.other & 0x3) not in (STV_DEFAULT, STV_PROTECTED)):
            continue
        size = max(symbol.size, 1)
        containing = [start for start, end in ranges
                      if start <= symbol.value and symbol.value + size <= end]
        if not containing:
            continue
        if symbol.kind == STT_FUNC and not any(start == 0 for start in containing):
            continue
        exports.append(NroExport(path.stem, symbol.name, symbol.kind, symbol.binding,
                                 symbol.value, symbol.size, symbol.section_index))
    return NroModuleIndex(path, hashlib.sha256(data).hexdigest(), tuple(exports), imports,
                          tuple(ranges))


@dataclass
class LoadedNroSet:
    modules: list[LoadedNro]
    link_report: dict[str, Any]

    def unload(self) -> None:
        for module in reversed(self.modules):
            module.unload()


@dataclass
class LoadedNro:
    path: str
    name: str
    sha256: str
    build_id: str
    base: GuestAddress
    image_size: int
    bss_start: int
    bss_size: int
    segments: tuple[NroSegment, ...]
    dynamic_tags: dict[int, int]
    relocation_counts: dict[str, int]
    import_stub_addresses: dict[str, GuestAddress]
    unresolved_functions: list[str] = field(default_factory=list)
    unresolved_data: list[str] = field(default_factory=list)
    ambiguous_imports: list[str] = field(default_factory=list)
    linked_functions: list[str] = field(default_factory=list)
    linked_data: list[str] = field(default_factory=list)
    mapped_regions: list[tuple[GuestAddress, int]] = field(default_factory=list)
    loaded: bool = True
    _stack_mapped: bool = field(default=False, repr=False)
    _backend: Any = field(default=None, repr=False)
    _trace: InMemoryTrace | None = field(default=None, repr=False)
    _stack_base: int = field(default=0x700000000, repr=False)
    _stack_size: int = field(default=0x20000, repr=False)

    @property
    def execution_ready(self) -> bool:
        return not (self.unresolved_functions or self.unresolved_data or self.ambiguous_imports)

    def text_address(self, elf_text_offset: int = 0) -> GuestAddress:
        """Convert the extracted ELF .text offset to its address in the NRO image.

        In the inspected retail layout, NRO's 0x80-byte start/header prefix is
        removed when creating the extracted single-.text ELF. Callers must
        supply an offset within that extracted .text body.
        """
        if elf_text_offset < 0 or elf_text_offset >= self.segments[0].size - 0x80:
            raise ValueError("text offset outside the extracted NRO .text body")
        return GuestAddress(int(self.base) + 0x80 + elf_text_offset)

    def summary(self) -> dict[str, Any]:
        return {
            "path": self.path, "name": self.name, "sha256": self.sha256,
            "build_id": self.build_id, "image_base": hex(int(self.base)),
            "image_size": hex(self.image_size), "bss_start": hex(self.bss_start),
            "bss_size": hex(self.bss_size),
            "segments": [{"name": s.name, "file_offset": hex(s.file_offset),
                          "size": hex(s.size), "permissions": int(s.permissions)}
                         for s in self.segments],
            "relocation_counts": self.relocation_counts,
            "import_stub_count": len(self.import_stub_addresses),
            "unresolved_function_count": len(self.unresolved_functions),
            "unresolved_function_preview": self.unresolved_functions[:20],
            "unresolved_data_count": len(self.unresolved_data),
            "unresolved_data_preview": self.unresolved_data[:20],
            "ambiguous_import_count": len(self.ambiguous_imports),
            "ambiguous_import_preview": self.ambiguous_imports[:20],
            "linked_function_count": len(self.linked_functions),
            "linked_data_count": len(self.linked_data),
            "execution_ready": self.execution_ready,
            "text_offset_translation": "NRO image offset = extracted .text offset + 0x80",
        }

    def invoke(self, entry: GuestAddress, args: tuple[int, ...] = (), *,
               instruction_limit: int = 100000, allow_unresolved_imports: bool = False,
               coordinator=None):
        if (self.unresolved_data or self.ambiguous_imports) and not allow_unresolved_imports:
            raise NroLinkError("module has unresolved data/ambiguous imports; refusing execution")
        if self.unresolved_functions and not allow_unresolved_imports:
            raise NroLinkError("module has unresolved function imports; opt in to fail-closed thunk execution")
        if not self.loaded:
            raise NroLinkError("module has been unloaded")
        backend = self._backend
        if not self._stack_mapped:
            backend.map_memory(GuestAddress(self._stack_base), self._stack_size,
                               MemoryPermissions.READ | MemoryPermissions.WRITE)
            self._stack_mapped = True
        sp = self._stack_base + self._stack_size - 16
        sentinel = GuestAddress(self._stack_base + self._stack_size + PAGE)
        backend.write_register("sp", sp)
        for i in range(8):
            backend.write_register(f"x{i}", args[i] if i < len(args) else 0)
        backend.write_register("x30", int(sentinel))
        if self._trace:
            self._trace.emit("module_entry", module=self.name, address=int(entry), args=list(args),
                             evidence="target_artifact execution requires compatibility models")
        if coordinator is not None:
            return coordinator.run(entry, until=sentinel, instruction_limit=instruction_limit)
        return backend.run(entry, until=sentinel, instruction_limit=instruction_limit)

    def unload(self) -> None:
        if not self.loaded:
            return
        for address in self.import_stub_addresses.values():
            self._backend.uninstall_import_hook(address)
        for address, size in reversed(self.mapped_regions):
            self._backend.unmap_memory(address, size)
        self.loaded = False
        if self._trace:
            self._trace.emit("nro_unloaded", module=self.name)


class NroModuleLoader:
    """Maps NRO segments and applies the supported AArch64 dynamic relocations."""

    def __init__(self, backend, import_registry, trace: InMemoryTrace, *,
                 import_module_prefix: str = "nro", max_file_size: int = 128 * 1024 * 1024,
                 max_bss_size: int = 64 * 1024 * 1024,
                 max_relocations: int = 1_000_000) -> None:
        self.backend = backend
        self.import_registry = import_registry
        self.trace = trace
        self.import_module_prefix = import_module_prefix
        self.max_file_size = max_file_size
        self.max_bss_size = max_bss_size
        self.max_relocations = max_relocations

    def load_set(self, paths: list[str | Path], base: GuestAddress = GuestAddress(0x100000000),
                 *, stride: int = 0x10000000) -> LoadedNroSet:
        """Load a local module set and bind only unique, type-compatible exports.

        The resolver is intentionally conservative: symbol versions, IFUNC, hidden
        exports, duplicate strong providers, unknown import kinds, and OS imports
        are left unresolved. This does not emulate Nintendo's loader policy.
        """
        if not paths:
            raise ValueError("at least one NRO is required")
        if stride <= 0 or stride % PAGE:
            raise ValueError("module stride must be a positive page multiple")
        indexes = [index_nro_symbols(path) for path in paths]
        exports: dict[str, list[tuple[int, NroExport]]] = {}
        for module_index, index in enumerate(indexes):
            for export in index.exports:
                exports.setdefault(export.name, []).append((module_index, export))

        modules: list[LoadedNro] = []
        per_module: list[dict[str, Any]] = []
        try:
            for module_index, index in enumerate(indexes):
                module_base = GuestAddress(int(base) + module_index * stride)
                function_addresses: dict[str, GuestAddress] = {}
                data_addresses: dict[str, GuestAddress] = {}
                ambiguous: list[str] = []
                bindings: list[dict[str, str]] = []
                for name, category in sorted(index.imports.items()):
                    expected_kind = STT_FUNC if category == "function" else STT_OBJECT
                    if category == "ambiguous":
                        ambiguous.append(name)
                        continue
                    candidates = [
                        (candidate_module, symbol)
                        for candidate_module, symbol in exports.get(name, ())
                        if candidate_module != module_index and symbol.kind == expected_kind
                    ]
                    # ELF global definitions take precedence over weak ones. If
                    # there is not exactly one strongest provider, fail closed.
                    strong = [item for item in candidates if item[1].binding == STB_GLOBAL]
                    chosen = strong if strong else [item for item in candidates
                                                    if item[1].binding == STB_WEAK]
                    if len(chosen) != 1:
                        if len(chosen) > 1:
                            ambiguous.append(name)
                        continue
                    provider_index, symbol = chosen[0]
                    address = GuestAddress(int(base) + provider_index * stride + symbol.value)
                    bindings.append({
                        "symbol": name,
                        "kind": category,
                        "provider": indexes[provider_index].path.stem,
                        "provider_sha256": indexes[provider_index].sha256,
                        "address": hex(int(address)),
                        "provider_value": hex(symbol.value),
                        "binding": "global" if symbol.binding == STB_GLOBAL else "weak",
                    })
                    if category == "function":
                        function_addresses[name] = address
                    else:
                        data_addresses[name] = address

                loaded = self.load(index.path, module_base, data_imports=data_addresses,
                                   function_import_addresses=function_addresses)
                modules.append(loaded)
                per_module.append({
                    "module": index.path.stem,
                    "source_sha256": index.sha256,
                    "base": hex(int(module_base)),
                    "local_functions_bound": len(loaded.linked_functions),
                    "local_data_bound": len(loaded.linked_data),
                    "bindings": bindings,
                    "unresolved_functions": loaded.unresolved_functions,
                    "unresolved_data": loaded.unresolved_data,
                    "ambiguous_imports": sorted(set(ambiguous + loaded.ambiguous_imports)),
                })
        except Exception:
            for module in reversed(modules):
                module.unload()
            raise
        self.trace.emit("nro_module_set_loaded", modules=len(modules),
                        execution_ready=all(module.execution_ready for module in modules))
        return LoadedNroSet(modules, {
            "resolver": "unique exact name + ELF symbol type + visibility + binding",
            "retail_loader_equivalence": "NOT ESTABLISHED",
            "modules": per_module,
        })

    def load(self, path: str | Path, base: GuestAddress = GuestAddress(0x100000000),
             *, data_imports: dict[str, GuestAddress] | None = None,
             function_import_addresses: dict[str, GuestAddress] | None = None) -> LoadedNro:
        path = Path(path)
        data = path.read_bytes()
        if len(data) > self.max_file_size:
            raise NroFormatError(f"NRO exceeds configured file-size limit {self.max_file_size:#x}")
        if len(data) < 0x80 or data[0x10:0x14] != NRO_MAGIC:
            raise NroFormatError("NRO0 header not found at file offset 0x10")
        if int(base) % PAGE:
            raise NroFormatError("image base must be page aligned")
        nro_size = struct.unpack_from("<I", data, 0x18)[0]
        if nro_size != len(data):
            raise NroFormatError(f"NRO size field {nro_size:#x} != file size {len(data):#x}")
        build_id = data[0x40:0x60].hex()
        segment_defs = (
            ("text", MemoryPermissions.READ | MemoryPermissions.EXECUTE),
            ("rodata", MemoryPermissions.READ),
            ("data", MemoryPermissions.READ | MemoryPermissions.WRITE),
        )
        segments: list[NroSegment] = []
        for index, (name, permissions) in enumerate(segment_defs):
            off, size = struct.unpack_from("<II", data, 0x20 + index * 8)
            if size == 0 or off + size > len(data):
                raise NroFormatError(f"invalid {name} file range {off:#x}+{size:#x}")
            if off % PAGE or size % PAGE:
                raise NroFormatError(f"{name} segment must be page aligned for isolated permissions")
            segments.append(NroSegment(name, off, size, permissions))
        ordered = sorted(segments, key=lambda x: x.file_offset)
        for left, right in zip(ordered, ordered[1:]):
            if left.file_offset + left.size > right.file_offset:
                raise NroFormatError(f"overlapping segments: {left.name} and {right.name}")
        mod_offset = struct.unpack_from("<I", data, 4)[0]
        if mod_offset + 0x20 > len(data) or data[mod_offset:mod_offset + 4] != MOD0_MAGIC:
            raise NroFormatError(f"MOD0 header invalid at {mod_offset:#x}")
        mod_values = struct.unpack_from("<8i", data, mod_offset + 4)
        dynamic_offset = mod_offset + mod_values[0]
        bss_start = mod_offset + mod_values[1]
        bss_end = mod_offset + mod_values[2]
        if not (0 <= dynamic_offset < len(data)):
            raise NroFormatError("MOD0 dynamic table points outside the NRO")
        bss_declared = struct.unpack_from("<I", data, 0x38)[0]
        bss_size = max(bss_end - bss_start, bss_declared)
        if bss_start < 0 or bss_start > len(data) or bss_size <= 0 or bss_size > self.max_bss_size:
            raise NroFormatError("invalid MOD0 BSS range")
        dynamic_tags: dict[int, int] = {}
        cursor = dynamic_offset
        for _ in range(65536):
            if cursor + 16 > len(data):
                break
            tag, value = struct.unpack_from("<qQ", data, cursor)
            cursor += 16
            if tag == DT_NULL:
                break
            dynamic_tags[tag] = value
        else:
            raise NroFormatError("dynamic table exceeds 65,536 entries")
        if cursor + 16 > len(data) and (not dynamic_tags or tag != DT_NULL):
            raise NroFormatError("DT_NULL not found in bounded dynamic table")
        if DT_PLTREL in dynamic_tags and dynamic_tags[DT_PLTREL] != 7:
            raise NroFormatError("PLT relocation table is not RELA formatted")
        for tag in (DT_SYMTAB, DT_STRTAB, DT_STRSZ, DT_SYMENT):
            if tag not in dynamic_tags:
                raise NroFormatError(f"required dynamic tag {tag} missing")
        if dynamic_tags[DT_SYMENT] != 24:
            raise NroFormatError("unexpected ELF64 dynamic symbol size")
        if dynamic_tags[DT_STRTAB] + dynamic_tags[DT_STRSZ] > len(data):
            raise NroFormatError("dynamic string table outside the NRO")

        bss_limit = bss_start + bss_size
        bss_page_start = bss_start & ~(PAGE - 1)
        bss_page_end = _align(bss_limit)

        relocations: list[tuple[int, int, int, int]] = []
        relocation_counts: Counter[str] = Counter()
        plt_symbol_indices: set[int] = set()
        for pointer_tag, size_tag, entry_tag, source in (
            (DT_RELA, DT_RELASZ, DT_RELAENT, "RELA"),
            (DT_JMPREL, DT_PLTRELSZ, DT_RELAENT, "JMPREL"),
        ):
            pointer, size = dynamic_tags.get(pointer_tag, 0), dynamic_tags.get(size_tag, 0)
            if not pointer and not size:
                continue
            entsize = dynamic_tags.get(entry_tag, 24)
            if entsize != 24 or size % entsize or pointer + size > len(data):
                raise NroFormatError(f"invalid {source} table bounds/entry size")
            for pos in range(pointer, pointer + size, entsize):
                offset, info, addend = struct.unpack_from("<QQq", data, pos)
                symbol_index, reloc_type = info >> 32, info & 0xFFFFFFFF
                relocations.append((offset, symbol_index, reloc_type, addend))
                if len(relocations) > self.max_relocations:
                    raise NroFormatError("relocation count exceeds configured limit")
                relocation_counts[str(reloc_type)] += 1
                if source == "JMPREL" and reloc_type == R_AARCH64_JUMP_SLOT:
                    plt_symbol_indices.add(symbol_index)

        # Decode ELF RELR entries (direct addresses followed by 63-bit bitmaps).
        relr_offsets: list[int] = []
        relr_ptr, relr_size = dynamic_tags.get(DT_RELR, 0), dynamic_tags.get(DT_RELRSZ, 0)
        if relr_ptr or relr_size:
            if dynamic_tags.get(DT_RELRENT) != 8 or relr_size % 8 or relr_ptr + relr_size > len(data):
                raise NroFormatError("invalid RELR table bounds/entry size")
            where = 0
            for pos in range(relr_ptr, relr_ptr + relr_size, 8):
                word = struct.unpack_from("<Q", data, pos)[0]
                if (word & 1) == 0:
                    where = word
                    relr_offsets.append(where)
                    where += 8
                else:
                    for bit in range(1, 64):
                        if word & (1 << bit):
                            relr_offsets.append(where + 8 * (bit - 1))
                    where += 63 * 8
            relocation_counts["RELR"] = len(relr_offsets)
            if len(relocations) + len(relr_offsets) > self.max_relocations:
                raise NroFormatError("decoded relocation count exceeds configured limit")

        all_symbols = {sym for _, sym, _, _ in relocations if sym}
        if all_symbols and dynamic_tags[DT_SYMTAB] + (max(all_symbols) + 1) * 24 > dynamic_tags[DT_STRTAB]:
            raise NroFormatError("dynamic symbol table extends beyond the string table")
        strings_start = dynamic_tags[DT_STRTAB]
        strings = data[strings_start:strings_start + dynamic_tags[DT_STRSZ]]
        symbols: dict[int, DynamicSymbol] = {}
        for index in all_symbols:
            pos = dynamic_tags[DT_SYMTAB] + index * 24
            name_off, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", data, pos)
            if name_off >= len(strings):
                raise NroFormatError(f"symbol {index} name offset is outside dynstr")
            end = strings.find(b"\0", name_off)
            if end < 0:
                raise NroFormatError(f"symbol {index} name is not NUL terminated")
            name = strings[name_off:end].decode("utf-8", "replace")
            symbols[index] = DynamicSymbol(index, name, info, other, shndx, value, size)

        module_name = path.stem
        import_module = f"{self.import_module_prefix}:{module_name}"
        undefined = {idx: sym for idx, sym in symbols.items() if sym.section_index == SHN_UNDEF}
        function_indices: set[int] = set()
        data_indices: set[int] = set()
        ambiguous_indices: set[int] = set()
        for index, symbol in undefined.items():
            if symbol.kind in (STT_FUNC, STT_GNU_IFUNC) or index in plt_symbol_indices:
                function_indices.add(index)
            elif symbol.kind == STT_OBJECT:
                data_indices.add(index)
            elif index not in function_indices:
                ambiguous_indices.add(index)

        # Validate all relocation targets before creating guest mappings.
        mapped_ranges = [(s.file_offset, s.file_offset + s.size) for s in segments]
        mapped_ranges.append((bss_start, bss_limit))

        def check_target(offset: int, size: int = 8) -> None:
            if not any(start <= offset and offset + size <= end for start, end in mapped_ranges):
                raise NroLinkError(f"relocation target {offset:#x}+{size:#x} is outside mapped image")

        supported_types = {R_AARCH64_ABS64, R_AARCH64_GLOB_DAT,
                           R_AARCH64_JUMP_SLOT, R_AARCH64_RELATIVE}
        for offset, symbol_index, reloc_type, _addend in relocations:
            if reloc_type not in supported_types:
                raise NroLinkError(f"unsupported AArch64 relocation type {reloc_type} at {offset:#x}")
            check_target(offset)
            if reloc_type == R_AARCH64_RELATIVE and symbol_index != 0:
                raise NroLinkError(f"R_AARCH64_RELATIVE has nonzero symbol index at {offset:#x}")
        if len(set(relr_offsets)) != len(relr_offsets):
            raise NroLinkError("duplicate target in decoded RELR table")
        for offset in relr_offsets:
            check_target(offset)
        rela_offsets = {offset for offset, _sym, _type, _addend in relocations}
        overlap = rela_offsets.intersection(relr_offsets)
        if overlap:
            raise NroLinkError(f"RELA/RELR overlap at {min(overlap):#x}")

        # Map the original NRO image offsets as virtual offsets. No constructors run here.
        mapped_regions: list[tuple[GuestAddress, int]] = []
        for segment in segments:
            guest_base = GuestAddress(int(base) + segment.file_offset)
            self.backend.map_memory(guest_base, segment.size, segment.permissions)
            mapped_regions.append((guest_base, segment.size))
            self.backend.write_memory(guest_base, data[segment.file_offset:segment.file_offset + segment.size])
        # NRO BSS may begin inside the final mapped data page. Reuse writable
        # data pages, clear the precise BSS byte range, and map only new pages.
        for segment in segments:
            overlap_start = max(bss_start, segment.file_offset)
            overlap_end = min(bss_limit, segment.file_offset + segment.size)
            if overlap_start < overlap_end and not (segment.permissions & MemoryPermissions.WRITE):
                raise NroLinkError(f"BSS overlaps non-writable {segment.name} segment")
        cursor = bss_page_start
        while cursor < bss_page_end:
            covering = next((segment for segment in segments
                             if segment.file_offset <= cursor < segment.file_offset + segment.size), None)
            if covering:
                cursor = min(bss_page_end, covering.file_offset + covering.size)
                continue
            next_start = min((segment.file_offset for segment in segments
                              if cursor < segment.file_offset < bss_page_end), default=bss_page_end)
            map_end = min(bss_page_end, next_start)
            self.backend.map_memory(GuestAddress(int(base) + cursor), map_end - cursor,
                                    MemoryPermissions.READ | MemoryPermissions.WRITE)
            mapped_regions.append((GuestAddress(int(base) + cursor), map_end - cursor))
            cursor = map_end
        self.backend.write_memory(GuestAddress(int(base) + bss_start), b"\0" * bss_size)

        stub_base = _align(int(base) + max(bss_limit,
                                             max(s.file_offset + s.size for s in segments)))
        stub_indices = sorted(function_indices)
        stub_bytes = max(PAGE, _align(max(1, len(stub_indices)) * 4))
        self.backend.map_memory(GuestAddress(stub_base), stub_bytes,
                                MemoryPermissions.READ | MemoryPermissions.EXECUTE)
        mapped_regions.append((GuestAddress(stub_base), stub_bytes))
        stub_addresses: dict[str, GuestAddress] = {}
        stub_by_symbol: dict[int, GuestAddress] = {}
        unresolved_functions: list[str] = []
        linked_functions: list[str] = []
        external_functions = function_import_addresses or {}
        for ordinal, index in enumerate(stub_indices):
            symbol = symbols[index]
            if symbol.name in external_functions:
                linked_functions.append(symbol.name)
                continue
            address = GuestAddress(stub_base + ordinal * 4)
            self.backend.write_memory(address, BRK0)
            self.backend.install_import_hook(address, module=import_module, symbol=symbol.name)
            stub_addresses[symbol.name] = address
            stub_by_symbol[index] = address
            has_handler = getattr(self.import_registry, "contains", lambda *_: False)(
                import_module, symbol.name)
            if not has_handler:
                unresolved_functions.append(symbol.name)

        data_indices |= ambiguous_indices
        data_base = _align(stub_base + stub_bytes)
        data_cells = sorted(data_indices)
        data_bytes = _align(max(1, len(data_cells) * 8)) if data_cells else 0
        if data_bytes:
            self.backend.map_memory(GuestAddress(data_base), data_bytes,
                                    MemoryPermissions.READ | MemoryPermissions.WRITE)
            mapped_regions.append((GuestAddress(data_base), data_bytes))
        data_addresses: dict[int, GuestAddress] = {}
        unresolved_data: list[str] = []
        ambiguous_imports: list[str] = []
        linked_data: list[str] = []
        external_data = data_imports or {}
        for ordinal, index in enumerate(data_cells):
            symbol = symbols[index]
            if symbol.name in external_data:
                data_addresses[index] = external_data[symbol.name]
                linked_data.append(symbol.name)
            else:
                data_addresses[index] = GuestAddress(data_base + ordinal * 8)
                unresolved_data.append(symbol.name)
                if index in ambiguous_indices:
                    ambiguous_imports.append(symbol.name)

        def relocated_symbol(symbol_index: int) -> int:
            if symbol_index == 0:
                return 0
            symbol = symbols[symbol_index]
            if symbol.section_index == SHN_UNDEF:
                if symbol.name in external_functions:
                    return int(external_functions[symbol.name])
                if symbol_index in stub_by_symbol:
                    return int(stub_by_symbol[symbol_index])
                return int(data_addresses[symbol_index])
            if symbol.section_index == SHN_ABS:
                return symbol.value
            return int(base) + symbol.value

        applied: set[int] = set()
        for offset, symbol_index, reloc_type, addend in relocations:
            if reloc_type == R_AARCH64_RELATIVE:
                value = int(base) + addend
            elif reloc_type in (R_AARCH64_ABS64, R_AARCH64_GLOB_DAT, R_AARCH64_JUMP_SLOT):
                value = relocated_symbol(symbol_index) + addend
            else:  # pre-validation guarantees the supported type set
                raise AssertionError(f"unreachable relocation type {reloc_type}")
            self.backend.write_memory(GuestAddress(int(base) + offset),
                                      (value & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little"))
            applied.add(offset)
        for offset in relr_offsets:
            if offset in applied:
                raise NroLinkError(f"duplicate RELA/RELR relocation at {offset:#x}")
            current = int.from_bytes(self.backend.read_memory(GuestAddress(int(base) + offset), 8), "little")
            value = (int(base) + current) & 0xFFFFFFFFFFFFFFFF
            self.backend.write_memory(GuestAddress(int(base) + offset), value.to_bytes(8, "little"))
            applied.add(offset)

        module = LoadedNro(
            path=path.name, name=module_name, sha256=hashlib.sha256(data).hexdigest(),
            build_id=build_id, base=base, image_size=len(data), bss_start=bss_start,
            bss_size=bss_size, segments=tuple(segments), dynamic_tags=dynamic_tags,
            relocation_counts=dict(relocation_counts), import_stub_addresses=stub_addresses,
            unresolved_functions=sorted(set(unresolved_functions)),
            unresolved_data=sorted(set(unresolved_data)),
            ambiguous_imports=sorted(set(ambiguous_imports)), mapped_regions=mapped_regions,
            linked_functions=sorted(set(linked_functions)),
            linked_data=sorted(set(linked_data)),
            _backend=self.backend,
            _trace=self.trace,
        )
        self.trace.emit("nro_loaded", module=module_name, sha256=module.sha256,
                        image_base=int(base), relocation_counts=module.relocation_counts,
                        unresolved_functions=len(module.unresolved_functions),
                        unresolved_data=len(module.unresolved_data),
                        ambiguous_imports=len(module.ambiguous_imports),
                        execution_ready=module.execution_ready)
        return module


def verify_extracted_elf_text(nro_path: str | Path, elf_path: str | Path) -> dict[str, Any]:
    """Verify the inspected NRO-to-single-.text-ELF 0x80 file-offset mapping."""
    nro_path, elf_path = Path(nro_path), Path(elf_path)
    nro, elf = nro_path.read_bytes(), elf_path.read_bytes()
    if len(nro) < 0x80 or nro[0x10:0x14] != NRO_MAGIC:
        raise NroFormatError("NRO0 header not found")
    if struct.unpack_from("<I", nro, 0x18)[0] != len(nro):
        raise NroFormatError("NRO size field does not match file length")
    if len(elf) < 64 or elf[:4] != b"\x7fELF" or elf[4] != 2 or elf[5] != 1:
        raise NroFormatError("expected a little-endian ELF64 image")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", elf, 0)
    e_type, machine, shoff, shentsize, shnum, shstrndx = (header[1], header[2], header[6],
                                                           header[11], header[12], header[13])
    if machine != ELF_MACHINE_AARCH64:
        raise NroFormatError(f"ELF machine is {machine}, expected AArch64")
    if e_type != 1:
        raise NroFormatError(f"expected an extracted ET_REL image, found ELF type {e_type}")
    if shentsize != 64 or shoff + shentsize * shnum > len(elf) or shstrndx >= shnum:
        raise NroFormatError("invalid ELF64 section table")
    sections = [struct.unpack_from("<IIQQQQIIQQ", elf, shoff + i * shentsize)
                for i in range(shnum)]
    names_section = sections[shstrndx]
    names = elf[names_section[4]:names_section[4] + names_section[5]]
    text = None
    for section in sections:
        name_off, kind, flags, _addr, offset, size, *_ = section
        if name_off >= len(names):
            continue
        end = names.find(b"\0", name_off)
        name = names[name_off:end if end >= 0 else None]
        if name == b".text" and kind == 1 and flags & 0x4:
            if offset + size > len(elf):
                raise NroFormatError("ELF .text section exceeds file bounds")
            text = elf[offset:offset + size]
            break
    if text is None:
        raise NroFormatError("executable .text section not found in ELF")
    if 0x80 + len(text) > len(nro):
        raise NroFormatError("ELF .text extends beyond the NRO file")
    nro_text = nro[0x80:0x80 + len(text)]
    return {
        "nro_path": nro_path.name, "nro_sha256": hashlib.sha256(nro).hexdigest(),
        "elf_path": elf_path.name, "elf_sha256": hashlib.sha256(elf).hexdigest(),
        "elf_type": e_type, "text_size": len(text),
        "nro_text_file_offset": "0x80",
        "elf_text_sha256": hashlib.sha256(text).hexdigest(),
        "nro_text_sha256": hashlib.sha256(nro_text).hexdigest(),
        "byte_identical": text == nro_text,
        "address_translation": "ELF .text offset + 0x80 = NRO image offset",
    }

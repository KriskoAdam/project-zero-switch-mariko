#!/usr/bin/env python3
"""Task 13 — static analysis of the NFC main NSO text image (capstone).
Builds a call graph + ADRP/ADD address-ref map, confirms the copy guards,
walks up from the Phase-1 wrapper roots, and locates service-name xrefs."""
import struct, json, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_REG, ARM64_OP_MEM

OUT = r"E:\Mariko work\tools\nfc"
img = open(OUT + r"\main.textimage.bin", "rb").read()
seg = {}
for line in open(OUT + r"\segmap.txt"):
    p = line.split()
    if len(p) == 3:
        seg[p[0]] = (int(p[1], 16), int(p[2], 16))
TEXT_OFF, TEXT_SZ = seg["text"]
text = img[TEXT_OFF:TEXT_OFF + TEXT_SZ]

md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail = True

# ---- linear disassembly ----
insns = {}          # addr -> (mnemonic, op_str, size, bytes)
callers = {}        # callee -> set(call-site func-less addr)
edges = {}          # caller_addr -> list(callee)
adrp_page = {}      # reg -> page (transient during scan)
addr_refs = []      # (ins_addr, target_addr, kind)  kind in {adrp_add, adrp_ldr}

_off = 0
while _off < len(text):
  progressed = False
  for ins in md.disasm(text[_off:], _off):
    _off = ins.address + ins.size
    progressed = True
    insns[ins.address] = (ins.mnemonic, ins.op_str, ins.size)
    m = ins.mnemonic
    if m in ("bl", "b") and ins.operands and ins.operands[0].type == ARM64_OP_IMM:
        tgt = ins.operands[0].imm
        if m == "bl":
            callers.setdefault(tgt, set()).add(ins.address)
        edges.setdefault(ins.address, []).append((m, tgt))
    if m == "adrp" and ins.operands:
        rd = ins.reg_name(ins.operands[0].reg)
        adrp_page[rd] = ins.operands[0].imm
    elif m == "add" and len(ins.operands) == 3:
        rd = ins.reg_name(ins.operands[0].reg)
        rn = ins.reg_name(ins.operands[1].reg)
        if ins.operands[2].type == ARM64_OP_IMM and rn in adrp_page:
            addr_refs.append((ins.address, adrp_page[rn] + ins.operands[2].imm, "adrp_add"))
    elif m == "ldr" and len(ins.operands) == 2 and ins.operands[1].type == ARM64_OP_MEM:
        base = ins.operands[1].mem.base
        rn = ins.reg_name(base) if base else None
        if rn in adrp_page:
            addr_refs.append((ins.address, adrp_page[rn] + ins.operands[1].mem.disp, "adrp_ldr"))
  if not progressed:
    _off += 4

# ---- function starts = bl targets; map addr->containing function ----
fstarts = sorted(set(callers.keys()) | {0})
import bisect
def func_of(a):
    i = bisect.bisect_right(fstarts, a) - 1
    return fstarts[i] if i >= 0 else None

def callers_of(addr):
    return sorted({func_of(c) for c in callers.get(addr, set())})

def disasm_range(lo, hi):
    out = []
    a = lo
    while a < hi:
        if a in insns:
            mn, ops, sz = insns[a]
            out.append(f"  {a:#07x}  {mn} {ops}")
            a += sz
        else:
            a += 4
    return "\n".join(out)

cmd = sys.argv[1] if len(sys.argv) > 1 else "summary"

if cmd == "summary":
    print(f"text {TEXT_SZ:#x} bytes, {len(insns)} insns, {len(fstarts)} funcs, {len(addr_refs)} addr-refs")
    # confirm the four copy wrappers' guards
    for name, a, b in [("0x5d5d0", 0x5d5d0, 0x5d620), ("0x5d6a0", 0x5d6a0, 0x5d700),
                       ("0x5d540", 0x5d540, 0x5d5a0), ("0x5d900 builder", 0x5d900, 0x5d940)]:
        print(f"\n=== copy path {name} ===")
        print(disasm_range(a, b))
    # walk up from Phase-1 roots
    print("\n=== callers (walk up) ===")
    for root in (0x534e4, 0x53584, 0x531dc, 0x577c0, 0x57850, 0x578d0):
        print(f"{root:#x} <- {[hex(x) for x in callers_of(root)]}  (raw sites {[hex(x) for x in sorted(callers.get(root,[]))]})")

elif cmd == "callers":
    a = int(sys.argv[2], 16)
    print(f"{a:#x} containing-func {hex(func_of(a))}; callers {[hex(x) for x in callers_of(a)]}")
    print(f"raw call sites: {[hex(x) for x in sorted(callers.get(a,[]))]}")

elif cmd == "strings":
    # find service-name strings anywhere in the image, then their adrp-refs
    names = [b"nfp:user", b"nfp:sys", b"nfp:dbg", b"nfc:user", b"nfc:sys",
             b"nfc:am", b"nfc:mf:u", b"nfp:", b"nfc:"]
    base_text = 0  # image addresses == memory offsets
    strloc = {}
    for nm in names:
        i = 0
        while True:
            j = img.find(nm, i)
            if j < 0: break
            strloc.setdefault(nm.decode(), []).append(j)
            i = j + 1
    for nm, locs in strloc.items():
        print(f"{nm}: {[hex(x) for x in locs]}")
    tgtset = {x for locs in strloc.values() for x in locs}
    print("\n=== text instrs that load those string addresses ===")
    for ia, tgt, kind in addr_refs:
        if tgt in tgtset:
            print(f"  {ia:#x} ({kind}) -> {tgt:#x}  in func {hex(func_of(ia))}")

elif cmd == "refsto":
    tgt = int(sys.argv[2], 16)
    print(f"addr-refs pointing at {tgt:#x}:")
    for ia, t, kind in addr_refs:
        if t == tgt:
            print(f"  {ia:#x} ({kind}) in func {hex(func_of(ia))}")

elif cmd == "func":
    a = int(sys.argv[2], 16)
    i = bisect.bisect_right(fstarts, a)
    hi = fstarts[i] if i < len(fstarts) else TEXT_SZ
    print(f"func {a:#x}..{hi:#x}")
    print(disasm_range(a, hi))

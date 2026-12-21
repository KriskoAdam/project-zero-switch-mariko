#!/usr/bin/env python3
"""Reachability of the NFC copy wrappers.
 1. Disassemble .text, build direct branch graph (bl AND tail-b).
 2. Decode RELR relocations -> set of relocated pointer slots and their stored
    target values (= function pointers in vtables / cmif command tables, base 0).
 3. Upward BFS from the copy wrappers over reverse direct edges; flag any
    function in that set that is ALSO a relocated pointer target (= an
    indirectly-dispatched entry: a vtable method or command handler)."""
import struct, sys, bisect
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_IMM

OUT = r"E:\Mariko work\tools\nfc"
img = bytearray(open(OUT + r"\main.textimage.bin", "rb").read())
seg = {}
for line in open(OUT + r"\segmap.txt"):
    p = line.split()
    if len(p) == 3: seg[p[0]] = (int(p[1],16), int(p[2],16))
TEXT_OFF, TEXT_SZ = seg["text"]
text = bytes(img[TEXT_OFF:TEXT_OFF+TEXT_SZ])

# ---- 1. disassemble, direct edges ----
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail = True
bl_callers = {}     # callee -> set(site)
branch_edges = {}   # callee -> set(site)   (both bl and b)
insn_addr = set()
_off = 0
while _off < len(text):
    prog = False
    for ins in md.disasm(text[_off:], _off):
        _off = ins.address + ins.size; prog = True
        insn_addr.add(ins.address)
        if ins.mnemonic in ("bl","b") and ins.operands and ins.operands[0].type == ARM64_OP_IMM:
            t = ins.operands[0].imm
            branch_edges.setdefault(t, set()).add(ins.address)
            if ins.mnemonic == "bl":
                bl_callers.setdefault(t, set()).add(ins.address)
    if not prog: _off += 4

fstarts = sorted(set(bl_callers) | {0})
def func_of(a):
    i = bisect.bisect_right(fstarts, a) - 1
    return fstarts[i] if i >= 0 else 0

# reverse direct-call graph at function granularity (bl + tail-b where target is a func start)
fstart_set = set(fstarts)
rev = {}  # func -> set(caller func)
for tgt, sites in branch_edges.items():
    for s in sites:
        cf = func_of(s)
        # a tail 'b' matters when it leaves the current function (target is a func start far away)
        if tgt in bl_callers or tgt in fstart_set:
            if func_of(tgt) == tgt:  # tgt is a function head
                rev.setdefault(tgt, set()).add(cf)

# ---- 2. RELR ----
mod0 = struct.unpack_from("<I", img, 4)[0]
dyn = mod0 + struct.unpack_from("<i", img, mod0+4)[0]
DT = {}; p = dyn
while True:
    t,v = struct.unpack_from("<QQ", img, p); p += 16
    if t == 0: break
    DT.setdefault(t, v)
relr, relrsz = DT[0x24], DT[0x23]
ptr_slots = []
where = 0
i = relr
while i < relr + relrsz:
    e = struct.unpack_from("<Q", img, i)[0]; i += 8
    if e & 1 == 0:
        where = e; ptr_slots.append(where); where += 8
    else:
        bits = e >> 1; j = where
        while bits:
            if bits & 1: ptr_slots.append(j)
            bits >>= 1; j += 8
        where += 63*8
ptr_targets = {}  # stored target value -> [slot,...]
for s in ptr_slots:
    if s+8 <= len(img):
        val = struct.unpack_from("<Q", img, s)[0]
        ptr_targets.setdefault(val, []).append(s)
print(f"insns≈{len(insn_addr)} funcs={len(fstarts)} relr_slots={len(ptr_slots)} distinct_targets={len(ptr_targets)}")

# ---- 3. upward BFS from the copy wrappers ----
seeds = [0x5d5d0, 0x5d6a0, 0x5d540, 0x5d900]
# include the thunk tail-branch chain explicitly: map wrapper<-thunk via branch_edges
seen = set(); frontier = list(seeds)
table_entries = []   # (func, slots) functions that are pointer-table targets
depth = {s:0 for s in seeds}
while frontier:
    nf = []
    for f in frontier:
        if f in seen: continue
        seen.add(f)
        if f in ptr_targets:
            table_entries.append((f, ptr_targets[f]))
        for caller in rev.get(f, ()):
            if caller not in seen:
                nf.append(caller); depth.setdefault(caller, depth.get(f,0)+1)
        # also follow tail-b into f (thunks): any site that branches to f whose
        # own function isn't already counted
        for site in branch_edges.get(f, ()):
            cf = func_of(site)
            if cf not in seen and cf not in nf:
                nf.append(cf); depth.setdefault(cf, depth.get(f,0)+1)
    frontier = nf

print(f"\nupward-reachable functions from copy wrappers: {len(seen)}")
print("\n=== functions in that set that are POINTER-TABLE targets (indirect dispatch entries) ===")
for f, slots in sorted(table_entries):
    print(f"  func {f:#x} <- table slot(s) {[hex(s) for s in slots]}  (depth {depth.get(f,'?')})")

cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "detail":
    print("\n=== 25 upward funcs by depth, with reverse callers ===")
    for f in sorted(seen, key=lambda x: depth.get(x,99)):
        print(f"  d{depth.get(f,'?'):>2} {f:#08x}  <- callers {[hex(x) for x in sorted(rev.get(f,()))][:10]}")
    def dump_table(slot):
        s = slot
        while (s-8) in {x for x in ptr_slots}: s -= 8
        # contiguous run of RELR slots
        slotset = set(ptr_slots)
        s = slot
        while (s-8) in slotset: s -= 8
        e = slot
        while (e+8) in slotset: e += 8
        print(f"  table {s:#x}..{e+8:#x} ({(e-s)//8+1} entries):")
        for o in range(s, e+8, 8):
            v = struct.unpack_from("<Q", img, o)[0]
            print(f"    [{o:#x}] -> {v:#x}  func_of={func_of(v):#x}")
    print("\n=== table around 0xfbd58 (the 0x57160 dispatch entry) ===")
    dump_table(0xfbd58)
if cmd == "roots":
    print("\n=== are the Phase-1 roots reached? ===")
    for r in (0x534e4,0x53584,0x531dc):
        print(f"  {r:#x}: in upward set = {r in seen}; is table target = {r in ptr_targets} "
              f"slots={[hex(s) for s in ptr_targets.get(r,[])]}; direct callers={[hex(x) for x in rev.get(r,())][:8]}")

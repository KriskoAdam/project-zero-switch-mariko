#!/usr/bin/env python3
"""Parse the NFC main module's MOD0 -> .dynamic -> .rela.dyn, reconstruct every
R_AARCH64_RELATIVE pointer (addend = target). Then locate the dispatch/vtable
tables that point at the Phase-1 chain functions."""
import struct, sys
img = bytearray(open(r"E:\Mariko work\tools\nfc\main.textimage.bin", "rb").read())

# MOD0: word at text+4 = offset to MOD0 (module-relative)
mod0 = struct.unpack_from("<I", img, 4)[0]
assert img[mod0:mod0+4] == b"MOD0", (hex(mod0), img[mod0:mod0+4])
dyn_off = mod0 + struct.unpack_from("<i", img, mod0+4)[0]

# .dynamic: array of (u64 tag, u64 val) until tag==0
DT = {}
p = dyn_off
for _ in range(200):
    tag, val = struct.unpack_from("<QQ", img, p); p += 16
    if tag == 0: break
    DT.setdefault(tag, val)
# DT_RELA=7, DT_RELASZ=8, DT_RELAENT=9, DT_RELACOUNT=0x6ffffff9
rela = DT.get(7); relasz = DT.get(8); relaent = DT.get(9, 0x18)
print(f"MOD0@{mod0:#x} dynamic@{dyn_off:#x} RELA@{rela:#x} size={relasz:#x} ent={relaent:#x}")

R_AARCH64_RELATIVE = 0x403
relocs = {}   # r_offset -> addend
addend_at = {}  # addend -> [r_offset,...]
n = relasz // relaent
for i in range(n):
    off, info, add = struct.unpack_from("<QQq", img, rela + i*relaent)
    if (info & 0xffffffff) == R_AARCH64_RELATIVE:
        relocs[off] = add
        addend_at.setdefault(add, []).append(off)
print(f"RELATIVE relocs: {len(relocs)}")

cmd = sys.argv[1] if len(sys.argv) > 1 else "find"
chain = [0x534e4,0x53584,0x531dc,0x54ba0,0x54ba8,0x54bb0,0x58ad0,0x58b90,0x58c40,
         0x55738,0x55740,0x55748,0x577c0,0x57850,0x578d0,0x5d5d0,0x5d6a0,0x5d540,0x5d900]

if cmd == "find":
    print("\n=== chain functions that are pointed-to by a reloc (dispatch/vtable) ===")
    for a in chain:
        slots = addend_at.get(a, [])
        print(f"  {a:#x}: pointed-to at {[hex(s) for s in slots]}")

elif cmd == "table":
    # dump the contiguous pointer table around a given slot: consecutive 8-byte
    # reloc entries form the table; show each addend.
    slot = int(sys.argv[2], 16)
    # find start: walk back while (slot-8) is also a reloc
    s = slot
    while (s-8) in relocs: s -= 8
    e = slot
    while (e+8) in relocs: e += 8
    print(f"table {s:#x}..{e+8:#x}  ({(e-s)//8+1} entries)")
    for o in range(s, e+8, 8):
        print(f"  [{o:#x}] -> {relocs[o]:#x}")

elif cmd == "dumptab":
    s = int(sys.argv[2],16); e = int(sys.argv[3],16)
    for o in range(s, e, 8):
        if o in relocs: print(f"  [{o:#x}] -> {relocs[o]:#x}")

#!/usr/bin/env python3
"""
Task 13 — extract the NFC sysmodule `main` NSO (ExeFS) from Firmware.23.6.0.zip
and decompress it to a flat memory image for disassembly.

Reuses the crypto from extract_nca.py (same dir). ExeFS section is a PFS0 under
a HierarchicalSha256 hash layer (hash_type==2); RomFS extractor handled IVFC
(hash_type==3) only, so this adds the PFS0/HierarchicalSha256 path.

Verifies against BOTH prior reports:
  main      sha256 50cb974c4be63a09d3459b34dd1fa1e306c3bd550f38c77695bc8f03a41e95a6  (564129 B)
  main.npdm sha256 ae62f362d7834ed14143a1d52dd834c899d96fd1808a851d6c40ae4ff4a907db  (1192 B)
  NSO build id (reported) b2627a5faa8cc4da81b8a4369458e8f...
"""
import os, sys, struct, hashlib
from Crypto.Cipher import AES
import lz4.block
import extract_nca as E   # reuse load_keys, open_nca_stream, decrypt_nca_header, parse_header, decrypt_file_range, get_fs_header_info

WORK = r"E:\Mariko work"
OUT  = os.path.join(WORK, "tools", "nfc")
NFC_NCA = "183166177cd0bf2a516c61a2e3293238.nca"
ZIP = "Firmware.23.6.0.zip"
EXPECT = {
    "main":      (564129, "50cb974c4be63a09d3459b34dd1fa1e306c3bd550f38c77695bc8f03a41e95a6"),
    "main.npdm": (1192,   "ae62f362d7834ed14143a1d52dd834c899d96fd1808a851d6c40ae4ff4a907db"),
}

def parse_pfs0(blob):
    assert blob[:4] == b"PFS0", f"bad PFS0 magic {blob[:4]!r}"
    n, stab = struct.unpack_from("<II", blob, 4)
    ents = []
    base = 0x10
    for i in range(n):
        off, size, soff, _ = struct.unpack_from("<QQII", blob, base + i*0x18)
        ents.append((off, size, soff))
    stab_base = base + n*0x18
    data_base = stab_base + stab
    out = {}
    for off, size, soff in ents:
        name_end = blob.index(b"\x00", stab_base + soff)
        name = blob[stab_base+soff:name_end].decode()
        out[name] = blob[data_base+off: data_base+off+size]
    return out

def decompress_nso(nso):
    assert nso[:4] == b"NSO0", f"bad NSO magic {nso[:4]!r}"
    flags = struct.unpack_from("<I", nso, 0x0C)[0]
    segs = {}
    for idx, (name, hdr_off, csize_off) in enumerate([
            ("text", 0x10, 0x60), ("ro", 0x20, 0x64), ("data", 0x30, 0x68)]):
        f_off, m_off, d_size = struct.unpack_from("<III", nso, hdr_off)
        c_size = struct.unpack_from("<I", nso, csize_off)[0]
        comp = bool(flags & (1 << idx))
        raw = nso[f_off:f_off+c_size]
        seg = lz4.block.decompress(raw, uncompressed_size=d_size) if comp else raw[:d_size]
        assert len(seg) == d_size, f"{name}: {len(seg)} != {d_size}"
        segs[name] = (m_off, seg)
    build_id = nso[0x40:0x60].hex()
    total = max(m+len(s) for m, s in segs.values())
    img = bytearray(total)
    for name,(m,s) in segs.items():
        img[m:m+len(s)] = s
    return bytes(img), segs, build_id, flags

def main():
    keys = E.load_keys(os.path.join(WORK, "prod.keys"))
    f, zf = E.open_nca_stream(os.path.join(WORK, ZIP), NFC_NCA)
    try:
        dec = E.decrypt_nca_header(f, keys["header_key"])
        h = E.parse_header(dec)
        print(f"NCA3 title={h['title_id']:016x} ctype={h['content_type']} "
              f"crypto={h['crypto_type']}/{h['crypto_type2']} kaek_ind={h['kaek_ind']} "
              f"rights_id={h['rights_id'].hex()}")
        # find ExeFS section: fs_type(raw[0x2])==1 PartitionFs, hash_type(raw[0x3])==2 Sha256
        exe = None
        for i, sec in enumerate(h["sections"]):
            if not sec["media_start"]:
                continue
            r = sec["fs_header_raw"]
            fstype, hashtype, enc = r[0x2], r[0x3], r[0x4]
            print(f"section {i}: fs_type={fstype} hash_type={hashtype} enc={enc} "
                  f"media=[{sec['media_start']:#x},{sec['media_end']:#x})")
            if fstype == 1 and hashtype == 2:
                exe = (i, sec, {"crypt_type": enc, "section_ctr": r[0x140:0x148]})
        if not exe:
            raise SystemExit("no ExeFS/PFS0 section found")
        i, sec, fsinfo = exe
        section_ofs = sec["media_start"] * 0x200
        r = sec["fs_header_raw"]
        # HierarchicalSha256 superblock at fs_header+0x8
        master = r[0x8:0x28]
        block_size, always2 = struct.unpack_from("<II", r, 0x28)
        htab_off, htab_size, pfs0_off, pfs0_size = struct.unpack_from("<QQQQ", r, 0x30)
        print(f"  pfs0 region off={pfs0_off:#x} size={pfs0_size:#x} (section-relative)")
        # brute-force key_area key: pick the one that yields 'PFS0' magic
        cand = []
        rev = max(h["crypto_type"], h["crypto_type2"]); rev -= 1 if rev else 0
        for kn, kv in sorted(keys.items()):
            if kn.startswith("key_area_key_") and len(kv) == 16:
                cand.append((kn, AES.new(kv, AES.MODE_ECB).decrypt(h["_hdr"][0x300:0x340])))
        chosen = None
        for kn, area in cand:
            xkey, ckey = area[0:32], area[32:48]
            try:
                magic = E.decrypt_file_range(f, section_ofs, pfs0_off, 16, xkey, ckey, fsinfo)
            except Exception:
                continue
            if magic[:4] == b"PFS0":
                chosen = (kn, xkey, ckey); print(f"  [key] {kn} -> PFS0 magic OK"); break
        if not chosen:
            raise SystemExit("no key_area key produced PFS0 magic")
        kn, xkey, ckey = chosen
        pfs0 = E.decrypt_file_range(f, section_ofs, pfs0_off, pfs0_size, xkey, ckey, fsinfo)
        files = parse_pfs0(pfs0)
        print(f"  ExeFS files: {list(files.keys())}")
        os.makedirs(OUT, exist_ok=True)
        for name, (esz, esha) in EXPECT.items():
            if name not in files:
                print(f"  [MISS] {name} not in ExeFS"); continue
            b = files[name]
            got = hashlib.sha256(b).hexdigest()
            ok = (len(b) == esz and got == esha)
            print(f"  {name}: {len(b)} B sha={got} -> {'VERIFIED' if ok else 'MISMATCH'}")
            with open(os.path.join(OUT, name), "wb") as o:
                o.write(b)
        # decompress the NSO
        nso = files["main"]
        img, segs, build_id, flags = decompress_nso(nso)
        with open(os.path.join(OUT, "main.textimage.bin"), "wb") as o:
            o.write(img)
        print(f"  NSO flags={flags:#x} build_id={build_id}")
        for nm,(m,s) in segs.items():
            print(f"    seg {nm}: mem_off={m:#x} size={len(s):#x}")
        print(f"  WROTE {os.path.join(OUT,'main.textimage.bin')} ({len(img)} B)")
        # stash the segment map for the disassembler
        with open(os.path.join(OUT, "segmap.txt"), "w") as o:
            o.write(f"build_id={build_id}\nflags={flags:#x}\n")
            for nm,(m,s) in segs.items():
                o.write(f"{nm} {m:#x} {len(s):#x}\n")
    finally:
        zf.close(); f.close()

if __name__ == "__main__":
    main()

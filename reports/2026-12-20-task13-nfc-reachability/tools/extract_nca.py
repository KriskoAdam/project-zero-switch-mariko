#!/usr/bin/env python3
"""
Task 3 — NCA/RomFS extractor for Switch firmware Browser NCAs.

Usage:
    python extract_nca.py            # both firmwares
    python extract_nca.py 23.6.0     # one firmware

Reads the NCA straight out of the firmware zip (no full-zip extraction),
decrypts the NCA3 header (AES-XTS, flat header_key), the key area
(AES-ECB with key_area_keys[rev][type]), the RomFS section (XTS or CTR per
FsHeader), walks the RomFS, and carves webkit_wkc.nro.lz4 -> .nro
(strips 4-byte LE size prefix, lz4_block decompresses).

All crypto/struct mechanics pinned from hactool source (tools/ref/):
  - nca.c:424-429  crypto_type = max(hdr[0x206], hdr[0x220]); if nonzero -= 1  (revision)
  - nca.c:685       key area = AES-128-ECB(key_area_keys[rev][hdr[0x207]], encrypted_keys @hdr+0x300, 0x40)
  - extkeys.c       key_area_key_{application,ocean,system}_%02x -> [rev][type]
  - nca.c:530-534   XTS sections use decrypted_keys[0:32]; CTR sections use decrypted_keys[2] (16B)
  - nca.c:477       section file offset = media_start_offset * 0x200
  - nca.c:499-506   CTR counter[0..7] = section_ctr[8] reversed; [8..15] = LE64(section_ofs >> 4)
  - aes.c:138       XTS tweak: sector LE in HIGH 8 bytes (tweak[8]=LSB..tweak[0xF]=MSB, low 8 bytes 0)
  - nca.c:1070      RomFS header at IVFC level data_offset; romfs.c:25 file pos =
                    romfs_offset + hdr.data_offset + fentry.offset
"""
import os
import sys
import zipfile
import struct
import hashlib

from Crypto.Cipher import AES
import lz4.block

WORK = r"E:\Mariko work"
OUT_DIR = os.path.join(WORK, "tools")
CACHE_DIR = os.path.join(WORK, "tools", "cache")

TARGETS = {
    "23.5.0": ("Firmware.23.5.0.zip", "6634e64a79d54e6569f4b600f96e8eac.nca"),
    "23.6.0": ("Firmware.23.6.0.zip", "d1863a4995912558a765d9d5a8ebde15.nca"),
}
WANTED_BASENAME = "webkit_wkc.nro.lz4"

ROMFS_ENTRY_EMPTY = 0xFFFFFFFF
IVFC_MAGIC = 0x43465649
ROMFS_HEADER_SIZE = 0x50


# ---------------------------------------------------------------- keys / io

def load_keys(path):
    keys = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("[") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            keys[k.strip().lower()] = bytes.fromhex(v.strip().replace(" ", ""))
    return keys


def open_nca_stream(zip_path, entry_name):
    """Return a seekable, read-only file object for the NCA inside the zip.

    STORED entries are read in place; COMPRESSED entries are extracted once
    into tools\\cache\\ (single file, not the whole zip)."""
    zf = zipfile.ZipFile(zip_path, "r")
    match = [n for n in zf.namelist() if n.lower().endswith(entry_name.lower())]
    if not match:
        raise SystemExit(f"[FATAL] {entry_name} not found in {zip_path}")
    name = match[0]
    info = zf.getinfo(name)
    print(f"  zip entry: {name} ({info.file_size:,} bytes, "
          f"compress_type={info.compress_type})")
    if info.compress_type == zipfile.ZIP_STORED:
        return zf.open(name, "r"), zf
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = os.path.join(CACHE_DIR, os.path.basename(name))
    if not (os.path.isfile(cache_path) and os.path.getsize(cache_path) == info.file_size):
        print(f"  extracting {name} -> {cache_path} (compressed entry)")
        with zf.open(name, "r") as src, open(cache_path, "wb") as dst:
            while True:
                chunk = src.read(1 << 22)
                if not chunk:
                    break
                dst.write(chunk)
    return open(cache_path, "rb"), zf


# ---------------------------------------------------------------- crypto

def xts_decrypt(key32, data, sector0):
    """Nintendo AES-XTS: XTS data unit = 0x200-byte sector; sector stored
    BIG-ENDIAN in the HIGH 8 bytes of the tweak (empirically verified,
    diag2/diag3). Sector index restarts per stream (caller passes sector0)."""
    out = bytearray()
    for base in range(0, len(data), 0x200):
        chunk = data[base:base + 0x200]
        pad = (-len(chunk)) % 16
        sector = sector0 + base // 0x200
        tweak = b"\x00" * 8 + struct.pack(">Q", sector)
        c = AES.new(key32, AES.MODE_XTS, tweak=tweak)
        out += c.decrypt(chunk + b"\x00" * pad)[:len(chunk)]
    return bytes(out)


def ctr_decrypt(key16, data, abs_ofs, section_ctr):
    """CTR: counter[0..7] = section_ctr reversed; [8..15] = BIG-ENDIAN
    (abs_ofs >> 4). VERIFIED empirically 2026-12-15: sha256 of decrypted
    level-0 data == IVFC master_hash ONLY with this layout (see diag5).
    abs_ofs = ABSOLUTE position in the NCA file (section base + rel pos),
    per hactool nca.c nca_update_ctr(ctx->ctr, ctx->offset + offset)."""
    pad = (-len(data)) % 16
    data = data + b"\x00" * pad
    n = len(data) // 16
    prefix = bytes(reversed(section_ctr[:8]))
    ctr0 = abs_ofs >> 4
    counters = b"".join(prefix + struct.pack(">Q", ctr0 + i) for i in range(n))
    ks = AES.new(key16, AES.MODE_ECB).encrypt(counters)
    iv = int.from_bytes(data, "little") ^ int.from_bytes(ks, "little")
    return iv.to_bytes(len(data), "little")[:len(data) - pad] if pad else \
        iv.to_bytes(len(data), "little")


# ---------------------------------------------------------------- NCA parse

def decrypt_nca_header(f, header_key):
    f.seek(0)
    raw = f.read(0xC00)
    dec = xts_decrypt(header_key, raw, 0)
    magic = struct.unpack_from("<I", dec, 0x200)[0]
    if magic != 0x3341434E:
        raise SystemExit(f"[FATAL] bad NCA magic after header decrypt: {magic:#010x} "
                         "(wrong header_key or tweak layout)")
    return dec


def parse_header(dec):
    h = {}
    h["_hdr"] = dec
    h["content_type"] = dec[0x205]
    h["crypto_type"] = dec[0x206]
    h["kaek_ind"] = dec[0x207]
    h["nca_size"] = struct.unpack_from("<Q", dec, 0x208)[0]
    h["title_id"] = struct.unpack_from("<Q", dec, 0x210)[0]
    h["crypto_type2"] = dec[0x220]
    h["rights_id"] = dec[0x230:0x240]
    h["sections"] = []
    for i in range(4):
        ms, me = struct.unpack_from("<II", dec, 0x240 + i * 0x10)
        h["sections"].append({"media_start": ms, "media_end": me,
                              "hash": dec[0x280 + i * 0x20:0x2A0 + i * 0x20],
                              "enc_keys": dec[0x300 + i * 0x10:0x310 + i * 0x10],
                              "fs_header_raw": dec[0x400 + i * 0x200:0x600 + i * 0x200]})
    return h


def decrypt_key_area(h, keys):
    """Return (rev, type_name, decrypted 0x40 key block)."""
    rev = max(h["crypto_type"], h["crypto_type2"])
    if rev:
        rev -= 1
    types = ["application", "ocean", "system"]
    t = h["kaek_ind"]
    if t >= len(types):
        raise SystemExit(f"[FATAL] kaek_ind {t} out of range")
    name = f"key_area_key_{types[t]}_{rev:02x}"
    kaek = keys.get(name)
    if kaek is None:
        print(f"  [warn] computed {name} missing from prod.keys — will brute-force")
        return None, None, None
    # encrypted_keys is the contiguous 0x40 block @hdr+0x300 == dec[0x300:0x340]
    dec = AES.new(kaek, AES.MODE_ECB).decrypt(h["_hdr"][0x300:0x340])
    return rev, types[t], dec


def find_working_keys(f, h, fs, ivfc, section_ofs, keys):
    """Try computed key first, then brute-force all key_area_key_* in prod.keys.
    Verification (CTR sections): decrypt level-0 data and compare sha256 with
    the IVFC master_hash from the superblock (hactool's superblock check)."""
    candidates = []
    rev, tname, dec = decrypt_key_area(h, keys)
    if dec is not None:
        candidates.append((f"{tname}_rev{rev:02x}", dec))
    for kname, kval in sorted(keys.items()):
        if kname.startswith("key_area_key_") and len(kval) == 16:
            dec = AES.new(kval, AES.MODE_ECB).decrypt(h["_hdr"][0x300:0x340])
            if dec not in [d for _, d in candidates]:
                candidates.append((kname, dec))
    ct = fs["crypt_type"]
    if ct == 3:  # CTR: hash-check against master_hash
        l0 = ivfc["levels"][0]
        f.seek(section_ofs + l0["logical"])
        raw = f.read(l0["bs"])
        for kname, dec in candidates:
            plain = ctr_decrypt(dec[32:48], raw, section_ofs + l0["logical"],
                                fs["section_ctr"])
            if hashlib.sha256(plain[:l0["bs"]]).digest() == ivfc["master_hash"]:
                print(f"  [key] {kname} VERIFIED (IVFC master hash OK)")
                return dec
    elif ct == 2:  # XTS: no cheap oracle here; trust computed key only
        if candidates:
            print(f"  [key] using computed key {candidates[0][0]} (XTS, no hash check)")
            return candidates[0][1]
    raise SystemExit("[FATAL] no key_area key reproduced the IVFC master hash")


def get_fs_header_info(raw):
    return {
        "partition_type": raw[0x2],
        "fs_type": raw[0x3],
        "crypt_type": raw[0x4],
        "section_ctr": raw[0x140:0x148],
    }


# ---------------------------------------------------------------- RomFS

def parse_ivfc_superblock(fs_raw):
    """Parse the IVFC superblock — it lives IN PLAINTEXT inside the FsHeader
    (fs_raw+0x8, 0x138 bytes), NOT in the section data. Layout pinned from
    hactool ivfc.h (fetched 2026-12-15):
      +0x00 magic 'IVFC' | +0x04 id | +0x08 master_hash_size | +0x0C num_levels
      +0x10 level_headers[6] x 0x18 {u64 logical_offset; u64 hash_data_size;
                                     u32 block_size_exp; u32 reserved}
      +0xA0 reserved[0x20] | +0xC0 master_hash[0x20]"""
    sb = fs_raw[0x8:0x140]
    magic, id_, mhs, num_levels = struct.unpack_from("<IIII", sb, 0)
    if magic != IVFC_MAGIC:
        raise SystemExit(f"[FATAL] bad IVFC magic {magic:#010x} in FsHeader superblock")
    num_levels = min(num_levels, 6)
    levels = []
    for i in range(num_levels):
        o = 0x10 + i * 0x18
        lo, hds, bs_exp, _ = struct.unpack_from("<QQII", sb, o)
        levels.append({"logical": lo, "hds": hds, "bs": 1 << bs_exp})
    print(f"  IVFC: id={id_:#x} num_levels={num_levels} "
          f"levels={[hex(l['logical']) for l in levels]}")
    return {"num_levels": num_levels, "levels": levels,
            "master_hash": sb[0xC0:0xE0]}


def parse_romfs(f, section_ofs, xkey32, ckey16, fsinfo, ivfc):
    """Decrypt+parse the RomFS inside one section. Returns (list_of_files).
    The IVFC superblock is already parsed (from the FsHeader); the section
    data holds the hash-tree levels plus the RomFS image at the last level's
    logical offset (hactool nca.c:1070)."""
    def read_dec(pos, size):
        return decrypt_file_range(f, section_ofs, pos, size, xkey32, ckey16, fsinfo)

    # find the level whose logical offset points at a valid romfs_hdr
    # (header_size field == 0x50); hactool uses the last of 6 levels.
    romfs_offset = None
    order = sorted(range(len(ivfc["levels"])),
                   key=lambda i: ivfc["levels"][i]["logical"], reverse=True)
    for i in order:
        lo = ivfc["levels"][i]["logical"]
        if not lo:
            continue
        hdr_peek = read_dec(lo, 8)
        if struct.unpack_from("<Q", hdr_peek, 0)[0] == ROMFS_HEADER_SIZE:
            print(f"  IVFC level {i}: logical_offset={lo:#x} "
                  f"hash_data_size={ivfc['levels'][i]['hds']:#x} "
                  f"block_size={ivfc['levels'][i]['bs']:#x} -> RomFS header")
            romfs_offset = lo
            break
    if romfs_offset is None:
        raise SystemExit("[FATAL] no IVFC level points at a valid RomFS header")

    # romfs_hdr_t (10 x u64, ivfc.h)
    hdr_raw = read_dec(romfs_offset, ROMFS_HEADER_SIZE)
    (header_size, dir_hash_off, dir_hash_size, dir_meta_off, dir_meta_size,
     file_hash_off, file_hash_size, file_meta_off, file_meta_size,
     data_offset) = struct.unpack_from("<10Q", hdr_raw, 0)
    print(f"  romfs_hdr: dir_meta={dir_meta_size:#x}@{dir_meta_off:#x} "
          f"file_meta={file_meta_size:#x}@{file_meta_off:#x} data={data_offset:#x}")

    dirs = read_dec(romfs_offset + dir_meta_off, dir_meta_size)
    files = read_dec(romfs_offset + file_meta_off, file_meta_size)

    def read_direntry(off):
        parent, sibling, child, file_, hash_, name_size = struct.unpack_from("<6I", dirs, off)
        name = dirs[off + 0x18:off + 0x18 + name_size].decode("utf-8", "replace")
        return {"parent": parent, "sibling": sibling, "child": child,
                "file": file_, "name": name}

    def read_fentry(off):
        # romfs_fentry_t (ivfc.h): parent@0 sibling@4 offset(u64)@8
        # size(u64)@0x10 hash(u32)@0x18 name_size@0x1C -> name@0x20.
        parent, sibling, offset, size, hash_, name_size = struct.unpack_from("<IIQQII", files, off)
        name = files[off + 0x20:off + 0x20 + name_size].decode("utf-8", "replace")
        return {"parent": parent, "sibling": sibling, "offset": offset,
                "size": size, "name": name}

    found = []

    def visit_dir(off, path):
        e = read_direntry(off)
        cur = path + "/" + e["name"] if e["name"] else path
        if e["file"] != ROMFS_ENTRY_EMPTY:
            # Mirror hactool romfs_visit_file (romfs.c:7-34): the first fentry
            # is reached via direntry.file, then the SIBLING chain of fentries
            # yields the remaining files of this directory.
            fo = e["file"]
            while fo != ROMFS_ENTRY_EMPTY:
                fe = read_fentry(fo)
                found.append({"path": cur, **fe})
                fo = fe["sibling"]
        if e["child"] != ROMFS_ENTRY_EMPTY:
            visit_dir(e["child"], cur)
        if e["sibling"] != ROMFS_ENTRY_EMPTY:
            visit_dir(e["sibling"], path)

    sys.setrecursionlimit(10000)
    visit_dir(0, "")
    return found, romfs_offset, data_offset


def decrypt_file_range(f, section_ofs, pos_in_section, size, xkey32, ckey16, fsinfo):
    """Decrypt [pos, pos+size) within a section (positions section-relative)."""
    ct = fsinfo["crypt_type"]
    if ct == 1:
        f.seek(section_ofs + pos_in_section)
        return f.read(size)
    if ct == 2:
        aligned = pos_in_section & ~(0x200 - 1)
        f.seek(section_ofs + aligned)
        raw = f.read(((size + (pos_in_section - aligned) + 0x1FF) & ~0x1FF))
        dec = xts_decrypt(xkey32, raw, aligned // 0x200)
        return dec[pos_in_section - aligned: pos_in_section - aligned + size]
    if ct == 3:
        # CTR operates on 16-byte blocks; handle unaligned starts by
        # decrypting the containing blocks and slicing (hactool does the same).
        aligned = pos_in_section & ~0xF
        lead = pos_in_section - aligned
        f.seek(section_ofs + aligned)
        raw = f.read(((size + lead + 0xF) & ~0xF))
        dec = ctr_decrypt(ckey16, raw, section_ofs + aligned, fsinfo["section_ctr"])
        return dec[lead: lead + size]
    raise SystemExit(f"[FATAL] unhandled crypt_type {ct}")


# ---------------------------------------------------------------- main

def verify_manifest(version, files):
    """Cross-check the RomFS walk against the prior team's manifest:
    file count, total bytes, per-file sizes; returns {path: (size, sha256)}."""
    man = os.path.join(WORK, "Nutasks", "i-want-you-to-perform-a", "NU2_EVIDENCE",
                       f"BrowserDll_manifest_{version}.csv")
    if not os.path.isfile(man):
        print("  [warn] manifest not found — skipping validation")
        return {}
    import csv
    expect = {}
    with open(man, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            expect[row["relative_path"]] = (int(row["size_bytes"]), row["sha256"])
    got = {fe["path"].lstrip("/"): fe["size"] for fe in files}
    total_exp = sum(s for s, _ in expect.values())
    print(f"  manifest: {len(expect)} files / {total_exp:,} B  vs  walk: "
          f"{len(got)} files / {sum(got.values()):,} B")
    missing = sorted(set(expect) - set(got))
    extra = sorted(set(got) - set(expect))
    badsize = sorted(p for p in expect if p in got and got[p] != expect[p][0])
    print(f"  validate: missing={len(missing)} extra={len(extra)} "
          f"size_mismatch={len(badsize)}")
    for p in missing[:5]:
        print(f"    missing: {p}")
    for p in extra[:5]:
        print(f"    extra: {p}")
    for p in badsize[:5]:
        print(f"    size mismatch: {p} (walk={got[p]:,} manifest={expect[p][0]:,})")
    return expect


def process(version, zip_name, nca_name, keys):
    print(f"=== firmware {version} ===")
    zip_path = os.path.join(WORK, zip_name)
    f, zf = open_nca_stream(zip_path, nca_name)
    try:
        header_key = keys["header_key"]
        dec = decrypt_nca_header(f, header_key)
        h = parse_header(dec)
        print(f"  NCA3: title={h['title_id']:016x} content_type={h['content_type']} "
              f"crypto_type={h['crypto_type']}/{h['crypto_type2']} kaek_ind={h['kaek_ind']} "
              f"rights_id={h['rights_id'].hex()}")
        if h["rights_id"] != b"\x00" * 16:
            raise SystemExit("[FATAL] nonzero rights_id — titlekey path needed (not implemented)")

        rev, tname, _ = decrypt_key_area(h, keys)  # computed candidate (may be None)
        print(f"  computed key candidate: rev={rev} type={tname}")

        # Locate the RomFS section first.
        romfs_sec = None
        for i, sec in enumerate(h["sections"]):
            if not sec["media_start"]:
                continue
            fs = get_fs_header_info(sec["fs_header_raw"])
            if sec["hash"] != b"\x00" * 32:
                digest = hashlib.sha256(sec["fs_header_raw"]).digest()
                print(f"  section {i}: fsheader sha256 verify: {'OK' if digest == sec['hash'] else 'MISMATCH'}")
            print(f"  section {i}: part={fs['partition_type']} fs={fs['fs_type']} "
                  f"crypt={fs['crypt_type']} media=[{sec['media_start']:#x},{sec['media_end']:#x}) "
                  f"ctr={fs['section_ctr'].hex()}")
            if fs["partition_type"] == 0 and fs["fs_type"] == 3:
                if romfs_sec is None:
                    romfs_sec = (i, sec, fs)
        if romfs_sec is None:
            raise SystemExit("[FATAL] no RomFS section found")
        i, sec, fs = romfs_sec
        if fs["crypt_type"] == 4:
            raise SystemExit("[FATAL] BKTR section — not handled")

        section_ofs = sec["media_start"] * 0x200
        ivfc = parse_ivfc_superblock(sec["fs_header_raw"])
        dec_keys_area = find_working_keys(f, h, fs, ivfc, section_ofs, keys)
        xkey32 = dec_keys_area[0:32]
        ckey16 = dec_keys_area[32:48]
        print(f"  section keys: xkey={xkey32.hex()} ckey={ckey16.hex()}")

        files, romfs_offset, data_offset = parse_romfs(
            f, section_ofs, xkey32, ckey16, fs, ivfc)
        print(f"  RomFS files: {len(files)}")
        expect = verify_manifest(version, files)
        # NOTE: BOTH core_0 and core_3 contain webkit_wkc.nro.lz4 — must pick
        # the core_3/cfi_nncfi one (the differential target).
        hits = [fe for fe in files if fe["name"] == WANTED_BASENAME
                and "core_3" in fe["path"] and "cfi_nncfi" in fe["path"]]
        for fe in hits:
            print(f"    HIT: {fe['path']} size={fe['size']:#x} off={fe['offset']:#x}")
        if not hits:
            print("    [warn] target not found; dumping all paths")
            for fe in files[:200]:
                print(f"      {fe['path']} ({fe['size']:#x})")
            return
        if len(hits) > 1:
            print(f"    [warn] {len(hits)} matches — using first")
        fe = hits[0]
        pos = romfs_offset + data_offset + fe["offset"]
        payload = decrypt_file_range(f, sec["media_start"] * 0x200, pos,
                                     fe["size"], xkey32, ckey16, fs)
        rel = fe["path"].lstrip("/")
        if rel in expect:
            exp_size, exp_sha = expect[rel]
            ok = (len(payload) == exp_size and
                  hashlib.sha256(payload).hexdigest() == exp_sha)
            print(f"  payload sha256 vs manifest: {'OK' if ok else 'MISMATCH'}")
            if not ok:
                print(f"    got  {len(payload):,} B sha={hashlib.sha256(payload).hexdigest()}")
                print(f"    want {exp_size:,} B sha={exp_sha}")
        comp_size = struct.unpack_from("<I", payload, 0)[0]
        print(f"  payload: {len(payload):,} bytes, lz4 prefix says {comp_size:,}")
        # FRAMING SOLVED (session H, diag6/diag7): payload[0:4] = LE32
        # decompressed size; payload[4:] = one raw LZ4 block. The output is
        # NOT ELF-magic — the artifact is a flat NRO image whose first bytes
        # are 01 00 00 00 + section pointers (matches prior team's
        # NU4_EVIDENCE ground truth byte-for-byte; do NOT add an ELF check).
        nro = lz4.block.decompress(payload[4:], uncompressed_size=comp_size)
        out_path = os.path.join(OUT_DIR, f"webkit_wkc_{version}.nro")
        with open(out_path, "wb") as o:
            o.write(nro)
        print(f"  WROTE {out_path} ({len(nro):,} bytes) sha256={hashlib.sha256(nro).hexdigest()}")
    finally:
        zf.close()
        f.close()


def _kaek(keys, rev, tname):
    return keys[f"key_area_key_{tname}_{rev:02x}"]


if __name__ == "__main__":
    keys = load_keys(os.path.join(WORK, "prod.keys"))
    print(f"prod.keys: {len(keys)} keys")
    sel = sys.argv[1] if len(sys.argv) > 1 else None
    for ver, (zip_name, nca_name) in TARGETS.items():
        if sel and sel != ver:
            continue
        process(ver, zip_name, nca_name, keys)
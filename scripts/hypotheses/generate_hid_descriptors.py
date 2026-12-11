#!/usr/bin/env python3
"""Emit offline HID report-descriptor corpus and JSON manifest; never enumerates USB."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

# Standard boot-keyboard style report descriptor (report descriptor only).
BASE = bytes.fromhex("05 01 09 06 A1 01 05 07 19 E0 29 E7 15 00 25 01 75 01 95 08 81 02 95 01 75 08 81 01 95 05 75 01 05 08 19 01 29 05 91 02 95 01 75 03 91 01 95 06 75 08 15 00 25 65 05 07 19 00 29 65 81 00 C0")

def corpus() -> list[tuple[str,str,bytes]]:
    out=[("valid_keyboard","baseline",BASE)]
    # Each variant changes one descriptor field/item relative to BASE.
    b=bytearray(BASE); b[19]=0xff; out.append(("report_count_extreme","one report-count value changed 8 -> 255",bytes(b)))
    b=bytearray(BASE); b[17]=0x7f; out.append(("report_size_extreme","one report-size value changed 1 -> 127",bytes(b)))
    b=bytearray(BASE); b[13]=0x02; out.append(("logical_min_exceeds_max","logical minimum changed 0 -> 2 while maximum remains 1",bytes(b)))
    b=bytearray(BASE); b[16]=0x76; out.append(("short_item_size_mismatch","one item prefix changed from one-byte to two-byte payload",bytes(b)))
    out.append(("truncated_collection_end","final End Collection item removed",BASE[:-1]))
    out.append(("reserved_item_type","one reserved short-item byte inserted before End Collection",BASE[:-1]+bytes([0x0c])+BASE[-1:]))
    return out

def write_corpus(outdir:Path) -> dict:
    outdir.mkdir(parents=True,exist_ok=True); cases=[]
    for name,change,data in corpus():
        p=outdir/(name+".bin"); p.write_bytes(data)
        cases.append({"name":name,"change":change,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"file":p.name})
    manifest={"scope":"HID report descriptor bytes only; not a full USB device/configuration descriptor","transport":"offline; no USB transmission","cases":cases}
    (outdir/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--out",type=Path,required=True); ns=ap.parse_args()
    m=write_corpus(ns.out); print(json.dumps({"cases":len(m["cases"]),"out":str(ns.out)},indent=2))
if __name__=="__main__": main()

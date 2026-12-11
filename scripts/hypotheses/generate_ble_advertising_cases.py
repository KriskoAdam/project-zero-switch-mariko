#!/usr/bin/env python3
"""Generate offline BLE advertising-data payloads (AD structures), never radio packets."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

# Legacy advertising data: Flags AD plus Complete Local Name AD.
BASE = bytes.fromhex("02 01 06 04 09 54 45 53")  # Flags; name 'TES'

def corpus() -> list[tuple[str,str,bytes]]:
    cases=[("valid_flags_and_name","baseline",BASE)]
    b=bytearray(BASE); b[0]=0x1f; cases.append(("declared_length_overrun","first AD length 2 -> 31, beyond remaining bytes",bytes(b)))
    b=bytearray(BASE); b[0]=0x01; cases.append(("flags_without_flags_value","first AD length 2 -> 1; type remains Flags but data absent",bytes(b)))
    b=bytearray(BASE); b[4]=0x00; cases.append(("reserved_ad_type","name AD type 0x09 -> 0x00",bytes(b)))
    cases.append(("truncated_name_value","last name value byte removed; declared length unchanged",BASE[:-1]))
    cases.append(("legacy_length_over_31","one 24-byte manufacturer-data AD structure appended; total exceeds legacy 31-byte limit",BASE+bytes([23,0xff])+bytes(22)))
    return cases

def write_corpus(outdir:Path)->dict:
    outdir.mkdir(parents=True,exist_ok=True); records=[]
    for name,change,data in corpus():
        p=outdir/(name+".bin"); p.write_bytes(data)
        records.append({"name":name,"change":change,"length":len(data),"sha256":hashlib.sha256(data).hexdigest(),"file":p.name})
    manifest={"scope":"BLE AD data bytes only, not Link Layer PDU, HCI packet, or radio transmission","transport":"offline; no BLE transmission","legacy_advertising_data_limit":31,"cases":records}
    (outdir/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n"); return manifest

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--out",type=Path,required=True); ns=ap.parse_args()
    m=write_corpus(ns.out); print(json.dumps({"cases":len(m["cases"]),"out":str(ns.out)},indent=2))
if __name__=="__main__": main()

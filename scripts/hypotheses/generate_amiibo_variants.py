#!/usr/bin/env python3
"""Offline, one-byte NTAG215 dump mutator. Does not authenticate or transmit tags."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

NTAG215_BYTES = 540

def parse_mutation(value: str) -> tuple[int, int]:
    try:
        left, right = value.split("=", 1)
        off, byte = int(left, 0), int(right, 0)
    except (ValueError, TypeError) as exc:
        raise argparse.ArgumentTypeError("expected OFFSET=BYTE, e.g. 0x20=0x41") from exc
    if not 0 <= off < NTAG215_BYTES or not 0 <= byte <= 0xff:
        raise argparse.ArgumentTypeError("offset must be 0..539 and byte 0..255")
    return off, byte

def generate(base: bytes, mutations: list[tuple[int,int]], output: Path) -> dict:
    if len(base) != NTAG215_BYTES:
        raise ValueError(f"expected exactly {NTAG215_BYTES} bytes, got {len(base)}")
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"kind":"offline_raw_ntag215_mutations", "input_length":len(base),
      "base_sha256":hashlib.sha256(base).hexdigest(),
      "authenticity":"NOT VERIFIED; byte mutation normally invalidates amiibo integrity/cryptographic checks",
      "offset_semantics":"raw dump byte offsets only; D5 code offsets 0x22d8/0x2f1c and NSO offset 0x5d980 are not tag offsets",
      "variants":[]}
    for i,(off,val) in enumerate(mutations,1):
        data=bytearray(base); old=data[off]; data[off]=val
        p=output/f"variant_{i:02d}_byte_{off:04x}_{val:02x}.bin"; p.write_bytes(data)
        manifest["variants"].append({"file":p.name,"raw_byte_offset":off,"old":old,"new":val,"sha256":hashlib.sha256(data).hexdigest()})
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

def main() -> None:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base",type=Path,required=True,help="locally held 540-byte dump; not copied into repository")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--mutate",type=parse_mutation,action="append",required=True,metavar="OFFSET=BYTE",help="one raw byte mutation; repeat for independent variants")
    ns=ap.parse_args()
    m=generate(ns.base.read_bytes(),ns.mutate,ns.out)
    print(json.dumps({"base_sha256":m["base_sha256"],"variants":len(m["variants"]),"out":str(ns.out)},indent=2))
if __name__=="__main__": main()

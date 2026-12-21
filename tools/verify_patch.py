#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "source-parts"
CHECKS = [
    ("MainMenu.cpp", 11, "0d97f3705ba010cc5977e3f6c6adad207d21b707d592bfb76c132e557959588c"),
    ("import_rsdkv4_s1_menu_assets.py", 2, "6a91316da39961eb611c86ee45fccc4a390f5e4fe0a42262921e63bae5a431b8"),
]
EXPECTED_HEADER = "0943f0c190696bd3270d5dfc6652547de9493e1f043e5018b442243c81efac1d"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> int:
    failed = False
    for prefix, count, expected in CHECKS:
        paths = [PARTS / f"{prefix}.part{i:02d}" for i in range(1, count + 1)]
        missing = [p.name for p in paths if not p.is_file()]
        if missing:
            print(f"FAIL {prefix}: missing {', '.join(missing)}")
            failed = True
            continue
        data = b"".join(p.read_bytes() for p in paths)
        actual = sha(data)
        ok = actual == expected
        print(f"{'PASS' if ok else 'FAIL'} {prefix}: {len(data)} bytes, sha256={actual}")
        failed |= not ok
    header = PARTS / "MainMenu.h"
    if not header.is_file():
        print("FAIL MainMenu.h: missing")
        failed = True
    else:
        actual = sha(header.read_bytes())
        ok = actual == EXPECTED_HEADER
        print(f"{'PASS' if ok else 'FAIL'} MainMenu.h: sha256={actual}")
        failed |= not ok
    if failed:
        print("Patch integrity verification failed.", file=sys.stderr)
        return 1
    print("All source fragments match the locally verified patch.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

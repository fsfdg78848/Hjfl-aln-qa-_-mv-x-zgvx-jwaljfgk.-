#!/usr/bin/env python3
from __future__ import annotations
import gzip
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "source-parts"
EXPECTED_CPP = "fc55c4fe0f1021bab04a4f38dfa02d7c869fa0aa3adc9cf2c4a69135714a362a"
EXPECTED_GZIP = "f8a2e2551f0e9298cb066aaab90a69bbee1d5011c054511802bee28c76c9bc08"
EXPECTED_HEADER = "cc1cc7971d69516af9c921810834b653c0ba5bc5528a6e2e3afcf7a6bb48971f"
EXPECTED_IMPORTER = "6a91316da39961eb611c86ee45fccc4a390f5e4fe0a42262921e63bae5a431b8"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def read_parts(prefix: str, count: int) -> bytes:
    paths = [PARTS / f"{prefix}.part{i:02d}" for i in range(1, count + 1)]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError("Missing source fragments: " + ", ".join(missing))
    return b"".join(p.read_bytes() for p in paths)

def main() -> int:
    archive = PARTS / "MainMenu_Phase2.cpp.gz"
    try:
        compressed = archive.read_bytes()
        cpp = gzip.decompress(compressed)
    except (OSError, gzip.BadGzipFile) as exc:
        print(f"FAIL MainMenu_Phase2.cpp.gz: {exc}")
        return 1
    gz_ok = sha(compressed) == EXPECTED_GZIP
    cpp_ok = sha(cpp) == EXPECTED_CPP
    print(f"{'PASS' if gz_ok else 'FAIL'} MainMenu_Phase2.cpp.gz: {len(compressed)} bytes, sha256={sha(compressed)}")
    print(f"{'PASS' if cpp_ok else 'FAIL'} reconstructed MainMenu.cpp: {len(cpp)} bytes, sha256={sha(cpp)}")
    failed = not (gz_ok and cpp_ok)

    header = PARTS / "MainMenu.h"
    if not header.is_file():
        print("FAIL MainMenu.h: missing")
        failed = True
    else:
        actual = sha(header.read_bytes())
        ok = actual == EXPECTED_HEADER
        print(f"{'PASS' if ok else 'FAIL'} MainMenu.h: sha256={actual}")
        failed |= not ok

    importer = read_parts("import_rsdkv4_s1_menu_assets.py", 2)
    actual = sha(importer)
    ok = actual == EXPECTED_IMPORTER
    print(f"{'PASS' if ok else 'FAIL'} asset importer: {len(importer)} bytes, sha256={actual}")
    failed |= not ok
    if failed:
        print("Phase 2 patch verification failed.", file=sys.stderr)
        return 1
    print("Phase 2 sources and asset importer verified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

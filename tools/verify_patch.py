#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "source-parts"
CPP_PART_HASHES = [
    "833fe23aafb14919576d5d15ef6cd00e4bfba089505700a28c45ea7e2db0d675",
    "99b69b27feb52760a0e9e72342cb841eeb30c0b5e9f0f43f49d939401932c35e",
    "c4ac0bdcf924131f387272dcfba6cb64cf7931ca5af8571d17ed3c174f835567",
    "ebe93781f8abc82067f5f2e850bb84491b8fbdccf2957e060d1b13d0fb9f2421",
    "aaeeb8f7762aee46d48eab64801df53004a8850b5dcf3e3140436a7322c5c923",
    "a1a39ea179156b2b3f6d0b81c4e9dab9a4eba25ea964996b1d560b3056e8cc74",
    "f364f1335598e6ca616baef0d7ac704092c7ef0f44361c9e5175613b6ff09dbf",
    "17ba83ba84a33fb590acce0218b23522dec58cc08d6bfe26473dc111fbd83da8",
    "a7f1d22ed89562d4284ee82fb70407426ed6bffad9a4088de4671a32f3d4ba60",
    "2cc5f46041cbbdd3cf849a5544143bfa1f9963d7583380edced7547d6e2beddf",
    "e5d28d00c83748f9f940634a3a447d82052d0029b4a1854168d5b0b0f30d1284",
]
EXPECTED_CPP = "0d97f3705ba010cc5977e3f6c6adad207d21b707d592bfb76c132e557959588c"
EXPECTED_IMPORTER = "6a91316da39961eb611c86ee45fccc4a390f5e4fe0a42262921e63bae5a431b8"
EXPECTED_HEADER = "0943f0c190696bd3270d5dfc6652547de9493e1f043e5018b442243c81efac1d"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def verify_parts(prefix: str, expected_hashes: list[str]) -> tuple[bytes, bool]:
    data_parts = []
    ok = True
    for i, expected in enumerate(expected_hashes, 1):
        path = PARTS / f"{prefix}.part{i:02d}"
        if not path.is_file():
            print(f"FAIL {path.name}: missing")
            ok = False
            continue
        part = path.read_bytes()
        actual = sha(part)
        match = actual == expected
        print(f"{'PASS' if match else 'FAIL'} {path.name}: {len(part)} bytes, sha256={actual}")
        ok &= match
        data_parts.append(part)
    return b"".join(data_parts), ok

def main() -> int:
    failed = False
    cpp, parts_ok = verify_parts("MainMenu.cpp", CPP_PART_HASHES)
    cpp_ok = sha(cpp) == EXPECTED_CPP
    print(f"{'PASS' if cpp_ok else 'FAIL'} MainMenu.cpp combined: {len(cpp)} bytes, sha256={sha(cpp)}")
    failed |= not (parts_ok and cpp_ok)

    importer_hashes = [
        "b7b3f3aef7dc84b6bf77bfcf3c908acc31c275e2b4b0e0305e10db49d8b250ab",
        "7cb6d2b99ce2e5d82c82c67a40f28c3f9d6f5a4fbb7b61d1e09f4fa7990b6a7b",
    ]
    importer, importer_parts_ok = verify_parts("import_rsdkv4_s1_menu_assets.py", importer_hashes)
    importer_ok = sha(importer) == EXPECTED_IMPORTER
    print(f"{'PASS' if importer_ok else 'FAIL'} importer combined: {len(importer)} bytes, sha256={sha(importer)}")
    failed |= not (importer_parts_ok and importer_ok)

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

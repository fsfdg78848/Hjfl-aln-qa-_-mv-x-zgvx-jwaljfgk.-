#!/usr/bin/env python3
"""Assemble and safely apply the RSDKv4 menu port source from this repository."""
from __future__ import annotations
import argparse
import hashlib
import shutil
import sys
from datetime import datetime
from pathlib import Path

EXPECTED_CPP = "0d97f3705ba010cc5977e3f6c6adad207d21b707d592bfb76c132e557959588c"
EXPECTED_HEADER = "0943f0c190696bd3270d5dfc6652547de9493e1f043e5018b442243c81efac1d"
EXPECTED_IMPORTER = "6a91316da39961eb611c86ee45fccc4a390f5e4fe0a42262921e63bae5a431b8"
BASE_CPP = "4f7c44ad56fc8c580029f598092d5e86dbc2ac5101233ab3adfb3db0bc4fce9e"
BASE_HEADER = "dabd16854daade1bf19b44f0e7846bd1170e5c9522d870982bbff75bcefb8741"

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def join_parts(folder: Path, prefix: str, count: int, expected_hash: str) -> bytes:
    parts = [folder / f"{prefix}.part{i:02d}" for i in range(1, count + 1)]
    missing = [p.name for p in parts if not p.is_file()]
    if missing:
        raise RuntimeError("Missing source parts: " + ", ".join(missing))
    data = b"".join(p.read_bytes() for p in parts)
    actual = digest(data)
    if actual != expected_hash:
        raise RuntimeError(
            f"{prefix} checksum mismatch: expected {expected_hash}, got {actual}. "
            "Do not apply this partial or altered source."
        )
    return data

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="S3AIR source root (contains Oxygen/)")
    parser.add_argument("--check-only", action="store_true", help="verify source and target without changing files")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parent.parent
    parts = repo / "source-parts"
    project = args.project.expanduser().resolve()
    cpp_data = join_parts(parts, "MainMenu.cpp", 11, EXPECTED_CPP)
    header_path = parts / "MainMenu.h"
    if not header_path.is_file() or digest(header_path.read_bytes()) != EXPECTED_HEADER:
        raise RuntimeError("MainMenu.h is missing or its SHA-256 does not match the verified patch.")
    header_data = header_path.read_bytes()
    importer_data = join_parts(parts, "import_rsdkv4_s1_menu_assets.py", 2, EXPECTED_IMPORTER)

    cpp_target = project / "Oxygen/sonic3air/source/sonic3air/menu/MainMenu.cpp"
    header_target = project / "Oxygen/sonic3air/source/sonic3air/menu/MainMenu.h"
    if not cpp_target.is_file() or not header_target.is_file():
        raise RuntimeError("This is not a complete S3AIR source tree: MainMenu.cpp/.h not found.")

    current_cpp = digest(cpp_target.read_bytes())
    current_header = digest(header_target.read_bytes())
    already_applied = current_cpp == EXPECTED_CPP and current_header == EXPECTED_HEADER
    if not already_applied and (current_cpp != BASE_CPP or current_header != BASE_HEADER):
        raise RuntimeError(
            "Target source version does not match the verified S3AIR base. "
            "No files were changed. Use the patch ZIP for its version-aware applier."
        )

    importer_target = repo / "tools/import_rsdkv4_s1_menu_assets.py"
    if args.check_only:
        print("Patch source SHA-256: OK")
        print("Asset importer SHA-256: OK")
        print("Target source:", "already patched" if already_applied else "matches expected base")
        print("No files changed.")
        return 0

    if already_applied:
        print("Menu source is already applied; leaving project files unchanged.")
    else:
        backup = project / (".rsdkv4_menu_backup" / datetime.now().strftime("%Y%m%d_%H%M%S"))
        backup.mkdir(parents=True, exist_ok=False)
        shutil.copy2(cpp_target, backup / "MainMenu.cpp")
        shutil.copy2(header_target, backup / "MainMenu.h")
        cpp_target.write_bytes(cpp_data)
        header_target.write_bytes(header_data)
        print("Applied menu source. Backup:", backup)

    importer_target.parent.mkdir(parents=True, exist_ok=True)
    importer_target.write_bytes(importer_data)
    print("Created asset importer:", importer_target)
    print("Next: python", importer_target, project, "<decrypted-Sonic1-data.zip> --check-only")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        raise SystemExit(2)

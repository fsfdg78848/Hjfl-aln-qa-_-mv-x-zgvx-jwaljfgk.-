#!/usr/bin/env python3
"""Verify and apply the Phase 2 RSDKv4 menu source to an S3AIR checkout."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import shutil
import sys
from datetime import datetime
from pathlib import Path

CPP_SHA256 = "fc55c4fe0f1021bab04a4f38dfa02d7c869fa0aa3adc9cf2c4a69135714a362a"
HEADER_SHA256 = "cc1cc7971d69516af9c921810834b653c0ba5bc5528a6e2e3afcf7a6bb48971f"
IMPORTER_SHA256 = "6a91316da39961eb611c86ee45fccc4a390f5e4fe0a42262921e63bae5a431b8"
BASE_CPP_SHA256 = "4f7c44ad56fc8c580029f598092d5e86dbc2ac5101233ab3adfb3db0bc4fce9e"
BASE_HEADER_SHA256 = "dabd16854daade1bf19b44f0e7846bd1170e5c9522d870982bbff75bcefb8741"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def read_parts(folder: Path, prefix: str, count: int, expected: str) -> bytes:
    files = [folder / f"{prefix}.part{i:02d}" for i in range(1, count + 1)]
    missing = [p.name for p in files if not p.is_file()]
    if missing:
        raise RuntimeError("Missing source part(s): " + ", ".join(missing))
    data = b"".join(p.read_bytes() for p in files)
    if sha(data) != expected:
        raise RuntimeError(f"{prefix} integrity check failed; expected {expected}, got {sha(data)}")
    return data

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="S3AIR project root containing Oxygen/")
    parser.add_argument("--check-only", action="store_true", help="verify without changing files")
    parser.add_argument("--force", action="store_true", help="allow source mismatch, but back up first")
    args = parser.parse_args()

    patch_root = Path(__file__).resolve().parent.parent
    parts = patch_root / "source-parts"
    try:
        compressed = (parts / "MainMenu_Phase2.cpp.gz").read_bytes()
        cpp = gzip.decompress(compressed)
    except (OSError, gzip.BadGzipFile) as exc:
        raise RuntimeError(f"Cannot read Phase 2 C++ source archive: {exc}") from exc
    if sha(cpp) != CPP_SHA256:
        raise RuntimeError(f"MainMenu.cpp SHA256 mismatch: {sha(cpp)}")

    header_path = parts / "MainMenu.h"
    if not header_path.is_file():
        raise RuntimeError("Missing source-parts/MainMenu.h")
    header = header_path.read_bytes()
    if sha(header) != HEADER_SHA256:
        raise RuntimeError(f"MainMenu.h SHA256 mismatch: {sha(header)}")
    importer = read_parts(parts, "import_rsdkv4_s1_menu_assets.py", 2, IMPORTER_SHA256)

    project = args.project.expanduser().resolve()
    if not (project / "Oxygen").is_dir():
        raise RuntimeError(f"Not an S3AIR project root (missing Oxygen/): {project}")
    files = {
        "Oxygen/sonic3air/source/sonic3air/menu/MainMenu.cpp": (cpp, BASE_CPP_SHA256, CPP_SHA256),
        "Oxygen/sonic3air/source/sonic3air/menu/MainMenu.h": (header, BASE_HEADER_SHA256, HEADER_SHA256),
    }
    states = {}
    for rel, (replacement, base_hash, patched_hash) in files.items():
        target = project / rel
        if not target.is_file():
            raise RuntimeError(f"Missing target file: {target}")
        current = sha(target.read_bytes())
        if current == patched_hash:
            state = "already-applied"
        elif current == base_hash:
            state = "ready"
        elif args.force:
            state = "forced"
        else:
            raise RuntimeError(f"Source mismatch: {target}\nCurrent SHA256: {current}\nExpected base: {base_hash}\nNo files changed.")
        states[rel] = state
        print(f"[{state}] {rel}")

    if all(state == "already-applied" for state in states.values()):
        print("Phase 2 is already applied.")
        return 0
    if args.check_only:
        print("Check passed. No files changed.")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = project / ".rsdkv4_menu_backup" / stamp
    backup.mkdir(parents=True, exist_ok=False)
    for rel in files:
        target = project / rel
        saved = backup / rel
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, saved)

    try:
        for rel, (replacement, _, _) in files.items():
            if states[rel] != "already-applied":
                (project / rel).write_bytes(replacement)
    except Exception:
        for rel in files:
            saved = backup / rel
            if saved.exists():
                shutil.copy2(saved, project / rel)
        raise

    importer_target = patch_root / "tools/import_rsdkv4_s1_menu_assets.py"
    importer_target.parent.mkdir(parents=True, exist_ok=True)
    importer_target.write_bytes(importer)
    print(f"Phase 2 applied. Backup: {backup}")
    print(f"Asset importer restored to: {importer_target}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        raise SystemExit(2)

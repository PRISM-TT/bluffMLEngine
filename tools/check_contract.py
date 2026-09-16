#!/usr/bin/env python3
"""Verify recorded vendored hashes for the Python starter contract."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    vendor = json.loads((ROOT / "src/bluff_agent/schemas/VENDOR.json").read_text())
    root_vendor = json.loads((ROOT / "src/bluff_agent/VENDOR.json").read_text())
    assert root_vendor["protocol_sha256"] == vendor["protocol_sha256"]
    assert digest(ROOT / "src/bluff_agent/protocol.py") == vendor["protocol_sha256"]
    for name, expected in vendor["schema_sha256"].items():
        assert digest(ROOT / "src/bluff_agent/schemas" / f"{name}.json") == expected, name
    print("Python contract hashes verified")


if __name__ == "__main__":
    main()

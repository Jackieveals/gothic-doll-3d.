#!/usr/bin/env python3
"""Rebuild model/Персонаж_12.blend from base64 parts in model/parts."""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "model" / "parts"
OUTPUT = ROOT / "model" / "Персонаж_12.blend"

files = sorted(PARTS.glob("Персонаж_12.blend.*.b64"))
if not files:
    raise SystemExit("No model parts found in model/parts")

encoded = "".join(p.read_text(encoding="ascii").strip() for p in files)
data = base64.b64decode(encoded, validate=True)
OUTPUT.write_bytes(data)
print(f"Rebuilt {OUTPUT} ({len(data):,} bytes)")

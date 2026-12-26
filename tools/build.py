#!/usr/bin/env python3
"""Resuelve las portadas de tools/albums.txt (Deezer, iTunes o Cover Art Archive) y genera albums.json."""
import json, sys
from pathlib import Path

from covers import find

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "albums.txt"
OUT = ROOT / "albums.json"

def main():
    old = {}
    if OUT.exists():
        old = {(a["artist"], a["album"]): a["cover"] for a in json.loads(OUT.read_text())}
    out = []
    for line in SRC.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"): continue
        artist, album = [p.strip() for p in line.split("|", 1)]
        cover = old.get((artist, album))
        if not cover:
            cover, _ = find(artist, album)
        if cover:
            out.append({"artist": artist, "album": album, "cover": cover})
            print(f"ok   {artist} - {album}")
        else:
            print(f"FALLO {artist} - {album}", file=sys.stderr)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"\n{len(out)} discos en {OUT.name}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Genera iconic.json (modo «Portadas icónicas») a partir de tools/iconic.txt.

Las portadas ya resueltas no se vuelven a buscar. Orden: la URL puesta a mano en iconic.txt
(tercera columna), iconic.json, albums.json y la búsqueda de covers.py. Con --sin-mb no se
consulta MusicBrainz; la variable MB_URL cambia el servidor.
"""
import json, re, sys
from pathlib import Path

from covers import caa, find

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "iconic.txt"
OUT = ROOT / "iconic.json"

def parse():
    sites, albums, site = [], {}, None
    for n, line in enumerate(SRC.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = [p.strip() for p in line.split("|")]
        m = re.match(r"\[(\w+)\]\s*(.+)", parts[0])
        if m and len(parts) >= 3:
            site = {"id": m[1], "name": m[2], "url": parts[1], "ranked": parts[2] == "ranking"}
            if len(parts) > 3: site["lang"] = parts[3]
            sites.append(site); pos = 0
            continue
        if site is None or len(parts) < 2: sys.exit(f"iconic.txt:{n}: línea no válida: {line}")
        pos += 1
        a = albums.setdefault((parts[0], parts[1]), {"artist": parts[0], "album": parts[1], "in": {}})
        a["in"][site["id"]] = pos
        if len(parts) > 2: a["cover"] = parts[2]
    return sites, list(albums.values())

def main():
    sites, albums = parse()
    known = {}
    for f in (ROOT / "albums.json", OUT):
        if f.exists():
            d = json.loads(f.read_text())
            known.update({(a["artist"], a["album"]): a["cover"] for a in (d["albums"] if isinstance(d, dict) else d)})
    out = []
    def save():
        OUT.write_text(json.dumps({"sites": sites, "albums": out}, ensure_ascii=False, indent=1) + "\n")
    missing = 0
    for a in albums:
        k = (a["artist"], a["album"])
        pinned = a.pop("cover", None)
        cover, how = known.get(k) if pinned in (None, "caa") else pinned, "ya"
        if not cover and pinned == "caa":
            cover, how = None if "--sin-mb" in sys.argv else caa(*k), "caa"
        elif not cover: cover, how = find(*k, mb="--sin-mb" not in sys.argv)
        if not cover:
            missing += 1
            print(f"FALLO {k[0]} - {k[1]}", file=sys.stderr, flush=True)
            continue
        out.append({"artist": k[0], "album": k[1], "cover": cover, "in": a["in"]})
        if how != "ya":
            save()  # por si se corta a medias
            print(f"{how:6} {k[0]} - {k[1]}", flush=True)
    save()
    print(f"\n{len(out)} portadas en {OUT.name}, {missing} sin resolver")

if __name__ == "__main__":
    main()

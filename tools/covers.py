"""Búsqueda de portadas para build.py y build_iconic.py: Deezer, iTunes y Cover Art Archive.

Solo se acepta un disco si coinciden artista y título (salvo coletillas como «Remastered» o
«Deluxe»): es mejor quedarse sin portada que poner la de otro disco.
"""
import json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

UA = "esmerilao-build/1.0 (https://github.com/volteret4/caratulas_difusas)"
MB = os.environ.get("MB_URL", "https://musicbrainz.org").rstrip("/")  # p. ej. un proxy propio

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(c for c in s if c.isalnum())

def get_json(url, pause):
    for intento in range(4):
        try:
            time.sleep(pause)
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=25) as r:
                d = json.load(r)
            if "error" not in d: return d
            err = d["error"]  # Deezer avisa así, con un 200, de que se ha pasado el cupo
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e
        except Exception as e:
            err = e
        print(f"  {err}; reintento en 15 s", file=sys.stderr)
        time.sleep(15)
    return None

def base(title):
    """Título sin «(Remastered)», «[Deluxe Edition]»… para comparar."""
    return norm(re.sub(r"\s*[(\[].*?[)\]]", "", title)) or norm(title)

def score(artist, album, xartist, xtitle):
    """0 = no es ese disco; cuanto más alto, más se parece a la edición original."""
    na, nb, xa, xb = norm(artist), base(album), norm(xartist), base(xtitle)
    if not xa or not (na in xa or xa in na): return 0
    if xb != nb and not re.fullmatch(re.escape(nb) + r"(the)?(\d*remaster(ed)?\d*|deluxe.*|expanded.*|.*edition|.*version)", xb): return 0
    s = 4 + (xa == na) + (xb == nb) + (norm(xtitle) == norm(album))
    return s - bool(re.search(r"deluxe|anniversary|expanded|edition|live|single", xtitle, re.I))

def pick(artist, album, found):
    """found: [(artista, título, portada)]; devuelve la portada del más parecido."""
    best = max(((score(artist, album, a, t), -i, c) for i, (a, t, c) in enumerate(found) if c), default=(0, 0, None))
    return best[2] if best[0] > 0 else None

def terms(artist, album):
    return f"{artist} {re.sub(r'[(].*?[)]', '', album)}".strip()

def deezer(artist, album):
    q = urllib.parse.urlencode({"q": terms(artist, album), "limit": 25})
    r = get_json(f"https://api.deezer.com/search/album?{q}", 0.3) or {}
    return pick(artist, album, [(x["artist"]["name"], x["title"], (x.get("cover_big") or "").replace("http:", "https:"))
                                for x in r.get("data", []) if x.get("record_type") != "single"])

def itunes(artist, album):
    for country in ("ES", "US"):
        q = urllib.parse.urlencode({"term": terms(artist, album), "entity": "album", "limit": 25, "country": country})
        r = get_json(f"https://itunes.apple.com/search?{q}", 3.2) or {}
        cover = pick(artist, album, [(x.get("artistName", ""), x.get("collectionName", ""), x.get("artworkUrl100"))
                                     for x in r.get("results", [])])
        if cover: return cover.replace("100x100bb", "600x600bb")
    return None

def caa(artist, album):
    q = urllib.parse.urlencode({"query": f'artist:"{artist}" AND releasegroup:"{album}"', "fmt": "json", "limit": 5})
    for rg in (get_json(f"{MB}/ws/2/release-group/?{q}", 1.2) or {}).get("release-groups", []):
        if base(rg["title"]) != base(album): continue
        art = get_json(f"https://coverartarchive.org/release-group/{rg['id']}", 0.5)
        front = next((i for i in (art or {}).get("images", []) if i.get("front")), None)
        if front: return re.sub(r"^http:", "https:", front["thumbnails"].get("500") or front["thumbnails"]["large"])
    return None

def find(artist, album, mb=True):
    """Devuelve (portada, origen) o (None, None)."""
    for how, f in [("deezer", deezer), ("itunes", itunes)] + ([("caa", caa)] if mb else []):
        cover = f(artist, album)
        if cover: return cover, how
    return None, None

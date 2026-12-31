#!/usr/bin/env python3
"""Sneller opstarten: onthoudt welke stukken van welke bestanden het menu nodig heeft, en leest die de volgende keer alvast (vroeg.sh).
voorlees.py lees      de stukken uit de lijst van de kaart halen, rustig aan
voorlees.py onthoud   (logboek.sh, 40 s na de start) de lijst maken, een keer per versie. Moet als root: anders zegt de kernel niets over andermans bestanden."""
import os
import sys

LIJST = os.environ.get("ZAKBOY_LEESLIJST", "/var/lib/zakboy/leeslijst")
HIER = os.path.dirname(os.path.realpath(__file__))
GAT, MAX = 8, 90 * 1024 * 1024        # kleine gaten lezen we mee: een keer groot lezen is sneller dan vaak klein


def lees():
    try:
        with open(LIJST, encoding="utf-8") as f:
            regels = f.read().splitlines()[1:]
    except (OSError, ValueError):
        return
    bak = bytearray(256 * 1024)          # steeds een klein stuk, en pas verder als dat er is: zo hoeft de rest van het opstarten bijna niet op ons te wachten
    for r in regels:
        try:
            pad, *stukken = r.split("\t")
            fd = os.open(pad, os.O_RDONLY)
            try:
                for s in stukken:
                    a, n = (int(x) for x in s.split("+"))
                    eind = a + n
                    while a < eind and (n := os.preadv(fd, [memoryview(bak)[:min(len(bak), eind - a)]], a)) > 0:
                        a += n
            finally:
                os.close(fd)
        except (OSError, ValueError):
            pass


def merk():
    """Andere versie van ZAKBOY of andere systeembestanden: dan een nieuwe lijst."""
    try:
        with open(os.path.join(HIER, "VERSIE"), encoding="utf-8") as f:
            return "1 " + f.read().strip()
    except OSError:
        return "1 ?"


def onthoud():
    import ctypes
    import mmap
    try:
        with open(LIJST, encoding="utf-8") as f:
            if f.readline().strip() == merk():
                return
    except (OSError, ValueError):
        pass
    # cage eerst, dan de schil: in die volgorde zijn ze nodig
    paden, wie = {}, {"cage": [], "zakboy.py": []}
    for p in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{p}/cmdline", "rb") as f:
                regel = f.read().decode(errors="replace").split("\0")
        except OSError:
            continue
        if os.path.basename(regel[0]) == "cage":
            wie["cage"].append(p)
        elif any(r.endswith("/zakboy.py") for r in regel):
            wie["zakboy.py"].append(p)
    if not wie["cage"] or not wie["zakboy.py"]:
        return print("voorlees: het menu draait niet")
    for p in wie["cage"] + wie["zakboy.py"]:
        with open(f"/proc/{p}/maps", encoding="utf-8", errors="replace") as f:
            for r in f:
                d = r.split(None, 5)
                if len(d) == 6 and d[5].startswith(("/usr/", "/opt/")):
                    paden[d[5].strip()] = 1
    import sysconfig
    for map_ in (HIER, sysconfig.get_path("stdlib"), "/usr/lib/python3/dist-packages/pygame", "/usr/lib/python3/dist-packages/numpy", "/usr/lib/python3/dist-packages/evdev"):
        for w, _, namen in os.walk(map_):
            for n in sorted(namen):
                p = os.path.join(w, n)
                if n.endswith((".pyc", ".so", ".ttf", ".npz", ".ogg", ".zip")) and not os.path.islink(p):
                    paden[p] = 1
    # het openen van het scherm wacht het langst op de kaart: die bestanden voorop
    paden = sorted(paden, key=lambda p: 0 if "/libgallium" in p else 1 if "/libLLVM" in p else 2)
    c = ctypes.CDLL(None, use_errno=True)
    c.mmap.restype = ctypes.c_void_p
    c.mmap.argtypes = (ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long)
    c.munmap.argtypes = (ctypes.c_void_p, ctypes.c_size_t)
    c.mincore.argtypes = (ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p)
    P, uit, totaal = mmap.PAGESIZE, [merk()], 0
    for pad in paden:
        try:
            fd = os.open(pad, os.O_RDONLY)
        except OSError:
            continue
        maat = os.fstat(fd).st_size
        m = c.mmap(None, maat, mmap.PROT_READ, mmap.MAP_SHARED, fd, 0) if maat else None
        os.close(fd)
        if m in (None, ctypes.c_void_p(-1).value):
            continue
        n = (maat + P - 1) // P
        vol = ctypes.create_string_buffer(n)
        goed = c.mincore(m, maat, vol) == 0
        c.munmap(m, maat)
        stukken = ranges(vol.raw[:n]) if goed else []
        if stukken and "\t" not in pad and "\n" not in pad:
            totaal += sum(b for _, b in stukken) * P
            if totaal > MAX:
                totaal -= sum(b for _, b in stukken) * P
                continue
            uit.append("\t".join([pad] + [f"{a * P}+{b * P}" for a, b in stukken]))
    os.makedirs(os.path.dirname(LIJST), exist_ok=True)
    with open(LIJST + ".nieuw", "w", encoding="utf-8") as f:
        f.write("\n".join(uit) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(LIJST + ".nieuw", LIJST)
    print(f"voorlees: {len(uit) - 1} bestanden, {totaal / 1e6:.0f} MB")


def ranges(vol):
    """[(eerste blokje, hoeveel), ...] van wat er in het geheugen staat; gaten tot en met GAT tellen mee."""
    uit, i, n = [], 0, len(vol)
    vol = bytes(b & 1 for b in vol)
    while (i := vol.find(1, i)) >= 0:
        j = vol.find(0, i)
        j = n if j < 0 else j
        if uit and i - (uit[-1][0] + uit[-1][1]) <= GAT:
            uit[-1] = (uit[-1][0], j - uit[-1][0])
        else:
            uit.append((i, j - i))
        i = j
        if i >= n:
            break
    return uit


if __name__ == "__main__":
    onthoud() if sys.argv[1:] == ["onthoud"] else lees()

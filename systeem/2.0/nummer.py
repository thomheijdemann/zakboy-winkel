"""Wat er in een muziekbestand staat: titel, wie het maakte, hoe lang het duurt en het plaatje van de hoes. Zonder extra bibliotheken.

    info(pad) -> dict(titel, wie, duur: seconden of 0, plaat: bestand of None)      nooit een fout; wat ontbreekt blijft leeg
Alleen lezen, en van een groot bestand alleen het begin en het eind.
"""
import hashlib
import os
import re
import struct

HOEZEN = os.path.join(os.environ.get("ZAKBOY_CACHE") or os.path.expanduser("~/.cache/zakboy"), "muziek")
MAX_PLAAT = 3 * 1024 * 1024
MAX_PUNTEN = 1600 * 1600                     # een heel grote foto uitpakken kost te veel geheugen


def _heel(b):
    """ID3 schrijft een getal met zeven bits per byte."""
    return b[0] << 21 | b[1] << 14 | b[2] << 7 | b[3]


def _woord(b):
    """Tekst uit een ID3-vak: de eerste byte zegt welk schrift."""
    if not b:
        return ""
    t = b[1:].decode({0: "latin-1", 1: "utf-16", 2: "utf-16-be", 3: "utf-8"}.get(b[0], "latin-1"), "ignore")
    return " ".join(re.sub(r"[\x00-\x1f]", " ", t).split())[:120]


def _maat(p):
    """(breed, hoog) van een jpg of png, zonder hem uit te pakken."""
    if p[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", p[16:24])
    i = 2
    while p[:2] == b"\xff\xd8" and i + 9 < len(p) and p[i] == 0xFF:
        if p[i + 1] in (0xC0, 0xC1, 0xC2):
            h, b = struct.unpack(">HH", p[i + 5:i + 9])
            return b, h
        i += 2 + struct.unpack(">H", p[i + 2:i + 4])[0]
    return None


def _bewaar(p):
    maat = _maat(p) if 100 < len(p) <= MAX_PLAAT else None
    if not maat or not 0 < maat[0] * maat[1] <= MAX_PUNTEN:
        return None
    doel = os.path.join(HOEZEN, hashlib.sha1(p).hexdigest()[:20] + (".png" if p[0] == 0x89 else ".jpg"))
    if not os.path.exists(doel):
        os.makedirs(HOEZEN, exist_ok=True)
        namen = sorted((os.path.join(HOEZEN, n) for n in os.listdir(HOEZEN)), key=os.path.getmtime)
        for n in namen[:max(0, len(namen) - 80)]:
            os.remove(n)
        with open(doel + ".nieuw", "wb") as f:
            f.write(p)
        os.replace(doel + ".nieuw", doel)
    return doel


def _id3(f, uit):
    """Geeft hoeveel bytes het label groot is."""
    kop = f.read(10)
    if len(kop) < 10 or kop[:3] != b"ID3":
        return 0
    versie, vlag, groot = kop[3], kop[5], _heel(kop[6:])
    ruw = f.read(min(groot, MAX_PLAAT + 65536))
    if vlag & 0x80 and versie < 4:
        ruw = ruw.replace(b"\xff\x00", b"\xff")
    i, naam_lang, kop_lang = 0, 3 if versie == 2 else 4, 6 if versie == 2 else 10
    if vlag & 0x40 and versie > 2 and len(ruw) > 4:
        i = _heel(ruw[:4]) if versie == 4 else struct.unpack(">I", ruw[:4])[0] + 4
    while i + kop_lang < len(ruw) and ruw[i] != 0:
        naam = ruw[i:i + naam_lang].decode("latin-1")
        n = int.from_bytes(ruw[i + 3:i + 6], "big") if versie == 2 else _heel(ruw[i + 4:i + 8]) if versie == 4 else int.from_bytes(ruw[i + 4:i + 8], "big")
        vlaggen = ruw[i + 9] if versie > 2 else 0
        vak = ruw[i + kop_lang:i + kop_lang + n]
        i += kop_lang + n
        if n <= 0:
            break
        if versie == 4 and vlaggen & 1:      # eerst vier bytes met de echte lengte
            vak = vak[4:]
        if versie == 4 and vlaggen & 2:
            vak = vak.replace(b"\xff\x00", b"\xff")
        if naam in ("TIT2", "TT2"):
            uit["titel"] = _woord(vak)
        elif naam in ("TPE1", "TP1"):
            uit["wie"] = _woord(vak)
        elif naam in ("APIC", "PIC") and not uit["plaat"]:
            p = max(vak.find(b"\xff\xd8\xff"), vak.find(b"\x89PNG\r\n"))      # wat ervoor staat (soort, omschrijving) is niet nodig
            if p >= 0:
                uit["plaat"] = _bewaar(vak[p:])
    return groot + 10


KBIT = {(3, 1): (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320), (2, 1): (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}
HERTZ = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def _mp3(f, uit, grootte):
    begin = _id3(f, uit)
    f.seek(begin)
    b = f.read(65536)
    for i in range(len(b) - 4):
        if b[i] != 0xFF or b[i + 1] & 0xE0 != 0xE0:
            continue
        v, laag, bit, hz = b[i + 1] >> 3 & 3, b[i + 1] >> 1 & 3, b[i + 2] >> 4, b[i + 2] >> 2 & 3
        if v == 1 or laag != 1 or bit in (0, 15) or hz == 3:
            continue
        kbit, hertz = KBIT[(3 if v == 3 else 2, 1)][bit], HERTZ[v][hz]
        per = 1152 if v == 3 else 576
        lang = per // 8 * kbit * 1000 // hertz + (b[i + 2] >> 1 & 1)
        if i + lang + 1 < len(b) and (b[i + lang] != 0xFF or b[i + lang + 1] & 0xE0 != 0xE0):
            continue                         # toeval: er volgt geen tweede blok
        mono = b[i + 3] >> 6 == 3
        x = i + 4 + ((17 if mono else 32) if v == 3 else (9 if mono else 17))
        if b[x:x + 4] in (b"Xing", b"Info") and b[x + 7] & 1:
            uit["duur"] = int.from_bytes(b[x + 8:x + 12], "big") * per / hertz
        elif b[i + 36:i + 40] == b"VBRI":
            uit["duur"] = int.from_bytes(b[i + 50:i + 54], "big") * per / hertz
        else:
            uit["duur"] = (grootte - begin - i) * 8 / (kbit * 1000)
        return


def _opmerkingen(b, uit):
    """Vorbis-opmerkingen: TITLE=..., ARTIST=..."""
    n = struct.unpack("<I", b[:4])[0]
    i = 4 + n
    aantal = struct.unpack("<I", b[i:i + 4])[0]
    i += 4
    for _ in range(min(aantal, 200)):
        n = struct.unpack("<I", b[i:i + 4])[0]
        naam, _, t = b[i + 4:i + 4 + min(n, 600)].decode("utf-8", "ignore").partition("=")
        i += 4 + n
        vak = {"title": "titel", "artist": "wie"}.get(naam.lower())
        if vak:
            uit[vak] = " ".join(t.split())[:120]


def _ogg(f, uit, grootte):
    b = f.read(65536)
    i = b.find(b"\x01vorbis")
    hz = struct.unpack("<I", b[i + 12:i + 16])[0] if i >= 0 else 48000 if b"OpusHead" in b else 0
    j, extra = b.find(b"\x03vorbis"), 7
    if j < 0:
        j, extra = b.find(b"OpusTags"), 8
    f.seek(max(0, grootte - 65536))
    e = f.read()
    k = e.rfind(b"OggS")
    if k >= 0 and hz:
        uit["duur"] = max(0, struct.unpack("<q", e[k + 6:k + 14])[0]) / hz
    if j >= 0:
        _opmerkingen(b[j + extra:], uit)


def _flac(f, uit, _):
    if f.read(4) != b"fLaC":
        return
    laatste = False
    while not laatste:
        kop = f.read(4)
        if len(kop) < 4:
            return
        laatste, soort, n = kop[0] >> 7, kop[0] & 127, int.from_bytes(kop[1:], "big")
        if soort in (0, 4, 6) and n <= MAX_PLAAT + 65536:
            b = f.read(n)
            if soort == 0:
                hz, aantal = int.from_bytes(b[10:13], "big") >> 4, int.from_bytes(b[13:18], "big") & (1 << 36) - 1
                uit["duur"] = aantal / hz if hz else 0
            elif soort == 4:
                _opmerkingen(b, uit)
            elif not uit["plaat"]:
                p = max(b.find(b"\xff\xd8\xff"), b.find(b"\x89PNG\r\n"))
                uit["plaat"] = _bewaar(b[p:]) if p >= 0 else None
        else:
            f.seek(n, 1)


def _wav(f, uit, grootte):
    f.read(12)
    per = 0
    while len(kop := f.read(8)) == 8:
        n = struct.unpack("<I", kop[4:])[0]
        if kop[:4] == b"fmt ":
            b = f.read(n)
            per = struct.unpack("<I", b[8:12])[0]
        elif kop[:4] == b"data":
            uit["duur"] = min(n, grootte) / per if per else 0
            return
        else:
            f.seek(n + (n & 1), 1)


def info(pad):
    uit = dict(titel="", wie="", duur=0, plaat=None)
    lezer = {".mp3": _mp3, ".ogg": _ogg, ".flac": _flac, ".wav": _wav}.get(os.path.splitext(pad)[1].lower())
    try:
        with open(pad, "rb") as f:
            lezer(f, uit, os.path.getsize(pad))
    except (OSError, ValueError, IndexError, KeyError, TypeError, struct.error) as fout:
        print("nummer:", os.path.basename(pad), repr(fout), flush=True)
    if not 0 < uit["duur"] < 24 * 3600:
        uit["duur"] = 0
    uit["titel"] = uit["titel"] or os.path.splitext(os.path.basename(pad))[0].replace("_", " ")
    return uit

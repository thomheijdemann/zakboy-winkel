"""Een spelcomputer als app: lijst met spellen, spelen in RetroArch, verder waar je was. Gebruikt door ps1/main.py en md/main.py."""
import os
import re
import shutil

import vlak
from vlak import DATA, HIER, THUIS, Venster, bewaar, lees_stand

OPGESLAGEN = os.path.join(DATA, "opgeslagen")


def spellen(map_, exts):
    """[(naam, pad)] van alles wat te spelen is. Bij een .cue hoort een .bin: die laten we dan weg. Net zo voor de schijven in een .m3u."""
    uit, weg = [], set()
    for m, mappen, namen in os.walk(map_):
        mappen[:] = sorted(x for x in mappen if not x.startswith("."))
        for n in namen:
            if n.lower().endswith((".cue", ".m3u")) and not n.startswith("."):
                try:
                    with open(os.path.join(m, n), encoding="utf-8", errors="replace") as f:
                        t = f.read(20000)
                except OSError:
                    continue
                noem = re.findall(r'FILE\s+"([^"]+)"', t, re.I) if n.lower().endswith(".cue") else [r.strip() for r in t.splitlines() if r.strip() and r[0] != "#"]
                weg.update(os.path.normcase(os.path.join(m, x)) for x in noem)
        for n in namen:
            if n.lower().endswith(exts) and not n.startswith("."):
                uit.append(os.path.join(m, n))
    uit = [p for p in uit if os.path.normcase(p) not in weg]
    naam = lambda p: re.sub(r"\s*[\(\[].*?[\)\]]", "", os.path.splitext(os.path.basename(p))[0]).replace("_", " ").strip() or os.path.basename(p)
    return sorted(((naam(p), p) for p in uit), key=lambda x: x[0].lower())


def autostand(pad, core_naam):
    """Hier bewaart RetroArch waar je was toen je op home drukte."""
    return os.path.join(OPGESLAGEN, core_naam, os.path.splitext(os.path.basename(pad))[0] + ".state.auto")


def main(id_, titel, core, core_naam, exts, opties, keuzes, knoppen, uitleg):
    """core_naam: zo noemt RetroArch de map met opgeslagen spellen. opties: vaste kern-opties. 
    keuzes (scherm onder X): {naam: (tekst, (woord uit, woord aan), {kern-opties uit}, {kern-opties aan}, {retroarch uit}, {retroarch aan})}."""
    map_ = os.path.join(DATA, "spellen", id_)
    os.makedirs(map_, exist_ok=True)
    os.makedirs(OPGESLAGEN, exist_ok=True)
    stand_pad = os.path.join(THUIS, id_ + "-app.json")
    stand = lees_stand(stand_pad, {k: False for k in keuzes} | {"laatst": ""})
    v, melding = Venster(titel), vlak.MELDING
    rijen = spellen(map_, exts)
    kies = next((i for i, r in enumerate(rijen) if r[1] == stand["laatst"]), 0)
    nieuw = True

    def speel(pad, verder):
        alle, ra = dict(opties), {}
        for k, (_, _, uit, aan, ra_uit, ra_aan) in keuzes.items():
            alle.update(aan if stand[k] else uit)
            ra.update(ra_aan if stand[k] else ra_uit)
        optiepad, extra = os.path.join(THUIS, id_ + "-opties.cfg"), os.path.join(THUIS, id_ + "-app.cfg")
        bewaar(optiepad, "".join(f'{a} = "{b}"\n' for a, b in alle.items()))
        bewaar(extra, f'core_options_path = "{optiepad}"\nglobal_core_options = "true"\nsystem_directory = "{map_}"\nlibretro_directory = "{HIER}/{id_}"\n'
                      f'video_threaded = "true"\nsavestate_auto_save = "true"\nsavestate_auto_load = "{"true" if verder else "false"}"\n'
                      + "".join(f'{a} = "{b}"\n' for a, b in ra.items()))
        stand["laatst"] = pad
        bewaar(stand_pad, stand)
        vlak.speel(v, [shutil.which("retroarch") or "retroarch", "--config", os.path.join(THUIS, "retroarch.cfg"), "--appendconfig", extra,
                       "-L", os.path.join(HIER, id_, core), pad, "--verbose"], os.path.join(THUIS, id_ + ".log"))

    def kies_scherm():
        namen, i, nieuw = list(keuzes), 0, True
        while v.open:
            for k in v.knoppen():
                nieuw = True
                if k in ("b", "x"):
                    return
                if k in ("op", "neer"):
                    i = (i + (1 if k == "neer" else -1)) % len(namen)
                elif k in ("a", "links", "rechts"):
                    stand[namen[i]] = not stand[namen[i]]
                    bewaar(stand_pad, stand)
            if nieuw:
                nieuw = False
                v.begin("Keuzes")
                v.lijst([(keuzes[n][0], keuzes[n][1][stand[n]]) for n in namen], i)
                v.hulp([("a", "Anders"), ("b", "Terug")])
                v.toon()

    vraag = None
    while v.open:
        for k in v.knoppen():
            nieuw, melding = True, "" if k else melding
            if vraag is not None:                       # verder of opnieuw?
                if k in ("op", "neer"):
                    vraag = 1 - vraag
                elif k in ("a", "start"):
                    w, vraag = vraag, None
                    speel(rijen[kies][1], w == 0)
                elif k == "b":
                    vraag = None
            elif k == "b":
                v.open = False
            elif k in ("op", "neer") and rijen:
                kies = (kies + (1 if k == "neer" else -1)) % len(rijen)
            elif k in ("links", "l", "rechts", "r") and rijen:
                kies = max(0, min(len(rijen) - 1, kies + (6 if k in ("rechts", "r") else -6)))
            elif k in ("a", "start") and rijen:
                if os.path.exists(autostand(rijen[kies][1], core_naam)):
                    vraag = 0
                else:
                    speel(rijen[kies][1], False)
            elif k == "y":
                v.knoppen_scherm(knoppen)
            elif k == "x" and keuzes:
                kies_scherm()
            elif k == "a" and not rijen:
                rijen = spellen(map_, exts)
        if nieuw and v.open:
            nieuw = False
            if vraag is not None:
                v.begin(rijen[kies][0])
                v.lap("Je was hier al bezig.", 24, 110, 592, 24)
                v.lijst([("Verder waar je was", ""), ("Opnieuw beginnen", "")], vraag, y=170, hoog=56)
                v.hulp([("a", "Kies"), ("b", "Terug")])
            elif not rijen:
                v.begin("Nog geen spellen")
                v.lap(uitleg, 24, 112, 592, 24)
                v.hulp([("a", "Kijk opnieuw"), ("y", "Knoppen"), ("b", "Terug")])
            else:
                v.begin(f"{len(rijen)} spel" + ("" if len(rijen) == 1 else "len"))
                v.lijst([(n, "Verder" if os.path.exists(autostand(p, core_naam)) else "") for n, p in rijen], kies, zie=5 if melding else 6)
                if melding:
                    v.lap(melding, 24, 352, 592, 20, hooguit=3)
                v.hulp([("a", "Speel"), ("y", "Knoppen")] + ([("x", "Keuzes")] if keuzes else []) + [("b", "Terug")])
            v.toon()


__all__ = ["main", "spellen", "autostand", "vlak"]

"""Doom: de PrBoom-motor (libretro, GPL-2.0) met Freedoom (BSD), de vrije Doom-levels. Draait in RetroArch.
Heb je zelf DOOM.WAD of DOOM2.WAD gekocht? Zet hem in ZAKBOY > doom, dan staat hij er ook in.
"""
import os
import signal
import subprocess
import sys
import time
import zipfile

from app import App, WIT, GRIJS

HIER = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.join(HIER, "doom")                  # uit prboom.tgz: core + prboom.wad
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
EIGEN = os.path.join(DATA, "doom")
THUIS = os.path.expanduser("~/.config/zakboy")
ROOD, DONKER = (178, 34, 34), (60, 18, 18)
FREEDOOM = [("Freedoom: Phase 1", "freedoom1.wad"), ("Freedoom: Phase 2", "freedoom2.wad")]
KNOPPEN = ["Pijltjes  lopen en draaien", "X  schieten", "A  deur open / gebruiken", "Y  vasthouden = rennen",
           "L / R  opzij stappen", "Start  menu (opslaan, laden)", "Select + Start  terug naar ZAKBOY"]
kind = None


def stop_netjes(*_):
    if kind and kind.poll() is None:
        kind.terminate()
        try:
            kind.wait(8)
        except subprocess.TimeoutExpired:
            kind.kill()
    sys.exit(0)


def uitpakken():
    """De eerste keer: freedoom1.wad en freedoom2.wad uit de zip halen (alleen die twee, op een vaste naam)."""
    zips = [n for n in os.listdir(HIER) if n.startswith("freedoom") and n.endswith(".zip")]
    if all(os.path.exists(os.path.join(MOTOR, w)) for _, w in FREEDOOM) or not zips:
        return
    with zipfile.ZipFile(os.path.join(HIER, zips[0])) as z:
        for info in z.infolist():
            naam = os.path.basename(info.filename).lower()
            if naam in [w for _, w in FREEDOOM]:
                with z.open(info) as van, open(os.path.join(MOTOR, naam + ".nieuw"), "wb") as naar:
                    while stuk := van.read(1 << 16):
                        naar.write(stuk)
                os.replace(os.path.join(MOTOR, naam + ".nieuw"), os.path.join(MOTOR, naam))
    os.remove(os.path.join(HIER, zips[0]))         # scheelt 24 MB op de kaart


def lijst():
    uit = [(t, os.path.join(MOTOR, w)) for t, w in FREEDOOM if os.path.exists(os.path.join(MOTOR, w))]
    try:
        for n in sorted(os.listdir(EIGEN)):
            if n.lower().endswith(".wad") and not n.startswith("."):
                uit.append((os.path.splitext(n)[0].upper(), os.path.join(EIGEN, n)))
    except OSError:
        pass
    return uit


def speel(wad):
    global kind
    extra = os.path.join(THUIS, "doom.cfg")
    with open(extra, "w", encoding="utf-8") as f:
        f.write(f'system_directory = "{MOTOR}"\nsavefile_directory = "{os.path.join(DATA, "opgeslagen", "doom")}"\n')
    os.makedirs(os.path.join(DATA, "opgeslagen", "doom"), exist_ok=True)
    opdracht = ["retroarch", "--config", os.path.join(THUIS, "retroarch.cfg"), "--appendconfig", extra,
                "-L", os.path.join(MOTOR, "prboom_libretro.so"), wad]
    print("doom:", " ".join(opdracht), flush=True)
    log = os.path.join(EIGEN, "log.txt")             # op ZAKBOY: ook op de pc te lezen
    begin = time.monotonic()
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        f.write("doom: " + " ".join(opdracht) + "\n")
        f.flush()
        kind = subprocess.Popen(opdracht + ["--verbose"], stdout=f, stderr=subprocess.STDOUT)
        code = kind.wait()
    if code == 0 and time.monotonic() - begin > 6:
        return ""
    return waarom(log, code)


def waarom(log, code):
    """De echte reden uit het logje halen, kort genoeg voor het scherm."""
    try:
        regels = open(log, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        regels = []
    fout = [r for r in regels if ("ERROR" in r or "rror" in r or "failed" in r.lower()) and "FindFileInDir" not in r]
    tekst = (fout[-1] if fout else regels[-1] if regels else "").replace("[ERROR]", "").replace("[libretro ERROR]", "").strip()
    print("doom stopte:", code, tekst, flush=True)
    return f"Doom stopte (code {code}). {tekst}"[:150]


def main():
    signal.signal(signal.SIGTERM, stop_netjes)
    os.makedirs(EIGEN, exist_ok=True)
    a, kies, melding = App(15), 0, ""
    a.balk("Doom", ROOD)
    a.doek.tekst("Doom klaarmaken...", 10, 40, 12, WIT)
    a.doek.tekst("De eerste keer duurt dit even.", 10, 60, 10, GRIJS)
    a.toon()
    try:
        uitpakken()
    except (OSError, zipfile.BadZipFile) as fout:
        melding = f"Uitpakken lukt niet: {fout}"
    rijen = lijst()
    if not os.path.exists(os.path.join(MOTOR, "prboom_libretro.so")):
        melding = "De Doom-motor ontbreekt. Gooi Doom weg en haal hem opnieuw."
    while a.open:
        for k in a.knoppen():
            if k == "b":
                a.stop()
            elif k in ("op", "neer") and rijen:
                kies = (kies + (1 if k == "neer" else -1)) % len(rijen)
            elif k in ("a", "start") and rijen:
                import pygame
                pygame.display.quit()           # scherm vrijgeven voor RetroArch
                try:
                    melding = speel(rijen[kies][1])
                except OSError as fout:
                    melding = f"RetroArch start niet: {fout}"
                a = App(15)
                rijen = lijst()
        d = a.doek
        a.balk("Doom", ROOD, "A = spelen   B = terug")
        if not rijen:
            for i, r in enumerate(d.regels(melding or "Geen levels gevonden.", 11, 300)[:6] if hasattr(d, "regels") else [melding]):
                d.tekst(r, 10, 40 + i * 16, 11, WIT)
        for i, (t, _) in enumerate(rijen[:5]):
            y = 32 + i * 22
            if i == kies:
                d.blok(4, y - 2, 312, 20, DONKER)
            d.tekst(t[:36], 12, y, 12, WIT, i == kies)
        y = 32 + min(len(rijen), 5) * 22 + 6
        if melding and rijen:
            for r in d.regels(melding, 10, 300)[:4] if hasattr(d, "regels") else [melding]:
                d.tekst(r, 10, y, 10, (255, 120, 110))
                y += 13
            y += 2
        for r in KNOPPEN:
            if y > 210:
                break
            d.tekst(r, 12, y, 9, GRIJS)
            y += 12
        a.toon()


if __name__ == "__main__":
    main()

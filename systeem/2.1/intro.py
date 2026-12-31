#!/usr/bin/env python3
"""De intro: speelt meteen na het aanzetten, terwijl de schil (zakboy.py) ernaast al laadt. Een keer per keer aanzetten.

intro.zip = de beelden (jpg, 30 per seconde), intro.ogg = het geluid; gemaakt met bouw/intro/. Een knop slaat hem over.
Aan het eind blijft het laatste beeld staan tot de schil zijn venster erover zet en ons stopt. Gaat hier iets mis, dan merk je er niets van.
KLAAR (een bestandje) = de schil mag erover."""
import io
import json
import os
import subprocess
import sys
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
KLAAR = sys.argv[1] if len(sys.argv) > 1 else ""
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
sys.modules["numpy"] = None                  # pygame laadt numpy anders mee: dat kost tijd en we gebruiken het niet
import pygame      # noqa: E402

TEMPO = 30


def instellingen():
    try:
        with open(os.path.expanduser("~/.config/zakboy/instellingen.json"), encoding="utf-8") as f:
            i = json.load(f)
        return bool(i.get("intro", True)), max(0, min(100, int(i.get("volume", 70))))
    except (OSError, ValueError, AttributeError, TypeError):
        return True, 70


def speel():
    aan, hard = instellingen()
    if not aan:
        return
    try:
        subprocess.Popen(["amixer", "-q", "-M", "sset", "PCM", f"{hard}%"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass
    pygame.display.init()
    scherm = pygame.display.set_mode((640, 480) if "--proef" in sys.argv else (0, 0), 0 if "--proef" in sys.argv else pygame.FULLSCREEN)
    pygame.mouse.set_visible(False)
    b, h = scherm.get_size()
    f = min(b / 640, h / 480)
    maat = round(640 * f), round(480 * f)
    plek = (b - maat[0]) // 2, (h - maat[1]) // 2
    from knoppen import Knoppen
    knoppen = Knoppen()
    beelden = zipfile.ZipFile(os.path.join(HIER, "intro.zip"))
    namen = sorted(beelden.namelist())
    try:
        pygame.mixer.init(44100, buffer=1024)
        pygame.mixer.music.load(os.path.join(HIER, "intro.ogg"))
        pygame.mixer.music.play()
    except pygame.error as fout:
        print("intro zonder geluid:", fout, flush=True)
    print(f"start: {time.monotonic():5.1f} s intro begint", flush=True)
    begin, vorig, getekend = time.monotonic(), -1, 0
    while True:
        i = min(len(namen) - 1, int((time.monotonic() - begin) * TEMPO))       # te traag? dan slaat hij beelden over en blijft gelijk met het geluid
        if i != vorig:
            s = pygame.image.load(io.BytesIO(beelden.read(namen[i])), "x.jpg")
            if s.get_size() != maat:
                s = pygame.transform.smoothscale(s, maat)
            scherm.blit(s, plek)
            pygame.display.flip()
            vorig, getekend = i, getekend + 1
        else:
            time.sleep(0.004)
        pygame.event.pump()
        if i == len(namen) - 1 or knoppen.lees():
            break
    print(f"intro: {getekend} van {len(namen)} beelden", flush=True)
    if i < len(namen) - 1 and pygame.mixer.get_init():
        pygame.mixer.music.fadeout(150)
        time.sleep(0.15)


def meld():
    if KLAAR:
        with open(KLAAR, "w") as f:
            f.write("klaar")


if __name__ == "__main__":
    try:
        speel()
    except Exception as fout:                # een intro mag het opstarten nooit tegenhouden
        print("intro:", repr(fout), flush=True)
        meld()
        sys.exit(0)
    meld()
    eind = time.monotonic() + 40             # de schil stopt ons; anders gaan we vanzelf weg
    while time.monotonic() < eind and "--proef" not in sys.argv:
        pygame.event.pump()
        time.sleep(0.05)

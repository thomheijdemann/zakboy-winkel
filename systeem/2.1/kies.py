#!/usr/bin/env python3
"""Je koos voor de vorige versie van ZAKBOY OS. Die kent de weg terug niet, dus vraagt start.sh het hier bij elke keer aanzetten.

    python3 kies.py 1.5        stopt met code 10 = naar de nieuwe versie. Elke andere code (ook bij een fout) = blijf bij de vorige.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
TELLEN = 7
NAAR_NIEUW = 10


def versie():
    try:
        with open(os.path.join(HIER, "VERSIE"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return "de nieuwe"


def teken(s, oud, nieuw, nog):
    import pygame
    from themas import gekozen
    menu, fel = gekozen()
    wit = (250, 250, 250)
    s.fill(menu)

    def t(tekst, x, y, maat, kleur=wit, vet=True):
        p = pygame.font.Font(os.path.join(HIER, "Lexend-Bold.ttf" if vet else "Lexend-Regular.ttf"), maat).render(tekst, True, kleur)
        s.blit(p, (x, y))
    t(f"Je gebruikt ZAKBOY OS {oud}", 24, 60, 34)
    t(f"Wil je weer naar {nieuw}?", 24, 116, 26, vet=False)
    for i, (knop, woord, vlak, op) in enumerate((("A", f"Ja, naar {nieuw}", fel, (14, 14, 16)), ("B", f"Nee, blijf bij {oud}", wit, menu))):
        y = 210 + i * 84
        s.fill(vlak, (24, y, 592, 68))
        s.fill(op, (40, y + 14, 40, 40))
        letter = pygame.font.Font(os.path.join(HIER, "Lexend-Bold.ttf"), 26).render(knop, True, vlak)
        s.blit(letter, letter.get_rect(center=(60, y + 34)))
        t(woord, 100, y + 17, 26, op)
    t(f"Over {nog} tellen start {oud} vanzelf.", 24, 400, 22, vet=False)


def vraag(oud):
    import pygame
    from knoppen import Knoppen
    proef = "--proef" in sys.argv
    pygame.display.init()
    pygame.font.init()
    scherm = pygame.display.set_mode((640, 480) if proef else (0, 0), 0 if proef else pygame.FULLSCREEN)
    pygame.mouse.set_visible(False)
    b, h = scherm.get_size()
    f = min(b / 640, h / 480)
    s, maat = pygame.Surface((640, 480)), (round(640 * f), round(480 * f))
    knoppen, eind, vorig, nieuw = Knoppen(), time.monotonic() + TELLEN, None, versie()
    while time.monotonic() < eind:
        nog = int(eind - time.monotonic()) + 1
        if nog != vorig:
            teken(s, oud, nieuw, nog)
            scherm.fill((0, 0, 0))
            scherm.blit(s if maat == (640, 480) else pygame.transform.smoothscale(s, maat), ((b - maat[0]) // 2, (h - maat[1]) // 2))
            pygame.display.flip()
            vorig = nog
        pygame.event.pump()
        k = knoppen.lees()
        if "a" in k or "start" in k:
            return NAAR_NIEUW
        if "b" in k:
            return 0
        time.sleep(0.03)
    return 0


if __name__ == "__main__":
    try:
        code = vraag(sys.argv[1] if len(sys.argv) > 1 else "de vorige")
    except Exception as fout:                # deze vraag mag het opstarten nooit tegenhouden
        print("kies:", repr(fout), flush=True)
        code = 0
    print("kies:", "nieuwe versie" if code else "vorige versie", flush=True)
    sys.stdout.flush()
    os._exit(code)

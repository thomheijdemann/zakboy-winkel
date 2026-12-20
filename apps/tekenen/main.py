"""Tekenen: pixelplaatjes van 32x24. Wordt vanzelf bewaard; Start maakt er ook een png van in ZAKBOY > tekeningen."""
import json
import os
import time

import pygame
from app import App, WIT, GRIJS, ZWART

B, H, CEL = 32, 24, 8
KLEUREN = [(16, 16, 18), (244, 244, 240), (214, 58, 54), (226, 138, 24), (240, 206, 60), (60, 160, 80), (32, 104, 196), (112, 62, 178), (236, 130, 170), (130, 84, 50), (130, 130, 136), (90, 200, 220)]
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
BEWAAR = os.path.expanduser("~/.config/zakboy/tekening.json")


class Tekenen:
    def __init__(self):
        self.a, self.x, self.y, self.k, self.melding, self.weg, self.vorige = App(30), B // 2, H // 2, 2, "", 0, None
        try:
            with open(BEWAAR, encoding="utf-8") as f:
                self.v = json.load(f)
            assert len(self.v) == H and all(len(r) == B and all(0 <= c < len(KLEUREN) for c in r) for r in self.v)
        except (OSError, ValueError, TypeError, AssertionError):
            self.v = [[1] * B for _ in range(H)]

    def bewaar(self):
        os.makedirs(os.path.dirname(BEWAAR), exist_ok=True)
        with open(BEWAAR, "w", encoding="utf-8") as f:
            json.dump(self.v, f)

    def vul(self):
        oud, stapel = self.v[self.y][self.x], [(self.x, self.y)]
        if oud == self.k:
            return
        while stapel:
            x, y = stapel.pop()
            if 0 <= x < B and 0 <= y < H and self.v[y][x] == oud:
                self.v[y][x] = self.k
                stapel += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]

    def png(self):
        try:
            os.makedirs(os.path.join(DATA, "tekeningen"), exist_ok=True)
            s = pygame.Surface((B, H))
            for y in range(H):
                for x in range(B):
                    s.set_at((x, y), KLEUREN[self.v[y][x]])
            n = 1
            while os.path.exists(p := os.path.join(DATA, "tekeningen", f"tekening-{n}.png")):
                n += 1
            pygame.image.save(pygame.transform.scale(s, (B * 20, H * 20)), p)
            self.melding = f"Bewaard: tekening-{n}.png"
        except (OSError, pygame.error):
            self.melding = "Bewaren lukt niet"
        self.weg = time.monotonic() + 3

    def toets(self, k):
        if k in ("links", "rechts"):
            self.x = (self.x + (1 if k == "rechts" else -1)) % B
        elif k in ("op", "neer"):
            self.y = (self.y + (1 if k == "neer" else -1)) % H
        elif k in ("x", "r", "l"):
            self.k = (self.k + (-1 if k == "l" else 1)) % len(KLEUREN)
        elif k == "y":
            self.vul()
        elif k == "start" and "select" not in self.a.vast:
            self.png()
        elif k == "b":
            self.bewaar()
            self.a.stop()
        if "a" in self.a.vast or k == "a":
            self.v[self.y][self.x] = self.k

    def teken(self):
        d = self.a.doek
        d.vul(ZWART)
        for y in range(H):
            for x in range(B):
                d.blok(4 + x * CEL, 4 + y * CEL, CEL, CEL, KLEUREN[self.v[y][x]])
        cx, cy = 4 + self.x * CEL, 4 + self.y * CEL
        for kleur, r in ((ZWART, 2), (WIT, 1)):
            d.blok(cx - r, cy - r, CEL + 2 * r, r, kleur); d.blok(cx - r, cy + CEL, CEL + 2 * r, r, kleur)
            d.blok(cx - r, cy, r, CEL, kleur); d.blok(cx + CEL, cy, r, CEL, kleur)
        for i, c in enumerate(KLEUREN):
            x, y = 266 + (i % 2) * 26, 4 + (i // 2) * 26
            if i == self.k:
                d.blok(x - 2, y - 2, 26, 26, WIT)
            d.blok(x, y, 22, 22, c if i else (40, 40, 44))
        if self.weg < time.monotonic():
            self.melding = ""
        d.tekst(self.melding or "A teken   X kleur   Y vul   Start bewaar   B terug", 6, 210, 10, GRIJS)
        self.a.toon()

    def lus(self):
        laatst = time.monotonic()
        while self.a.open:
            k = self.a.knoppen()
            for x in k:
                self.toets(x)
            if k or self.melding or time.monotonic() - laatst < .2:
                self.teken()
            if time.monotonic() - laatst > 20:       # tussendoor bewaren, voor als je met Select + Start weggaat
                self.bewaar()
                laatst = time.monotonic()


if __name__ == "__main__":
    import signal
    t = Tekenen()
    signal.signal(signal.SIGTERM, lambda *a: (t.bewaar(), os._exit(0)))
    t.teken()
    t.lus()

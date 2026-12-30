"""KIESRAD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.l = self.data.setdefault("l", ["Pizza", "Pannenkoek", "Friet", "Pasta"]); self.h, self.v, self.uit = 0.0, 0.0, ""
    def stap(self, dt, nieuw):
        if self.v > 0:
            n = len(self.l); o = int(self.h / 6.283 * n); self.h = (self.h + self.v * dt) % 6.2832; self.v -= dt * (1.2 + self.v * .5)
            if int(self.h / 6.283 * n) != o: self.piep(900, .02)
            if self.v <= 0: self.v = 0; self.uit = self.wie(); self.piep(500, .4, "sinus", 1000); self.boem(120, 40, GEEL, 40)
            return
        for k in nieuw:
            if k == "a" and len(self.l) > 1: self.v = 9 + rnd() * 9; self.uit = ""
            if k == "x" and len(self.l) < 12: self.typ("Wat komt erbij?", lambda t: (self.l.append(t[:14]), self.bewaar())); return
            if k == "y" and len(self.l) > 0: self.l.pop(); self.uit = ""; self.bewaar()
    def wie(self): n = len(self.l); return self.l[int(((-self.h) % 6.2832) / 6.2832 * n) % n]
    def teken(self, d):
        self.balk(d, None, "A draaien   X erbij   Y laatste weg   B weg"); n = len(self.l); cx, cy, r = 110, 128, 84
        for i in range(n): a, b = i / n * 6.2832 + self.h, (i + 1) / n * 6.2832 + self.h; m = 14; d.vorm([(cx, cy)] + [(cx + math.sin(a + (b - a) * j / m) * r, cy - math.cos(a + (b - a) * j / m) * r) for j in range(m + 1)], KLEUREN[i % 10 if n % 10 != 1 or i < n - 1 else 4]) if n > 1 else d.rond(cx, cy, r, ROOD); q = (a + b) / 2; d.mid(d.knip(self.l[i], 10, 60), cy - math.cos(q) * r * .64 - 7, 10, x=cx + math.sin(q) * r * .64)
        d.rond(cx, cy, 9, WIT); d.vorm([(cx - 9, 34), (cx + 9, 34), (cx, 52)], WIT)
        for i, q in enumerate(self.l): d.blok(208, 36 + i * 15, 9, 10, KLEUREN[i % 10 if n % 10 != 1 or i < n - 1 else 4]); d.tekst(d.knip(q, 10, 90), 222, 34 + i * 15, 10, GEEL if q == self.uit else WIT)
        self.teken_vonken(d)
        if self.uit: d.blok(20, 196, 180, 26, WIT); d.mid(d.knip(self.uit, 15, 170) + "!", 200, 15, ZWART, x=110)


start(App, id='kiesrad', naam='KIESRAD', kleur=(200, 70, 160), uitleg='Kun je niet kiezen? Zet namen of dingen op het rad en geef er een zwieper aan.', knop='A = draaien, X = erbij, Y = laatste weg')

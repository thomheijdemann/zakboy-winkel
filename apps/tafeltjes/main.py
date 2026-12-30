"""TAFELTIJGER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Alle tafels",) + tuple(f"Tafel van {i}" for i in range(1, 13))
    def begin(self): self.data.setdefault("f", {}); self.nr, self.goed, self.uit, self.t = 0, 0, None, 0; self.score = 0; self.vraag()
    def vraag(self):
        p = [(a, b) for a in (range(2, 13) if self.stand == 0 else [self.stand]) for b in range(1, 11)]; w = [1 + 4 * self.data["f"].get(f"{a}x{b}", 0) for a, b in p]; o = getattr(self, "s", None); self.s = random.choices(p, w)[0]
        if self.s == o: self.s = kies(p)
        self.n, self.uit = 0, None; self.nr += 1
    def stap(self, dt, nieuw):
        self.t += dt; a, b = self.s
        if self.uit is not None:
            if self.t > (1 if self.uit else 2.6) or not self.uit and "a" in nieuw and self.t > .5:
                if self.nr >= 15: self.score = self.goed; return self.af(f"{self.goed} VAN 15 GOED", self.goed > 11)
                self.vraag()
            return
        for k in nieuw:
            if k in RICHT: self.n = klem(self.n + RICHT[k][0] - RICHT[k][1] * 10, 0, 150); self.piep(300 + self.n * 4, .03, "sinus")
            if k == "a":
                self.uit = self.n == a * b; f = self.data["f"]; q = f"{a}x{b}"; f[q] = klem(f.get(q, 0) + (-1 if self.uit else 2), 0, 5); self.t = 0; self.goed += self.uit; self.piep(500 if self.uit else 200, .3, "sinus", 1000 if self.uit else 90)
                if self.uit: self.boem(160, 90, GEEL, 25)
                return
    def teken(self, d):
        d.vul((70, 110, 80)); x, y = 58, 116 + math.sin(self.t * 3) * 2; d.rond(x - 24, y - 26, 10, ORANJE); d.rond(x + 24, y - 26, 10, ORANJE); d.rond(x, y, 36, ORANJE); [d.vorm([(x + a, y - 34), (x + a + 8, y - 34), (x + a + 4, y - 20)], ZWART) for a in (-16, -4, 8)]; [d.vorm([(x + s * 36, y - 6 + i * 11), (x + s * 36, y + 1 + i * 11), (x + s * 22, y - 2 + i * 11)], ZWART) for s in (-1, 1) for i in range(2)]; d.rond(x - 13, y - 6, 6, WIT); d.rond(x + 13, y - 6, 6, WIT); d.rond(x - 12, y - 6, 3, ZWART); d.rond(x + 14, y - 6, 3, ZWART); d.rond(x, y + 14, 14, (255, 230, 190)); d.vorm([(x - 5, y + 5), (x + 5, y + 5), (x, y + 11)], ROZE); (d.blok(x - 7, y + 15, 14, 5, ROOD) if self.uit else d.blok(x - 6, y + 17, 12, 2, ZWART))
        d.blok(110, 40, 200, 60, WIT); d.mid(f"{self.s[0]} x {self.s[1]} =", 52, 26, ZWART, x=210); d.blok(110, 112, 200, 50, GEEL if self.uit is None else GROEN if self.uit else ROOD); d.mid(str(self.n), 118, 28, ZWART, x=210)
        if self.uit is False: d.mid(f"Het is {self.s[0] * self.s[1]}. Onthoud hem!", 172, 14, GEEL, x=210)
        if self.uit is None: d.mid("< > = 1     op / neer = 10", 172, 10, LICHT, x=210)
        [d.blok(12 + i * 20, 206, 17, 10, GRIJS if i >= self.nr - (self.uit is None) else GEEL) for i in range(15)]; self.teken_vonken(d); self.kop(d, f"Som {self.nr}/15", f"{self.goed} goed")


start(App, id='tafeltjes', naam='TAFELTIJGER', kleur=(230, 140, 40), uitleg='Leer de tafels van 1 tot 12. De tijger onthoudt welke jij lastig vindt en vraagt die vaker.', knop='Links/rechts = getal, op/neer = 10 erbij of eraf, A = klaar')

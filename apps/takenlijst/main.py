"""TE DOEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.l = self.data.setdefault("t", []); self.data.setdefault("ster", 0); self.c = 0
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k == "x": self.typ("Wat moet je doen?", lambda t: (self.l.insert(0, [t, 0, 0]), self.bewaar())); return
            if k == "y": self.data["t"] = self.l = [q for q in self.l if not q[1]]; self.c = 0; self.bewaar()
            if not self.l: continue
            if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % len(self.l)
            if k in ("l", "r"): j = klem(self.c + (1 if k == "r" else -1), 0, len(self.l) - 1); self.l[self.c], self.l[j] = self.l[j], self.l[self.c]; self.c = j
            if k == "a":
                q = self.l[self.c]; q[1] ^= 1
                if q[1]:
                    self.piep(600, .25, "sinus", 1200); self.boem(24, 120, GEEL, 20)
                    if not q[2]: q[2] = 1; self.data["ster"] += 1
                self.bewaar()
    def teken(self, d):
        self.balk(d, None, "A afvinken   X nieuw   L/R schuiven   Y klaar opruimen"); d.tekst(f"{self.data['ster']} sterren", 312, 5, 12, GEEL, lijn="rechts")
        if not self.l: return d.mid("Alles gedaan! Druk op X voor iets nieuws.", 110, 12, GRIJS)
        v = klem(self.c - 4, 0, max(0, len(self.l) - 8))
        for i, (t, af, _) in enumerate(self.l[v:v + 8]):
            y, op = 32 + i * 24, i + v == self.c; d.blok(0, y, 320, 23, WIT) if op else 0; k = ZWART if op else WIT; d.rand(10, y + 4, 15, 15, k, 2); d.tekst(d.knip(t, 13, 280), 34, y + 3, 13, GRIJS if af else k)
            if af: d.lijn(13, y + 11, 17, y + 16, GROEN, 3); d.lijn(17, y + 16, 26, y + 4, GROEN, 3); d.blok(34, y + 12, min(270, d.breedte(t, 13)), 1, GRIJS)
        self.teken_vonken(d)


start(App, id='takenlijst', naam='TE DOEN', kleur=(90, 160, 80), uitleg='Zet op een rij wat je moet doen en vink het af. Elke klus die klaar is geeft een ster.', knop='A = afvinken, X = nieuw, Y = klaar opruimen')

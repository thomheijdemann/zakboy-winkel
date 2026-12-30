"""VLAGGENJAGER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    R, B, W_, G, Y, Z, O = (206, 40, 44), (32, 66, 150), (245, 245, 245), (22, 132, 72), (252, 210, 40), (24, 24, 28), (242, 130, 40)
    V = {"Nederland": "hRWB", "Frankrijk": "vBWR", "Belgie": "vZYR", "Duitsland": "hZRY", "Italie": "vGWR", "Ierland": "vGWO", "Oostenrijk": "hRWR", "Hongarije": "hRWG", "Polen": "hWR", "Oekraine": "hBY", "Bulgarije": "hWGR", "Roemenie": "vBYR", "Rusland": "hWBR", "Litouwen": "hYGR", "Estland": "hBZW", "Armenie": "hRBO", "Peru": "vRWR", "Nigeria": "vGWG", "Mali": "vGYR", "Guinee": "vRYG", "Ivoorkust": "vOWG", "Zweden": "kBY", "Finland": "kWB", "Denemarken": "kRW", "Noorwegen": "nRWB", "IJsland": "nBWR", "Japan": "cWR", "Bangladesh": "cGR", "Zwitserland": "+RW", "Thailand": "tRWB", "Colombia": "tYBR", "Spanje": "sRYR", "Tsjechie": "dWRB"}
    def begin(self): self.t, self.uit, self.w = 50.0, None, 0; self.nieuw_()
    def nieuw_(self): v = list(self.V); self.k = random.sample(v, 4); self.g = kies([k for k in self.k if k != getattr(self, "g", "")]); self.uit = None
    def stap(self, dt, nieuw):
        self.t -= dt; self.w -= dt
        if self.uit is not None:
            if self.w <= 0: self.nieuw_()
            return
        if self.t <= 0: self.t = 0; return self.af("TIJD OM", self.score > 9)
        for k in nieuw:
            if k in RICHT: i = ["op", "links", "rechts", "neer"].index(k); self.uit = i; g = self.k[i] == self.g; self.score += g; self.t = min(60, self.t + (2 if g else -3)); self.w = .5 if g else 1.6; self.piep(600 if g else 180, .2, "sinus", 1000 if g else 90); return
    def vlag(self, d, x, y, b, h, c):
        K = dict(R=self.R, B=self.B, W=self.W_, G=self.G, Y=self.Y, Z=self.Z, O=self.O); s, k = c[0], [K[q] for q in c[1:]]
        if s == "h": [d.blok(x, y + i * h / len(k), b, h / len(k), q) for i, q in enumerate(k)]
        if s == "v": [d.blok(x + i * b / 3, y, b / 3, h, q) for i, q in enumerate(k)]
        if s in "kn": d.blok(x, y, b, h, k[0]); [(d.blok(x + b * .36 - f / 2, y, f, h, q), d.blok(x, y + h / 2 - f / 2, b, f, q)) for f, q in ((h * (.22 if s == "k" else .26), k[1]), (h * .12, k[-1]))]
        if s == "c": d.blok(x, y, b, h, k[0]); d.rond(x + b * (.5 if k[0] == self.W_ else .45), y + h / 2, h * .3, k[1])
        if s == "+": d.blok(x, y, b, h, k[0]); d.blok(x + b / 2 - h * .3, y + h * .41, h * .6, h * .18, k[1]); d.blok(x + b / 2 - h * .09, y + h * .2, h * .18, h * .6, k[1])
        if s == "t": (([d.blok(x, y + h * a, b, h * e, q) for a, e, q in ((0, 1, k[0]), (1 / 6, 4 / 6, k[1]), (1 / 3, 1 / 3, k[2]))]) if k[0] == self.R else [d.blok(x, y + h * a, b, h * e, q) for a, e, q in ((0, .5, k[0]), (.5, .25, k[1]), (.75, .25, k[2]))])
        if s == "s": d.blok(x, y, b, h, k[0]); d.blok(x, y + h / 4, b, h / 2, k[1]); d.blok(x + b * .27, y + h * .4, b * .08, h * .2, self.R)
        if s == "d": d.blok(x, y, b, h / 2, k[0]); d.blok(x, y + h / 2, b, h / 2, k[1]); d.vorm([(x, y), (x + b / 2, y + h / 2), (x, y + h)], k[2])
    def teken(self, d):
        d.vul((44, 56, 90)); d.blok(84, 26, 5, 110, LICHT); d.rond(86.5, 24, 4, GEEL); self.vlag(d, 90, 30, 144, 92, self.V[self.g])
        for i, (x, y) in enumerate(((160, 134), (82, 164), (238, 164), (160, 196))): n = self.k[i]; k = GROEN if self.uit is not None and n == self.g else ROOD if self.uit == i else DONKER; d.blok(x - 72, y, 144, 26, k); d.mid(n, y + 5, 13, x=x)
        self.kop(d, f"{self.score} goed", f"{int(self.t + .99)} s")


start(App, id='vlaggen', naam='VLAGGENJAGER', kleur=(60, 80, 170), uitleg='Van welk land is deze vlag? Vijftig seconden, en elk goed antwoord geeft er tijd bij.', knop='Pijltje = antwoord kiezen')

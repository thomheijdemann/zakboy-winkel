"""SPAARPOT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): q = self.data; q.setdefault("doel", ["Iets leuks", 5000]); q.setdefault("in", 0); q.setdefault("log", []); self.b, self.st, self.s = 100, 100, 0
    def g(self, c): return f"{c // 100},{c % 100:02}"
    def stap(self, dt, nieuw):
        q = self.data; self.s *= 1 - min(1, dt * 5)
        for k in nieuw:
            if k in ("links", "rechts"): self.b = klem(self.b + RICHT[k][0] * 50, 5, 100000)
            if k in ("op", "neer"): self.b = klem(self.b - RICHT[k][1] * 500, 5, 100000)
            if k in "ay":
                v = self.b if k == "a" else -min(self.b, q["in"]); vol = q["in"] >= q["doel"][1]; q["in"] += v; q["log"] = ([[time.strftime("%d-%m"), v]] + q["log"])[:20]; self.s = 1; self.piep(900 if v > 0 else 300, .2, "snaar"); self.boem(100, 70, GEEL, 14) if v > 0 else 0; self.bewaar()
                if not vol and q["in"] >= q["doel"][1]: self.boem(160, 120, GEEL, 80); self.piep(500, .6, "sinus", 1200)
            if k == "x": self.typ("Waar spaar je voor?", lambda t: (q.__setitem__("doel", [t[:18], q["doel"][1]]), self.typ("Hoeveel euro kost het?", self.zet)), q["doel"][0]); return
    def zet(self, t):
        try: v = round(float(t.replace(",", ".")) * 100); self.data["doel"][1] = klem(v, 1, 99999999); self.bewaar()
        except (ValueError, OverflowError): self.piep(150, .3)
    def teken(self, d):
        q = self.data; f = min(1, q["in"] / q["doel"][1]); self.balk(d, None, "pijltjes bedrag   A erbij   Y eraf   X doel   B weg"); x, y = 100, 116 - self.s * 6; K = (244, 150, 176); [d.blok(x + a, y + 34, 12, 20, meng(K, ZWART, .15)) for a in (-36, -16, 10, 28)]; d.rond(x, y, 48, K)
        for i in range(-46, 47, 2):
            h = math.sqrt(46 * 46 - i * i); o = 46 - 92 * f
            if h > o: d.blok(x + i, y + max(-h, o), 2, h - max(-h, o), GEEL)
        d.rond(x, y, 48, meng(K, ZWART, .2), 3); d.blok(x - 14, y - 47, 28, 5, ZWART); d.vorm([(x + 24, y - 40), (x + 44, y - 56), (x + 42, y - 24)], K); d.rond(x + 48, y + 4, 14, meng(K, ROOD, .2)); d.blok(x + 43, y, 3, 7, ZWART); d.blok(x + 50, y, 3, 7, ZWART); d.rond(x + 26, y - 12, 3, ZWART); d.mid(f"{int(f * 100)}%", y - 10, 18, ZWART if f > .5 else WIT, x=x - 6)
        d.tekst(d.knip(q["doel"][0], 14, 140), 180, 34, 14, GEEL); d.tekst(f"{self.g(q['in'])} van {self.g(q['doel'][1])}", 180, 54, 12); r = q["doel"][1] - q["in"]; d.tekst(f"nog {self.g(r)} euro" if r > 0 else "Gehaald!", 180, 70, 11, GROEN if r <= 0 else LICHT)
        for i, (a, v) in enumerate(q["log"][:5]): d.tekst(a, 180, 92 + i * 16, 10, GRIJS); d.tekst(("+" if v > 0 else "-") + self.g(abs(v)), 304, 92 + i * 16, 10, GROEN if v > 0 else ROOD, lijn="rechts")
        d.blok(80, 186, 160, 30, WIT); d.mid(f"{self.g(self.b)} euro", 191, 16, ZWART); self.teken_vonken(d)


start(App, id='spaarpot', naam='SPAARPOT', kleur=(240, 130, 160), uitleg='Waar spaar je voor? Zet je doel erin en zie je varken voller worden. Het zijn alleen getallen, er zit geen echt geld in.', knop='Pijltjes = bedrag, A = erbij, Y = eraf')

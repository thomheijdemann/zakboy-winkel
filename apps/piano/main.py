"""PIANOOTJE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; B = ["links", "neer", "op", "rechts", "b", "a", "y", "x"]; H = [262, 294, 330, 349, 392, 440, 494, 523]; L = ["<", "v", "^", ">", "B", "A", "Y", "X"]; fps = 40
    S = [("Vader Jakob", "0 1 2 0 0 1 2 0 2 3 4 2 3 4"), ("Altijd is Kortjakje ziek", "0 0 4 4 5 5 4 3 3 2 2 1 1 0"), ("Ode aan de vreugde", "2 2 3 4 4 3 2 1 0 0 1 2 2 1 1"), ("Toonladder", "0 1 2 3 4 5 6 7 6 5 4 3 2 1 0")]
    def begin(self): self.l, self.i, self.neer, self.opn, self.op_t, self.sp, self.oct = 0, 0, {}, None, 0, None, 1; self.stopt = 0
    def terug(self): return True                       # B is een toon; weg = Start
    def toon_(self, n): self.neer[n] = .3; self.piep(self.H[n] * self.oct, .6, "snaar"); self.boem(20 + n * 37, 110, KLEUREN[n], 5)
    def tik(self, dt, nieuw, vast=()):
        if "start" in nieuw: return self.stop()
        if "b" in nieuw: self.houd = set(vast); return self.stap(dt, nieuw)
        super().tik(dt, nieuw, vast)
    def stap(self, dt, nieuw):
        self.neer = {k: v - dt for k, v in self.neer.items() if v > dt}; self.op_t += dt
        if self.sp is not None:
            while self.sp < len(self.data.get("op", [])) and self.data["op"][self.sp][0] <= self.op_t: self.toon_(self.data["op"][self.sp][1]); self.sp += 1
            if self.sp >= len(self.data.get("op", [])): self.sp = None
        for k in nieuw:
            if k in self.B:
                n = self.B.index(k); self.toon_(n)
                if self.opn is not None and len(self.opn) < 400: self.opn.append([round(self.op_t, 2), n])
                s = self.S[self.l][1].split() if self.l < 4 else []
                if s and int(s[self.i]) == n:
                    self.i += 1
                    if self.i == len(s): self.i = 0; self.boem(160, 90, GEEL, 50)
            if k == "select": self.l = (self.l + 1) % 5; self.i = 0
            if k == "l": self.oct = 2 if self.oct == 1 else .5 if self.oct == 2 else 1
            if k == "r":
                if self.opn is None and self.sp is None and not (self.data.get("op") and "nw" not in self.data): self.opn, self.op_t = [], 0; self.data["nw"] = 1
                elif self.opn is not None: self.data["op"] = self.opn; self.opn = None; self.data.pop("nw", 0)
                else: self.sp, self.op_t = 0, -.3; self.data["nw"] = 1
    def teken(self, d):
        d.vul((26, 30, 52)); s = self.S[self.l][1].split() if self.l < 4 else []; d.mid(self.S[self.l][0] if s else "Zelf spelen", 6, 15, GEEL); vg = int(s[self.i]) if s else -1
        for j, q in enumerate(s[self.i:self.i + 9]): d.blok(20 + j * 32, 34, 28, 28, KLEUREN[int(q)] if j == 0 else meng(KLEUREN[int(q)], ZWART, .5)); d.mid(self.L[int(q)], 39, 14, x=34 + j * 32)
        for n in range(8):
            x = 12 + n * 37; a = n in self.neer; d.blok(x, 74, 35, 116, KLEUREN[n] if a else WIT); d.blok(x, 178 if a else 182, 35, 8, meng(KLEUREN[n], ZWART, .3)); d.mid(self.L[n], 150, 18, ZWART, x=x + 17); d.rond(x + 17, 134, 6, KLEUREN[n]) if n == vg else 0
        [d.blok(12 + q * 37 - 11, 74, 21, 62, ZWART) for q in (1, 2, 4, 5, 6)]; self.teken_vonken(d); d.mid("Aan het opnemen... R = klaar" if self.opn is not None else "Afspelen" if self.sp is not None else "R = opnemen / afspelen", 196, 11, ROOD if self.opn is not None else LICHT); d.mid("Select liedje   L hoger/lager   Start = weg", 222, 10, GRIJS)


start(App, id='piano', naam='PIANOOTJE', kleur=(60, 90, 180), uitleg='Speel echte liedjes na met lichtjes, of verzin zelf iets en neem het op.', knop='Pijltjes + ABXY = tonen, L = hoger, R = opnemen, Select = liedje')

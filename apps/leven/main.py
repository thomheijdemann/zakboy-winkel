"""SCHIMMELS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; B, H = 64, 42
    def begin(self): self.z = {(30, 20): 0, (31, 20): 0, (31, 18): 0, (33, 19): 0, (34, 20): 0, (35, 20): 0, (36, 20): 0}; self.c, self.aan, self.t, self.n, self.v, self.her = [32, 24], False, 0, 0, 6, 0
    def stap(self, dt, nieuw):
        v = [k for k in RICHT if k in self.vast]; self.her = self.her + dt if v else 0
        for k in [k for k in nieuw if k in RICHT] or (v if self.her > .3 else []): self.loop(k, self.c, self.B, self.H)
        if self.her > .3: self.her -= .04
        for k in nieuw:
            if k == "a": p = tuple(self.c); self.z.pop(p) if p in self.z else self.z.update({p: 0})
            if k == "x": self.aan = not self.aan
            if k == "y": self.z.update({(random.randrange(self.B), random.randrange(self.H)): 0 for _ in range(300)})
            if k == "select": self.z, self.n, self.aan = {}, 0, False
            if k in "lr": self.v = klem(self.v + (2 if k == "r" else -2), 2, 20)
        self.t += dt
        if self.aan and self.t > 1 / self.v:
            self.t = 0; self.n += 1; b, h, t, g = self.B, self.H, {}, self.z.get
            for x, y in self.z:
                for q in (((x - 1) % b, (y - 1) % h), (x, (y - 1) % h), ((x + 1) % b, (y - 1) % h), ((x - 1) % b, y), ((x + 1) % b, y), ((x - 1) % b, (y + 1) % h), (x, (y + 1) % h), ((x + 1) % b, (y + 1) % h)): t[q] = t.get(q, 0) + 1
            self.z = {p: min(9, g(p, -1) + 1) for p, a in t.items() if a == 3 or a == 2 and p in self.z}
    def teken(self, d):
        d.vul((20, 30, 26)); K = [meng((180, 255, 140), (40, 120, 110), i / 9) for i in range(10)]; [d.blok(x * 5, y * 5 + 2, 4, 4, K[a]) for (x, y), a in self.z.items()]; d.rand(self.c[0] * 5 - 2, self.c[1] * 5, 8, 8, ORANJE, 1.5); d.blok(0, 214, 320, 26, ZWART); d.tekst(f"{len(self.z)} schimmels   dag {self.n}   snelheid {self.v}", 6, 214, 10, GEEL); d.tekst(f"A zetten  X {'stop' if self.aan else 'start'}  Y strooien  Select leeg  B weg", 6, 226, 9, LICHT)


start(App, id='leven', naam='SCHIMMELS', kleur=(80, 170, 90), uitleg='Kleine schimmels leven volgens drie simpele regels. Zet er een paar neer en kijk wat er groeit.', knop='A = schimmel, X = starten, Y = strooien, L/R = snelheid')

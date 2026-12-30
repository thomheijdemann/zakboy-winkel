"""AQUARIUM: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.v = self.data.setdefault("v", [[i, 8 + i * 2] for i in range(5)]); self.p = [self.maak(q) for q in self.v]; self.e, self.b, self.t, self.n = [], [], 0.0, 0
    def maak(self, q): return dict(q=q, x=rnd() * 280 + 20, y=60 + rnd() * 110, d=kies([-1, 1]), v=14 + rnd() * 16, f=rnd() * 6, dy=0)
    def stap(self, dt, nieuw):
        self.t += dt
        for k in nieuw:
            if k == "a": self.e += [[klem(160 + (rnd() - .5) * 220, 10, 310), 24, rnd() * 6] for _ in range(5)][:max(0, 40 - len(self.e))]; self.piep(900, .08, "sinus", 500)
            if k == "x" and len(self.v) < 16: q = [random.randrange(10), 7]; self.v.append(q); self.p.append(self.maak(q)); self.bewaar()
            if k == "y" and self.v: self.v.pop(); self.p.pop(); self.bewaar()
            if k in "lr": self.n ^= 1
        for q in self.e: q[1] = min(204, q[1] + 16 * dt); q[0] += math.sin(self.t * 2 + q[2]) * 8 * dt
        for p in self.p:
            e = min(self.e, key=lambda q: (q[0] - p["x"]) ** 2 + (q[1] - p["y"]) ** 2) if self.e else None
            if e and not self.n:
                a, b = e[0] - p["x"], e[1] - p["y"]; h = math.hypot(a, b) + .1; p["d"] = 1 if a > 0 else -1; p["x"] += a / h * 46 * dt; p["y"] += b / h * 46 * dt
                if h < 9: self.e.remove(e); p["q"][1] = min(24, p["q"][1] + .25); self.piep(600, .05, "sinus", 900)
            else:
                p["x"] += p["d"] * p["v"] * dt * (.35 if self.n else 1); p["y"] = klem(p["y"] + math.sin(self.t + p["f"]) * 6 * dt, 40, 188)
                if not 14 < p["x"] < 306: p["d"] = 1 if p["x"] < 160 else -1; p["x"] = klem(p["x"], 14, 306)
        if rnd() < dt * 2 and len(self.b) < 30: self.b.append([kies([60, 246]), 200, rnd()])
        for q in self.b: q[1] -= 30 * dt
        self.b = [q for q in self.b if q[1] > 24]
    def teken(self, d):
        z = .55 if self.n else 0; f = lambda k: meng(k, (6, 12, 40), z)
        for i in range(8): d.blok(0, 18 + i * 25, 320, 26, f(meng((70, 180, 220), (20, 70, 140), i / 8)))
        d.blok(0, 200, 320, 22, f((220, 196, 140)))
        for x, h, k in ((40, 60, (40, 150, 90)), (54, 84, (60, 170, 80)), (250, 72, (50, 140, 110)), (268, 48, (70, 180, 90)), (150, 36, (200, 90, 120))): [d.rond(x + math.sin(self.t * 1.2 + i * .5 + x) * i * .9, 202 - i * h / 10, 5 - i * .3, f(k)) for i in range(11)]
        d.vorm([(190, 204), (196, 168), (206, 168), (206, 180), (214, 180), (214, 168), (224, 168), (230, 204)], f((130, 130, 150))); d.blok(205, 188, 11, 16, f(DONKER))
        for q in self.b: d.rond(q[0] + math.sin(q[1] * .1) * 3, q[1], 2 + q[2] * 2, f((200, 230, 250)), 1)
        for q in self.e: d.blok(q[0], q[1], 3, 3, ORANJE)
        for p in self.p:
            k, m = p["q"]; x, y, s = p["x"], p["y"], p["d"]; K, w = f(KLEUREN[k]), math.sin(self.t * 9 + p["f"]) * m * .25; d.vorm([(x - s * m * .8, y), (x - s * m * 1.6, y - m * .6 + w), (x - s * m * 1.6, y + m * .6 + w)], meng(K, ZWART, .2)); d.vorm([(x - m * .3, y - m * .5), (x + m * .3, y - m * .5), (x - s * m * .4, y - m * 1.05)], meng(K, ZWART, .2)); d.vorm([(x + math.cos(a * .524) * m, y + math.sin(a * .524) * m * .62) for a in range(12)], K)
            if k % 3 == 0: d.blok(x - m * .2, y - m * .55, m * .22, m * 1.1, f(WIT))
            if k % 3 == 1: d.vorm([(x + math.cos(a * .524) * m * .7, y + m * .25 + math.sin(a * .524) * m * .25) for a in range(12)], meng(K, f(WIT), .5))
            d.rond(x + s * m * .55, y - m * .12, max(1.5, m * .16), f(WIT)); d.rond(x + s * m * .6, y - m * .12, max(1, m * .08), ZWART)
        self.kop(d, "AQUARIUM", f"{len(self.v)} vissen"); d.blok(0, 222, 320, 18, DONKER); d.mid("A voer   X vis erbij   Y vis weg   L/R dag/nacht   B weg", 225, 9, LICHT)


start(App, id='aquarium', naam='AQUARIUM', kleur=(30, 120, 190), uitleg='Een rustig aquarium vol vissen die je zelf uitkiest. Voer ze en ze groeien.', knop='A = voeren, X = vis erbij, Y = vis weg, L/R = dag of nacht')

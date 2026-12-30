"""DUIKBOOT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.y, self.lucht, self.heb, self.leven, self.k, self.t, self.laad, self.veilig = 160, 44, 100, 0, 3, 1, 0, 0, 0
        self.schat, self.haai, self.torp, self.bel = [], [], [], []
    def stap(self, dt, nieuw):
        self.t += dt; self.laad -= dt; self.veilig -= dt; diep = self.y > 52
        self.x, self.y = klem(self.x + self.dx * 110 * dt, 14, 306), klem(self.y + self.dy * 80 * dt, 44, 214); self.k = self.dx or self.k
        self.lucht = min(100, self.lucht + (-5.5 if diep else 60) * dt)
        if not diep and self.heb: self.score += self.heb * self.heb * 10; self.piep(600, .3, "sinus", 1200); self.boem(self.x, 40, GEEL, self.heb * 8); self.heb = 0
        if self.lucht <= 0: self.au("LUCHT OP")
        if len(self.schat) < 3 and rnd() < dt: self.schat.append([random.randint(20, 300), 218 - random.randint(0, 40)])
        if len(self.haai) < 2 + self.score // 250 and rnd() < dt: s = kies([-1, 1]); self.haai.append([160 - s * 185, random.randint(75, 210), s * (35 + rnd() * 30 + self.score / 40)])
        if "a" in nieuw and self.laad <= 0: self.laad = .8; self.torp.append([self.x, self.y, self.k * 210]); self.piep(200, .2, "ruis", 500)
        for s in list(self.schat):
            if raakt(s[0], s[1], self.x, self.y, 18) and self.heb < 5: self.schat.remove(s); self.heb += 1; self.piep(800, .1, "sinus", 1000)
        for h in list(self.haai):
            h[0] += h[2] * dt; h[1] += klem(self.y - h[1], -1, 1) * 9 * dt
            if raakt(h[0], h[1], self.x, self.y, 19): self.au("OPGEGETEN")
            for q in self.torp:
                if raakt(q[0], q[1], h[0], h[1], 15): q[0] = 999; h[0] = 999; self.score += 15; self.boem(q[0] if q[0] < 330 else self.x, h[1], ROOD); self.piep(100, .3, "ruis")
        self.haai = [h for h in self.haai if -190 < h[0] - 160 < 190]
        for q in self.torp: q[0] += q[2] * dt
        self.torp = [q for q in self.torp if -5 < q[0] < 325]
        if diep and rnd() < dt * 5: self.bel.append([self.x - self.k * 12, self.y])
        for b in self.bel: b[1] -= 40 * dt
        self.bel = [b for b in self.bel if b[1] > 52]
    def au(self, t):
        if self.veilig > 0: return
        self.leven -= 1; self.heb, self.lucht, self.x, self.y, self.veilig = 0, 100, 160, 44, 2.5; self.piep(200, .4, naar=60)
        if not self.leven: self.af(t)
    def teken(self, d):
        d.vul((130, 200, 235))
        for i in range(8): d.blok(0, 50 + i * 24, 320, 24, meng((30, 140, 180), (8, 34, 70), i / 7))
        for i in range(17): d.blok(i * 20, 48 + math.sin(self.t * 2 + i) * 2, 20, 5, (190, 230, 245))
        d.blok(0, 226, 320, 14, (194, 164, 100))
        for i in range(9): d.blok(i * 37 + 10 + math.sin(self.t + i) * 2, 206 + i * 7 % 12, 4, 24, (30, 120, 80))
        for x, y in self.schat: d.blok(x - 9, y - 6, 18, 12, BRUIN); d.blok(x - 9, y - 1, 18, 2, GEEL); d.blok(x - 2, y - 2, 4, 5, GEEL)
        for b in self.bel: d.rond(b[0], b[1], 2, WIT, 1)
        for x, y, v in self.haai: s = 1 if v > 0 else -1; d.vorm([(x + 18 * s, y), (x, y - 7), (x - 14 * s, y), (x - 21 * s, y - 8), (x - 20 * s, y + 7), (x - 12 * s, y + 2), (x, y + 6)], (110, 126, 144)); d.vorm([(x - 2 * s, y - 6), (x - 7 * s, y - 14), (x - 9 * s, y - 4)], (90, 104, 120)); d.blok(x + 10 * s, y - 3, 2, 2, ZWART)
        for q in self.torp: d.blok(q[0] - 5, q[1] - 1, 10, 3, ROOD)
        if self.veilig <= 0 or int(self.t * 8) % 2: x, y, k = self.x, self.y, self.k; d.rond(x - 9, y, 7, GEEL); d.rond(x + 9, y, 7, GEEL); d.blok(x - 9, y - 7, 18, 14, GEEL); d.blok(x - 4, y - 13, 9, 7, ORANJE); d.rond(x + 6 * k, y, 3, CYAAN); d.blok(x - 19 * k - 1, y - 5, 3, 10, GRIJS)
        self.teken_vonken(d); self.kop(d, self.score, f"Schat {self.heb}/5  Leven {self.leven}"); d.blok(110, 5, 80, 8, ZWART); d.blok(110, 5, max(0, self.lucht) * .8, 8, CYAAN if self.lucht > 30 else ROOD)


start(App, id='duikboot', naam='DUIKBOOT', kleur=(20, 110, 140), uitleg='Duik naar de schatten op de zeebodem en breng ze boven. Pas op voor haaien, en kijk naar je lucht!', knop='Pijltjes = varen, A = torpedo')

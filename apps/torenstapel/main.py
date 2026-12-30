"""TORENSTAPEL: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.st, self.x, self.b, self.k, self.val, self.cam, self.raak = [(110, 100)], 0.0, 100, 1, [], 0, 0
    def stap(self, dt, nieuw):
        self.x += self.k * (95 + len(self.st) * 4) * dt
        if self.x > 320 - self.b: self.k = -1
        if self.x < 0: self.k = 1
        for v in self.val: v[1] += v[3] * dt; v[3] += 500 * dt
        self.val = [v for v in self.val if v[1] < 260]; self.cam += (max(0, len(self.st) * 16 - 110) - self.cam) * min(1, dt * 5)
        if "a" in nieuw:
            ox, ob = self.st[-1]; l, r = max(ox, self.x), min(ox + ob, self.x + self.b); y = 210 - len(self.st) * 16 + self.cam
            if r - l < 2: self.val.append([self.x, y, self.b, 0]); return self.af("TOREN KLAAR")
            if abs(self.x - ox) < 4: self.raak += 1; self.b = min(110, ob + (6 if self.raak > 1 else 0)); l = klem(ox - (self.b - ob) / 2, 0, 320 - self.b); self.boem(160, y, GEEL, 14); self.piep(500 + self.raak * 80, .2, "sinus")
            else:
                self.raak = 0; rest = self.b - (r - l); self.val.append([r if self.x > ox else self.x, y, rest, 0]); self.b = r - l; self.piep(240, .1, "ruis")
            self.st.append((l, self.b)); self.score += 1; self.k *= -1; self.x = 0 if self.k > 0 else 320 - self.b
    def kl(self, i): h = i * .16; return tuple(int(150 + 90 * math.sin(h + j * 2.1)) for j in range(3))
    def teken(self, d):
        h = min(1, len(self.st) / 60); d.vul(meng((250, 214, 200), (40, 36, 90), h)); d.blok(0, 226 + self.cam, 320, 240, (120, 90, 110))
        for i, (x, b) in enumerate(self.st):
            y = 210 - i * 16 + self.cam
            if y < 250: d.blok(x, y, b, 16, self.kl(i)); d.blok(x, y + 13, b, 3, meng(self.kl(i), ZWART, .25)); [d.blok(x + q, y + 4, 6, 6, meng(self.kl(i), WIT, .6)) for q in range(6, int(b) - 8, 14)]
        for x, y, b, _ in self.val: d.blok(x, y, b, 16, GRIJS)
        if self.modus != "af": d.blok(self.x, 210 - len(self.st) * 16 + self.cam, self.b, 16, self.kl(len(self.st)))
        self.teken_vonken(d); self.kop(d, "", f"{self.raak}x precies" if self.raak else ""); d.mid(str(self.score), 24, 30, WIT, True)


start(App, id='torenstapel', naam='TORENSTAPEL', kleur=(220, 130, 170), uitleg='Laat elke verdieping precies op de vorige vallen. Wat uitsteekt valt eraf. Precies goed? Dan groeit je toren weer.', knop='A = laten vallen')

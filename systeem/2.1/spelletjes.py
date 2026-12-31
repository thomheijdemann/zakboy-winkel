"""Drie eigen spelletjes die altijd werken, ook zonder spellen op de kaart. De regels rekenen op 320x240, getekend wordt er op 640x480 (ui.Ui). Onderin blijft de hulpregel vrij."""
import random
from ui import HULP_Y, Ui, WIT, donker, op

GRIJS = (178, 178, 186)


class Spel:
    naam, hulp = "", ()

    def __init__(self, opslag):
        self.opslag = opslag
        self.begin()

    def begin(self):
        self.score, self.klaar, self.klok = 0, False, 0.0
        self.start()

    def af(self):
        self.klaar = True
        if self.score > self.opslag.get(self.naam, 0):
            self.opslag[self.naam] = self.score

    def beeld(self, u):
        u.vul(Ui.menu)
        self.teken(u)
        if self.klaar:
            u.blok(110, 140, 420, 160, Ui.accent)
            k, top = op(Ui.accent), self.opslag.get(self.naam, 0)
            u.tekst("Nieuw record!" if self.score and self.score == top else "Af!", 134, 154, 36, k, True)
            u.tekst(f"Score {self.score}", 134, 212, 26, k)
            u.tekst(f"Beste {top}", 134, 250, 22, k)
        u.hulp([("a", "Opnieuw"), ("b", "Terug")] if self.klaar else [*self.hulp, ("b", "Terug")], Ui.menu)


class Slang(Spel):
    naam, hulp = "Slang", [("+", "Sturen")]
    B, H, C = 32, 22, 10

    def start(self):
        self.lijf = [(10, 11), (9, 11), (8, 11)]
        self.kant, self.wacht = (1, 0), []
        self.voer()

    def voer(self):
        self.hap = random.choice([(x, y) for x in range(self.B) for y in range(self.H) if (x, y) not in self.lijf])

    def stap(self, dt, knoppen, vast):
        for k in knoppen:
            r = {"op": (0, -1), "neer": (0, 1), "links": (-1, 0), "rechts": (1, 0)}.get(k)
            laatst = self.wacht[-1] if self.wacht else self.kant
            if r and r != laatst and (r[0] + laatst[0], r[1] + laatst[1]) != (0, 0) and len(self.wacht) < 2:
                self.wacht.append(r)
        self.klok += dt
        if self.klok < max(0.055, 0.13 - self.score * 0.002):
            return
        self.klok = 0
        if self.wacht:
            self.kant = self.wacht.pop(0)
        x, y = self.lijf[0][0] + self.kant[0], self.lijf[0][1] + self.kant[1]
        eet = (x, y) == self.hap
        if not eet:
            self.lijf.pop()
        if not (0 <= x < self.B and 0 <= y < self.H) or (x, y) in self.lijf:
            return self.af()
        self.lijf.insert(0, (x, y))
        if eet:
            self.score += 1
            self.voer()

    def teken(self, u):
        x0, y0, m = 32, 44, 18                           # 32 bij 22 vakjes van 18: dan past de hulpregel eronder
        u.tekst(str(self.score), x0, 0, 26, WIT, True, hoog=44)
        u.blok(x0, y0, self.B * m, self.H * m, donker(Ui.menu, 0.5))
        n = len(self.lijf)
        for i, (x, y) in enumerate(self.lijf):           # een doorlopend lijf: de vakjes raken elkaar
            u.blok(x0 + x * m + 1, y0 + y * m + 1, m - 2, m - 2, (120, 214, 110))
            if i + 1 < n:
                a, b = self.lijf[i + 1]
                u.blok(x0 + (x + a) * m // 2 + 1, y0 + (y + b) * m // 2 + 1, m - 2, m - 2, (120, 214, 110))
        x, y = self.lijf[0]
        u.blok(x0 + x * m + 1, y0 + y * m + 1, m - 2, m - 2, (240, 255, 220))
        u.schijf(x0 + self.hap[0] * m + m // 2, y0 + self.hap[1] * m + m // 2, 8, (255, 92, 70))


class Blokken(Spel):
    naam, hulp = "Blokken", [("a", "Draaien"), ("<>", "Schuiven"), ("^v", "Laten vallen")]
    VORM = [((0, 0), (1, 0), (2, 0), (3, 0)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (2, 0), (1, 1)),
            ((0, 0), (1, 0), (2, 0), (0, 1)), ((0, 0), (1, 0), (2, 0), (2, 1)), ((1, 0), (2, 0), (0, 1), (1, 1)),
            ((0, 0), (1, 0), (1, 1), (2, 1))]
    KLEUR = [(70, 200, 220), (240, 200, 60), (170, 90, 220), (240, 140, 50), (70, 110, 230), (90, 200, 90), (230, 70, 70)]

    def start(self):
        self.veld, self.rijen, self.zak = {}, 0, []
        self.volgend = self.pak()
        self.nieuw()

    def pak(self):
        if not self.zak:
            self.zak = random.sample(range(7), 7)
        return self.zak.pop()

    def nieuw(self):
        self.nr, self.volgend = self.volgend, self.pak()
        self.stuk, self.x, self.y = self.VORM[self.nr], 3, 0
        if not self.past(self.stuk, self.x, self.y):
            self.af()

    def past(self, stuk, x, y):
        return all(0 <= x + a < 10 and y + b < 20 and (x + a, y + b) not in self.veld for a, b in stuk)

    def zak_neer(self):
        if self.past(self.stuk, self.x, self.y + 1):
            self.y += 1
            return True
        for a, b in self.stuk:
            self.veld[self.x + a, self.y + b] = self.nr
        vol = [r for r in range(20) if all((k, r) in self.veld for k in range(10))]
        for r in vol:
            self.veld = {(a, b + (b < r)): c for (a, b), c in self.veld.items() if b != r}
        self.rijen += len(vol)
        self.score += (0, 10, 30, 50, 80)[len(vol)]
        self.nieuw()
        return False

    def stap(self, dt, knoppen, vast):
        for k in knoppen:
            if k in ("links", "rechts"):
                x = self.x + (1 if k == "rechts" else -1)
                if self.past(self.stuk, x, self.y):
                    self.x = x
            elif k == "a":
                h = max(b for _, b in self.stuk)
                draai = tuple((h - b, a) for a, b in self.stuk)
                for dx in (0, -1, 1, -2, 2):
                    if self.past(draai, self.x + dx, self.y):
                        self.stuk, self.x = draai, self.x + dx
                        break
            elif k == "op":
                while self.zak_neer():
                    pass
                if self.klaar:
                    return
        self.klok += dt
        tempo = 0.04 if "neer" in vast else max(0.08, 0.6 - self.rijen * 0.012)
        if self.klok >= tempo:
            self.klok = 0
            self.zak_neer()

    def teken(self, u):
        x0, y0, m = 220, 22, 20                          # 10 bij 20 vakjes van 20: dan past de hulpregel eronder
        u.blok(x0, 0, 10 * m, HULP_Y - 22, donker(Ui.menu, 0.5))
        for (a, b), c in self.veld.items():
            u.blok(x0 + a * m, y0 + b * m, m - 1, m - 1, self.KLEUR[c])
        if not self.klaar:
            for a, b in self.stuk:
                u.blok(x0 + (self.x + a) * m, y0 + (self.y + b) * m, m - 1, m - 1, self.KLEUR[self.nr])
        for y, naam, t in ((24, "Score", self.score), (106, "Rijen", self.rijen)):
            u.tekst(naam, 24, y, 20, GRIJS)
            u.tekst(str(t), 24, y + 24, 34, WIT, True)
        u.tekst("Straks", 456, 24, 20, GRIJS)
        for a, b in self.VORM[self.volgend]:
            u.blok(456 + a * 20, 58 + b * 20, 19, 19, self.KLEUR[self.volgend])


class Stuiter(Spel):
    naam = "Stuiter"
    hulp = property(lambda self: [("a", "Schieten" if self.vast_aan else ""), ("<>", "Bewegen")])
    KLEUR = [(230, 70, 70), (240, 140, 50), (240, 200, 60), (90, 200, 90), (70, 140, 230)]

    def start(self):
        self.plank, self.levens, self.ronde = 135.0, 3, 0
        self.muur()

    def muur(self):
        self.ronde += 1
        self.stenen = {(x, y) for x in range(10) for y in range(5)}
        self.leg()

    def leg(self):
        self.vast_aan, self.bx, self.by = True, self.plank + 25, 198.0
        self.vx, self.vy = 70.0, -120.0 - 12 * self.ronde

    def stap(self, dt, knoppen, vast):
        dt = min(dt, 0.05)
        self.plank += (("rechts" in vast) - ("links" in vast)) * 230 * dt
        self.plank = max(0, min(270, self.plank))
        if self.vast_aan:
            self.bx = self.plank + 22
            if "a" in knoppen:
                self.vast_aan = False
            return
        for _ in range(3):
            self.beweeg(dt / 3)
            if self.vast_aan or self.klaar:
                return

    def beweeg(self, dt):
        ox, oy = self.bx, self.by
        self.bx += self.vx * dt
        self.by += self.vy * dt
        if self.bx < 0 or self.bx > 314:
            self.vx, self.bx = -self.vx, max(0, min(314, self.bx))
        if self.by < 20:
            self.vy, self.by = abs(self.vy), 20
        if self.vy > 0 and 196 <= self.by + 6 <= 214 and self.plank - 6 < self.bx < self.plank + 50:
            self.vy, self.by = -abs(self.vy), 198
            self.vx = (self.bx + 3 - self.plank - 25) * 6
        for x, y in ((self.bx, self.by), (self.bx + 6, self.by), (self.bx, self.by + 6), (self.bx + 6, self.by + 6)):
            s = (int(x // 32), int((y - 34) // 12))
            if s in self.stenen:
                self.stenen.discard(s)
                self.score += 1
                if 34 + s[1] * 12 < oy + 6 and oy < 46 + s[1] * 12:
                    self.vx = -self.vx
                else:
                    self.vy = -self.vy
                self.bx, self.by = ox, oy
                break
        if not self.stenen:
            return self.muur()
        if self.by > 216:
            self.levens -= 1
            if self.levens:
                self.leg()
            else:
                self.af()

    def teken(self, u):
        u.tekst(str(self.score), 16, 0, 26, WIT, True, hoog=40)
        for i in range(self.levens):
            u.schijf(620 - i * 26, 20, 9, (255, 92, 70))
        for x, y in self.stenen:
            u.blok(x * 64 + 2, 70 + y * 24, 60, 20, self.KLEUR[y])
        u.blok(self.plank * 2, 408, 100, 12, WIT)
        u.schijf(self.bx * 2 + 6, self.by * 2 + 6, 7, WIT)
        if self.vast_aan:
            u.tekst("A = schieten", 320, 300, 24, WIT, lijn="midden")


ALLE = [Slang, Blokken, Stuiter]

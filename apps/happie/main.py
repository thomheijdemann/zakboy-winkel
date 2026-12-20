"""HAPPIE: eet alle stippen in het doolhof en ontwijk de vier spookjes (Brom, Pien, Kwak en Snor).
Een eigen spel in de stijl van de oude doolhof-hap-spellen; eigen doolhof, eigen figuren, eigen geluid.
Pijltjes = lopen, Start = pauze, in de pauze B = stoppen.
"""
import array
import json
import math
import os
import random

W, H, T = 27, 24, 9                      # doolhof in tegels, tegel = 9 px
OX, OY = 4, 20                           # plek van het doolhof op het 320x240-scherm
HALF = ['##############', '#o....#.......', '#.###.#.####.#', '#.###.#.####.#', '#.............', '#.###.#.####.#', '#.....#....#.#',
        '#####.####.#.#', '    #.#.......', '    #.#.###---', '#####.#.#     ', 'T    ...#     ', '#####.#.#     ', '    #.#.######',
        '    #.#.......', '#####.#.##.###', '#............#', '#.###.###.##.#', '#o..#...#.....', '###.#.#.#.##.#', '#.....#......#',
        '#.###.#.####.#', '#.............', '##############']
DOOLHOF = [h + h[-2::-1] for h in HALF]
BEWAAR = os.path.expanduser("~/.config/zakboy/happie.json")

ZWART, WIT = (0, 0, 0), (255, 255, 255)
MUUR, RAND, STIP = (34, 20, 70), (150, 100, 255), (255, 200, 170)
GEEL, BANG, BANG2 = (255, 214, 0), (40, 70, 210), (235, 235, 255)
OP, NEER, LINKS, RECHTS = (0, -1), (0, 1), (-1, 0), (1, 0)
RICHTING = {"op": OP, "neer": NEER, "links": LINKS, "rechts": RECHTS}
START = (13, 22)
UITGANG, BINNEN = (13, 8), (13, 10)
WACHT = [(13, 8), (11, 11), (13, 11), (15, 11)]
HOEKEN = [(25, -2), (1, -2), (25, 25), (1, 25)]
SPOOKJES = [("Brom", (235, 50, 50)), ("Pien", (215, 90, 230)), ("Kwak", (60, 200, 110)), ("Snor", (255, 150, 40))]
STANDEN = [(7, "ver"), (20, "jaag"), (7, "ver"), (20, "jaag"), (5, "ver"), (10 ** 9, "jaag")]


def vrij(x, y, deur=False):
    if not 0 <= y < H:
        return False
    c = DOOLHOF[y][x % W]
    return c != "#" and (c != "-" or deur)


def omdraaien(w):
    """Halverwege een tegel omkeren: de plek blijft gelijk, alleen de kant draait."""
    if w.t > 0:
        w.x, w.y, w.t = (w.x + w.kant[0]) % W, w.y + w.kant[1], 1 - w.t
    w.kant = (-w.kant[0], -w.kant[1])


class Wezen:
    def __init__(self, x, y, kant):
        self.x, self.y, self.kant, self.t = x, y, kant, 0.0

    @property
    def plek(self):                       # in tegels, met het stukje onderweg
        return self.x + self.kant[0] * self.t, self.y + self.kant[1] * self.t

    @property
    def tegel(self):
        px, py = self.plek
        return round(px) % W, round(py)


class Spook(Wezen):
    def __init__(self, i):
        super().__init__(*WACHT[i], LINKS)
        self.i, self.naam, self.kleur = i, *SPOOKJES[i]
        self.stand = "buiten" if i == 0 else "huis"
        self.wacht = [0, 1.5, 4, 7][i]


class Happie:
    def __init__(self, record=0):
        self.record, self.score, self.levens, self.level = record, 0, 3, 1
        self.geluid = lambda naam: None
        self.nieuw_level()

    # --- opbouw -------------------------------------------------------------
    def nieuw_level(self):
        self.stippen = {(x, y): DOOLHOF[y][x] for y in range(H) for x in range(W) if DOOLHOF[y][x] in ".o"}
        self.totaal = len(self.stippen)
        self.bonus, self.bonus_gehad = None, 0
        self.nieuw_leven()

    def nieuw_leven(self):
        self.hap = Wezen(*START, LINKS)
        self.wil, self.stil, self.mond = LINKS, False, 0.0
        self.spoken = [Spook(i) for i in range(4)]
        self.stand_i, self.stand_klok, self.bang, self.combo = 0, 0.0, 0.0, 0
        self.fase, self.klok, self.tekst = "klaar", 0.0, "KLAAR?"
        self.leef_klok = 0.0

    @property
    def snel(self):
        return 8.6 * min(1.25, 1 + (self.level - 1) * 0.05)

    @property
    def jaagstand(self):
        return STANDEN[min(self.stand_i, len(STANDEN) - 1)][1]

    # --- spelen -------------------------------------------------------------
    def stap(self, dt, knoppen, vast=()):
        for k in knoppen:
            if k in RICHTING:
                self.wil = RICHTING[k]
        for k in vast:                       # vasthouden telt ook: dan mis je geen bocht
            if k in RICHTING:
                self.wil = RICHTING[k]
        self.klok += dt
        if self.fase == "klaar":
            if self.klok > 2:
                self.fase, self.tekst = "spel", ""
            return
        if self.fase == "dood":
            if self.klok > 1.6:
                self.levens -= 1
                if self.levens <= 0:
                    self.fase, self.tekst, self.klok = "uit", "GAME OVER", 0
                    self.record = max(self.record, self.score)
                else:
                    self.nieuw_leven()
            return
        if self.fase == "gewonnen":
            if self.klok > 2:
                self.level += 1
                self.nieuw_level()
            return
        if self.fase == "uit":
            return
        self.leef_klok += dt
        if self.bang > 0:
            self.bang = max(0.0, self.bang - dt)
        else:
            self.stand_klok += dt
            if self.stand_klok > STANDEN[min(self.stand_i, len(STANDEN) - 1)][0]:
                self.stand_klok, self.stand_i = 0.0, self.stand_i + 1
                for s in self.spoken:
                    if s.stand == "buiten":
                        omdraaien(s)
        if self.bonus:
            self.bonus[2] -= dt
            if self.bonus[2] <= 0:
                self.bonus = None
        self.loop_hap(dt)
        for s in self.spoken:
            self.loop_spook(s, dt)
        self.botsen()

    def loop_hap(self, dt):
        h = self.hap
        if self.wil == (-h.kant[0], -h.kant[1]) and h.t > 0:       # meteen omdraaien kan altijd
            h.x, h.y, h.kant, h.t = h.x + h.kant[0], h.y + h.kant[1], self.wil, 1 - h.t
        if 0 < h.t < 0.35 and self.wil != h.kant and self.wil[0] * h.kant[0] + self.wil[1] * h.kant[1] == 0 and vrij(h.x + self.wil[0], h.y + self.wil[1]):
            h.t = 0.0                                                # bocht afsnijden: net te laat gedrukt telt nog
        if h.t == 0:
            self.kies_hap()
        rest = self.snel * 0.9 * dt
        while rest > 0 and not self.stil:
            stuk = min(rest, 1 - h.t)
            h.t += stuk
            rest -= stuk
            self.mond += stuk
            if h.t >= 1:
                h.x, h.y, h.t = (h.x + h.kant[0]) % W, h.y + h.kant[1], 0.0
                self.eet(h.x, h.y)
                self.kies_hap()

    def kies_hap(self):
        h = self.hap
        if vrij(h.x + self.wil[0], h.y + self.wil[1]):
            h.kant = self.wil
        self.stil = not vrij(h.x + h.kant[0], h.y + h.kant[1])

    def eet(self, x, y):
        c = self.stippen.pop((x, y), None)
        if c == ".":
            self.score += 10
            self.geluid("hap")
        elif c == "o":
            self.score += 50
            self.bang, self.combo = max(2.0, 7.0 - self.level * 0.6), 0
            for s in self.spoken:
                if s.stand == "buiten":
                    s.bang = True
                    omdraaien(s)
            self.geluid("kracht")
        if self.bonus and (x, y) == self.bonus[:2]:
            self.score += 100 * self.level
            self.bonus = None
            self.geluid("bonus")
        gegeten = self.totaal - len(self.stippen)
        if gegeten in (70, 170) and self.bonus_gehad < gegeten:
            self.bonus, self.bonus_gehad = [13, 16, 9.0], gegeten
        if not self.stippen:
            self.fase, self.klok, self.tekst = "gewonnen", 0.0, "GOED ZO!"
            self.geluid("level")

    def doel(self, s):
        hx, hy = self.hap.x, self.hap.y
        if s.stand == "ogen":
            return UITGANG
        if self.jaagstand == "ver":
            return HOEKEN[s.i]
        if s.i == 0:
            return hx, hy
        if s.i == 1:
            return hx + self.hap.kant[0] * 4, hy + self.hap.kant[1] * 4
        if s.i == 2:
            bx, by = self.spoken[0].x, self.spoken[0].y
            px, py = hx + self.hap.kant[0] * 2, hy + self.hap.kant[1] * 2
            return 2 * px - bx, 2 * py - by
        return (hx, hy) if (s.x - hx) ** 2 + (s.y - hy) ** 2 > 64 else HOEKEN[3]

    def loop_spook(self, s, dt):
        if s.stand == "huis":
            if self.leef_klok >= s.wacht:
                s.stand, s.x, s.y, s.kant, s.t = "eruit", *BINNEN, OP, 0.0
            return
        if s.stand == "thuis":
            s.wacht -= dt
            if s.wacht <= 0:
                s.stand, s.x, s.y, s.kant, s.t = "eruit", *BINNEN, OP, 0.0
            return
        bang = getattr(s, "bang", False) and self.bang > 0
        if not bang:
            s.bang = False
        tunnel = s.y == 11 and (s.x < 5 or s.x > 21)
        v = self.snel * (1.7 if s.stand == "ogen" else 0.5 if bang else 0.4 if tunnel else 0.8 + 0.03 * min(self.level, 6))
        rest = v * dt
        while rest > 0:
            stuk = min(rest, 1 - s.t)
            s.t += stuk
            rest -= stuk
            if s.t < 1:
                break
            s.x, s.y, s.t = (s.x + s.kant[0]) % W, s.y + s.kant[1], 0.0
            if s.stand == "eruit":
                if (s.x, s.y) == UITGANG:
                    s.stand, s.kant = "buiten", random.choice((LINKS, RECHTS))
                continue
            if s.stand == "ogen" and (s.x, s.y) == UITGANG:
                s.stand, s.x, s.y, s.wacht, s.t = "thuis", 13, 11, 1.2, 0.0
                return
            deur = s.stand == "ogen"
            keus = [k for k in (OP, LINKS, NEER, RECHTS) if k != (-s.kant[0], -s.kant[1]) and vrij(s.x + k[0], s.y + k[1], deur)]
            if not keus:
                keus = [(-s.kant[0], -s.kant[1])]
            if bang:
                s.kant = random.choice(keus)
            else:
                dx, dy = self.doel(s)
                s.kant = min(keus, key=lambda k: (s.x + k[0] - dx) ** 2 + (s.y + k[1] - dy) ** 2)

    def botsen(self):
        hx, hy = self.hap.plek
        for s in self.spoken:
            if s.stand not in ("buiten",):
                continue
            sx, sy = s.plek
            d = min(abs(hx - sx), W - abs(hx - sx))
            if d < 0.6 and abs(hy - sy) < 0.6:
                if getattr(s, "bang", False) and self.bang > 0:
                    self.combo += 1
                    self.score += 100 * 2 ** self.combo
                    s.stand, s.bang = "ogen", False
                    self.geluid("spook")
                else:
                    self.fase, self.klok = "dood", 0.0
                    self.geluid("dood")
                    return

    # --- tekenen ------------------------------------------------------------
    def muren(self, pygame):
        m = pygame.Surface((W * T, H * T))
        m.fill(ZWART)
        for y in range(H):
            for x in range(W):
                c = DOOLHOF[y][x]
                if c == "#":
                    pygame.draw.rect(m, MUUR, (x * T, y * T, T, T))
                    for dx, dy, lijn in ((0, -1, ((0, 0), (T - 1, 0))), (0, 1, ((0, T - 1), (T - 1, T - 1))), (-1, 0, ((0, 0), (0, T - 1))), (1, 0, ((T - 1, 0), (T - 1, T - 1)))):
                        nx, ny = x + dx, y + dy
                        if 0 <= ny < H and 0 <= nx < W and DOOLHOF[ny][nx] != "#":
                            pygame.draw.line(m, RAND, (x * T + lijn[0][0], y * T + lijn[0][1]), (x * T + lijn[1][0], y * T + lijn[1][1]))
                elif c == "-":
                    pygame.draw.rect(m, (255, 170, 200), (x * T, y * T + 4, T, 2))
        return m

    def teken(self, pygame, s, muren):
        s.fill(ZWART)
        s.blit(muren, (OX, OY))
        knip = self.fase == "gewonnen" and int(self.klok * 6) % 2
        if knip:
            s.fill((255, 255, 255), (OX, OY, W * T, H * T), pygame.BLEND_RGB_ADD)
        for (x, y), c in self.stippen.items():
            cx, cy = OX + x * T + 4, OY + y * T + 4
            if c == ".":
                s.fill(STIP, (cx - 1, cy - 1, 2, 2))
            elif int(self.klok * 4) % 2 or self.fase != "spel":
                pygame.draw.circle(s, STIP, (cx, cy), 3)
        if self.bonus:
            bx, by = OX + self.bonus[0] * T + 4, OY + self.bonus[1] * T + 4
            pygame.draw.polygon(s, (255, 90, 120), [(bx, by - 4), (bx + 4, by), (bx, by + 4), (bx - 4, by)])
            pygame.draw.circle(s, WIT, (bx - 1, by - 1), 1)
        if self.fase != "dood" or self.klok < 0.4:
            for sp in self.spoken:
                self.teken_spook(pygame, s, sp)
        self.teken_hap(pygame, s)

    def scherm_plek(self, w):
        x, y = w.plek
        if x < -0.5:
            x += W
        if x > W - 0.5:
            x -= W
        return OX + round(x * T) + 4, OY + round(y * T) + 4

    def teken_hap(self, pygame, s):
        cx, cy = self.scherm_plek(self.hap)
        if self.fase == "dood":
            open_ = min(1.0, self.klok / 1.2) * math.pi
            if open_ >= math.pi * 0.98:
                return
        else:
            open_ = abs(math.sin(self.mond * math.pi)) * 0.8 if not self.stil else 0.4
        pygame.draw.circle(s, GEEL, (cx, cy), 5)
        hoek = math.atan2(self.hap.kant[1], self.hap.kant[0]) if self.fase != "dood" else -math.pi / 2
        if open_ > 0.05:
            punten = [(cx, cy)] + [(cx + 7 * math.cos(hoek + a), cy + 7 * math.sin(hoek + a)) for a in (-open_, -open_ / 2, 0, open_ / 2, open_)]
            pygame.draw.polygon(s, ZWART, punten)
        if self.fase != "dood":                   # een oogje: zo is het HAPPIE en niet iemand anders
            kx, ky = self.hap.kant
            ex, ey = (kx * 1 - 0, -3) if ky == 0 else (-3, ky * 1)
            s.fill(ZWART, (cx + ex, cy + ey, 2, 2))

    def teken_spook(self, pygame, s, sp):
        if sp.stand in ("huis", "thuis"):
            cx, cy = OX + sp.x * T + 4, OY + sp.y * T + 4 + round(math.sin(self.klok * 5 + sp.i) * 1.5)
        else:
            cx, cy = self.scherm_plek(sp)
        bang = getattr(sp, "bang", False) and self.bang > 0 and sp.stand == "buiten"
        if sp.stand != "ogen":
            kleur = sp.kleur
            if bang:
                kleur = BANG2 if self.bang < 2 and int(self.bang * 6) % 2 else BANG
            pygame.draw.circle(s, kleur, (cx, cy - 1), 5)
            s.fill(kleur, (cx - 5, cy - 1, 11, 5))
            golf = int(self.klok * 8) % 2
            for k in range(3):
                s.fill(ZWART, (cx - 4 + k * 4 + golf, cy + 3, 1, 1))
        if bang:
            s.fill(WIT, (cx - 2, cy - 2, 1, 1))
            s.fill(WIT, (cx + 2, cy - 2, 1, 1))
            return
        kx, ky = sp.kant
        for ox in (-2, 2):
            s.fill(WIT, (cx + ox - 1, cy - 3, 3, 3))
            s.fill((20, 30, 120), (cx + ox + kx, cy - 2 + ky, 1, 1))


# --- geluid: kleine eigen piepjes, zonder bestanden ------------------------
def maak_geluid(pygame):
    try:
        pygame.mixer.init(22050, -16, 1, 512)
    except pygame.error:
        return lambda naam: None

    def toon(stukken):
        a = array.array("h")
        for f0, f1, duur, vol in stukken:
            n = int(22050 * duur)
            fase = 0.0
            for i in range(n):
                f = f0 + (f1 - f0) * i / max(1, n)
                fase += f / 22050
                a.append(int((1 if fase % 1 < 0.5 else -1) * vol * 3000 * (1 - i / n * 0.6)))
        return pygame.mixer.Sound(buffer=a.tobytes())
    klank = {"hap": [toon([(520, 380, 0.05, 1)]), toon([(380, 520, 0.05, 1)])], "kracht": toon([(200, 700, 0.25, 1)]),
             "spook": toon([(900, 200, 0.2, 1)]), "dood": toon([(700, 90, 1.1, 1)]), "bonus": toon([(600, 1200, 0.15, 1)]),
             "level": toon([(523, 523, 0.12, 1), (659, 659, 0.12, 1), (784, 784, 0.12, 1), (1046, 1046, 0.25, 1)])}
    beurt = [0]

    def speel(naam):
        k = klank.get(naam)
        if isinstance(k, list):
            beurt[0] ^= 1
            k = k[beurt[0]]
        if k:
            k.play()
    return speel


def lees_record():
    try:
        with open(BEWAAR, encoding="utf-8") as f:
            return int(json.load(f).get("record", 0))
    except (OSError, ValueError, AttributeError):
        return 0


def bewaar_record(r):
    try:
        os.makedirs(os.path.dirname(BEWAAR), exist_ok=True)
        with open(BEWAAR + ".nieuw", "w", encoding="utf-8") as f:
            json.dump({"record": r}, f)
        os.replace(BEWAAR + ".nieuw", BEWAAR)
    except OSError:
        pass


def main():
    from app import App
    import pygame
    a = App(60)
    spel = Happie(lees_record())
    spel.geluid = maak_geluid(pygame)
    doek_klein, muren, pauze = pygame.Surface((320, 240)), spel.muren(pygame), False
    while a.open:
        knoppen = a.knoppen()
        if "start" in knoppen:
            if spel.fase == "uit":
                bewaar_record(spel.record)
                spel = Happie(spel.record)
                spel.geluid = maak_geluid(pygame)
            else:
                pauze = not pauze
        if "b" in knoppen and (pauze or spel.fase == "uit"):
            a.stop()
        if not pauze:
            spel.stap(a.dt, knoppen, a.vast)
        spel.teken(pygame, doek_klein, muren)
        d = a.doek
        if d.f == 1:
            a.beeld.blit(doek_klein, (d.ox, d.oy))
        else:
            a.beeld.blit(pygame.transform.scale(doek_klein, (320 * d.f, 240 * d.f)), (d.ox, d.oy))
        d.tekst(f"{spel.score}", 6, 3, 12, WIT, True)
        d.tekst(f"REC {max(spel.record, spel.score)}", 246, 3, 9, (200, 200, 210), True, "rechts")
        d.tekst("HAPPIE", 256, 22, 10, GEEL, True)
        d.tekst(f"LEVEL {spel.level}", 256, 40, 8, WIT, True)
        for i in range(max(0, spel.levens - 1)):
            pygame.draw.circle(a.beeld, GEEL, (d.ox + (262 + i * 14) * d.f, d.oy + 64 * d.f), 5 * d.f)
        for i, (naam, kleur) in enumerate(SPOOKJES):
            d.tekst(naam, 262, 88 + i * 14, 8, kleur, True)
        d.tekst("START", 256, 206, 8, (150, 150, 160), True)
        d.tekst("= pauze", 256, 218, 8, (150, 150, 160), True)
        if spel.tekst:
            d.blok(OX + 8 * T, OY + 14 * T - 1, 11 * T, T + 3, ZWART)
            d.tekst(spel.tekst, OX + W * T // 2, OY + 14 * T - 1, 10, GEEL, True, "midden")
        if spel.fase == "uit":
            d.blok(OX + 20, OY + 16 * T - 2, W * T - 40, 13, ZWART)
            d.tekst("START = opnieuw   B = stoppen", OX + W * T // 2, OY + 16 * T, 9, WIT, False, "midden")
        if pauze:
            d.blok(OX + 16, OY + 80, W * T - 32, 50, (20, 10, 40))
            d.tekst("PAUZE", OX + W * T // 2, OY + 86, 14, WIT, True, "midden")
            d.tekst("START = verder   B = stoppen", OX + W * T // 2, OY + 108, 9, GRIJS_, False, "midden")
        a.toon()
        if spel.fase == "uit" and spel.record > lees_record():
            bewaar_record(spel.record)
    bewaar_record(max(spel.record, spel.score) if spel.fase == "uit" else spel.record)


GRIJS_ = (170, 170, 180)

if __name__ == "__main__":
    main()

"""Tekenen op 320x240, netjes vergroot (2x) op een scherm van 640x480. Plat en vierkant."""
import math
import os
import pygame

HIER = os.path.dirname(os.path.abspath(__file__))
ZWART, WIT, GRIJS = (16, 16, 18), (244, 244, 240), (120, 120, 126)

ICONEN = {
    "verder": """
............
..##........
..####......
..######....
..########..
..##########
..##########
..########..
..######....
..####......
..##........
............""",
    "zoeken": """
............
...#####....
..##...##...
.##.....##..
.#.......#..
.#.......#..
.##.....##..
..##...###..
...########.
.........###
..........##
............""",
    "spellen": """
............
............
.##########.
############
##.####.#.##
#...##.#.#.#
##.####.#.##
############
############
###......###
.#........#.
............""",
    "browser": """
....####....
..##.##.##..
.#..#..#..#.
.#.#....#.#.
############
#..#....#..#
#..#....#..#
############
.#.#....#.#.
.#..#..#..#.
..##.##.##..
....####....""",
    "youtube": """
............
.##########.
############
####.#######
####..######
####...#####
####...#####
####..######
####.#######
############
.##########.
............""",
    "apps": """
............
...######...
...#....#...
.##########.
.##########.
.####..####.
.###....###.
.##......##.
.####..####.
.####..####.
.##########.
............""",
    "muziek": """
....########
....########
....#......#
....#......#
....#......#
....#......#
....#......#
....#......#
.####...####
#####..#####
#####..#####
.###....###.""",
    "instellingen": """
.....##.....
.#..####..#.
###########.
.##########.
..###..###..
####....####
####....####
..###..###..
.##########.
.###########
.#..####..#.
.....##.....""",
    "uit": """
.....##.....
.....##.....
..#..##..#..
.##..##..##.
##...##...##
##........##
##........##
##........##
.##......##.
..###..###..
...######...
....####....""",
}


class Doek:
    # thema: app-kleuren worden hier omgewisseld (gezet door ZAKBOY bij Instellingen > Kleuren)
    kleurmap = {}

    def __init__(self, scherm):
        self.s = scherm
        b, h = scherm.get_size()
        self.f = max(1, min(b // 320, h // 240))
        self.ox, self.oy = (b - 320 * self.f) // 2, (h - 240 * self.f) // 2
        self._letters, self._tekst = {}, {}

    def letter(self, maat, kop=False):
        k = (maat, kop)
        if k not in self._letters:
            pad = os.path.join(HIER, "Silkscreen-Bold.ttf") if kop else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            self._letters[k] = pygame.font.Font(pad if os.path.exists(pad) else None, maat * self.f)
        return self._letters[k]

    def vul(self, kleur):
        self.s.fill(kleur)

    def blok(self, x, y, b, h, kleur):
        kleur = Doek.kleurmap.get(tuple(kleur), kleur)
        f = self.f
        # afronden op de randen, zo ontstaan er bij schuiven geen kieren
        x0, y0, x1, y1 = round(x * f), round(y * f), round((x + b) * f), round((y + h) * f)
        pygame.draw.rect(self.s, kleur, (self.ox + x0, self.oy + y0, x1 - x0, y1 - y0))

    def breedte(self, t, maat, kop=False):
        return self.letter(maat, kop).size(t)[0] / self.f

    def knip(self, t, maat, breed, kop=False):
        if self.breedte(t, maat, kop) <= breed:
            return t
        while t and self.breedte(t + "...", maat, kop) > breed:
            t = t[:-1]
        return t + "..."

    def regels(self, t, maat, breed):
        """Knipt een lap tekst in regels die passen."""
        uit = [""]
        for w in t.split():
            if uit[-1] and self.breedte(uit[-1] + " " + w, maat) > breed:
                uit.append(w)
            else:
                uit[-1] = (uit[-1] + " " + w).strip()
        return uit

    def tekst(self, t, x, y, maat=11, kleur=WIT, kop=False, lijn="links"):
        if not t:
            return
        # tekst maken is het zwaarste werk van het menu: een keer doen en bewaren
        sleutel = (t, maat, kleur, kop)
        p = self._tekst.get(sleutel)
        if p is None:
            if len(self._tekst) > 250:
                self._tekst.clear()
            p = self._tekst[sleutel] = self.letter(maat, kop).render(t, not kop, kleur)
        x = self.ox + x * self.f
        x -= {"links": 0, "midden": p.get_width() // 2, "rechts": p.get_width()}[lijn]
        self.s.blit(p, (round(x), round(self.oy + y * self.f)))

    def ster(self, x, y, r, kleur):
        f = self.f
        pygame.draw.polygon(self.s, kleur, [(self.ox + (x + math.sin(i * math.pi / 5) * r * (0.42 if i % 2 else 1)) * f,
                                            self.oy + (y - math.cos(i * math.pi / 5) * r * (0.42 if i % 2 else 1)) * f) for i in range(10)])

    def icoon(self, naam, x, y, cel, kleur):
        for r, rij in enumerate(ICONEN[naam].strip("\n").split("\n")):
            begin = None
            for k, c in enumerate(rij + "."):
                if c == "#" and begin is None:
                    begin = k
                elif c != "#" and begin is not None:
                    self.blok(x + begin * cel, y + r * cel, (k - begin) * cel, cel, kleur)
                    begin = None

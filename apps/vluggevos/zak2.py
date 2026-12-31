"""Voor de grote nieuwe spellen (dec 2026): zak.py met gladde letters, gladde plaatjes, achtergronden en een beetje 3D.

self.plaat(d, sleutel, x, y, b, h, fn, draai=0, spiegel=False, schaal=1)   fn(v) tekent EEN keer op een groot vel, daarna is het een glad plaatje
self.achter(d, sleutel, fn)                                              fn(d) tekent EEN keer het hele scherm
Net als zak.py gaat dit bestand met elke app mee, zo werkt een app ook op een oudere ZAKBOY.
"""
from zak import *
from zak import D, Zak
import teken
import app as _app
from pygame import gfxdraw

LEX = os.path.join(teken.HIER, "Lexend-Bold.ttf")
NACHT = (18, 20, 34)


class Verf(D):
    """Een D op een los vel, zonder rand eromheen en met ronde hoeken."""

    def __init__(self, vel, f):
        self.s, self.f, self.ox, self.oy, self._letters, self._tekst = vel, f, 0, 0, {}, {}

    def bol(self, x, y, b, h, k):
        pygame.draw.ellipse(self.s, k, (round((x - b) * self.f), round((y - h) * self.f), round(2 * b * self.f), round(2 * h * self.f)))

    def vak(self, x, y, b, h, k, r=2):
        pygame.draw.rect(self.s, k, (round(x * self.f), round(y * self.f), round(b * self.f), round(h * self.f)), border_radius=round(r * self.f))

    def been(self, x1, y1, x2, y2, k, w):
        self.lijn(x1, y1, x2, y2, k, w)
        self.rond(x1, y1, w / 2, k)
        self.rond(x2, y2, w / 2, k)


class D2(D):
    def letter(self, maat, kop=False):
        if not os.path.exists(LEX):
            return super().letter(max(6, round(maat)), False)          # systeem 1.x: geen Lexend, en alleen hele maten
        if maat not in self._letters:
            self._letters[maat] = pygame.font.Font(LEX, max(6, round(maat * self.f * 0.95)))
        return self._letters[maat]

    def ster(self, x, y, r, kleur):
        """Ook hier, want systeem 1.x heeft hem nog niet."""
        self.vlak([(x + math.sin(i * math.pi / 5) * r * (0.42 if i % 2 else 1), y - math.cos(i * math.pi / 5) * r * (0.42 if i % 2 else 1)) for i in range(10)], kleur)

    def tekst(self, t, x, y, maat=11, kleur=WIT, kop=False, lijn="links"):
        super().tekst(t, x, y, maat, kleur, False, lijn)

    def schim(self, t, x, y, maat, kleur=WIT, lijn="midden"):
        """Tekst met een donker randje: leesbaar op elke achtergrond."""
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            self.tekst(t, x + a * 0.8, y + b * 0.8, maat, NACHT, lijn=lijn)
        self.tekst(t, x, y, maat, kleur, lijn=lijn)

    grof = False                 # True = geen gladde randen: scheelt rekenwerk als de case het niet bijhoudt

    def glad(self, x, y, r, k):
        """Een bol met een gladde rand."""
        p, r = self.p(x, y), max(1, round(r * self.f))
        if -r < p[0] < 9999 and -r < p[1] < 9999:
            if not self.grof:
                gfxdraw.aacircle(self.s, *p, r, k)
            gfxdraw.filled_circle(self.s, *p, r, k)

    def vlak(self, punten, k):
        """Een vorm met een gladde rand."""
        q = [self.p(*p) for p in punten]
        if any(abs(a) > 9000 or abs(b) > 9000 for a, b in q):
            return
        gfxdraw.filled_polygon(self.s, q, k)
        if not self.grof:
            gfxdraw.aapolygon(self.s, q, k)

    def been(self, x1, y1, x2, y2, k, w):
        """Een dikke streep met ronde uiteinden."""
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 0.1:
            a, b = (y1 - y2) / L * w / 2, (x2 - x1) / L * w / 2
            self.vlak([(x1 + a, y1 + b), (x2 + a, y2 + b), (x2 - a, y2 - b), (x1 - a, y1 - b)], k)
        self.glad(x1, y1, w / 2, k)
        self.glad(x2, y2, w / 2, k)

    def verloop(self, y, h, boven, onder):
        n = max(1, round(h * self.f))
        for i in range(n):
            pygame.draw.rect(self.s, meng(boven, onder, i / n), (self.ox, self.oy + round(y * self.f) + i, 320 * self.f, 1))

    def meter(self, x, y, b, h, deel, k):
        self.blok(x, y, b, h, NACHT)
        self.blok(x + 1, y + 1, (b - 2) * klem(deel, 0, 1), h - 2, k)

    def hart(self, x, y, m, k):
        self.glad(x - m * 0.45, y - m * 0.2, m * 0.52, k)
        self.glad(x + m * 0.45, y - m * 0.2, m * 0.52, k)
        self.vlak([(x - m * 0.95, y), (x + m * 0.95, y), (x, y + m)], k)


class Zak2(Zak):
    def __init__(self, beelden=30):
        self._kast, self._vellen, self._gem, self._sinds = {}, {}, 0, 0
        super().__init__(beelden)
        self.doek = D2(self.beeld)

    @property
    def zuinig(self):
        return self.doek.grof if isinstance(self.doek, D2) else False

    def tik(self, dt, nieuw, vast=()):
        """Houdt bij of de case het bijhoudt. Twee seconden te traag: dan voortaan zonder gladde randen tekenen."""
        if self.modus == "spel":
            self._gem += (dt - self._gem) * 0.05
            self._sinds = self._sinds + dt if self._gem > 1.3 / self.beelden else 0
            if self._sinds > 2 and isinstance(self.doek, D2):
                self.doek.grof = True
        super().tik(dt, nieuw, vast)

    def beeld_nu(self):
        if not isinstance(self.doek, D2):
            self.doek = D2(self.beeld)
        super().beeld_nu()

    def plaat(self, d, sleutel, x, y, b, h, fn, draai=0, spiegel=False, schaal=1):
        """x, y = het midden. draai in graden (met de klok mee)."""
        draai = round(draai / 6) * 6 % 360
        maat = max(1, round(schaal * b * d.f)), max(1, round(schaal * h * d.f))
        k = (sleutel, draai, spiegel, maat)
        p = self._kast.get(k)
        if p is None:
            basis = self._kast.get((sleutel, d.f))
            if basis is None:
                basis = pygame.Surface((b * d.f * 3, h * d.f * 3), pygame.SRCALPHA)
                basis.fill((*NACHT, 0))
                fn(Verf(basis, d.f * 3))
                if len(self._kast) > 900:
                    self._kast.clear()
                self._kast[(sleutel, d.f)] = basis
            p = pygame.transform.smoothscale(basis, maat)
            if spiegel:
                p = pygame.transform.flip(p, True, False)
            if draai:
                p = pygame.transform.rotozoom(p, -draai, 1)
            if pygame.display.get_surface():
                p = p.convert_alpha()
            self._kast[k] = p
        d.s.blit(p, (round(d.ox + x * d.f - p.get_width() / 2), round(d.oy + y * d.f - p.get_height() / 2)))

    def achter(self, d, sleutel, fn, x=0):
        """Een heel scherm, een keer getekend. x schuift hem opzij (loopt rond)."""
        v = self._vellen.get(sleutel)
        if v is None or v.get_size() != d.s.get_size():
            if len(self._vellen) > 5:
                self._vellen.clear()
            v = pygame.Surface(d.s.get_size())
            e = D2(v)
            fn(e)
            self._vellen[sleutel] = v = v.convert() if pygame.display.get_surface() else v
        B = 320 * d.f
        s = round(x * d.f) % B
        d.s.blit(v, (d.ox - s, 0), (d.ox, 0, B, v.get_height()) if d.ox else None)
        if s:
            d.s.blit(v, (d.ox + B - s, 0), (d.ox, 0, B, v.get_height()) if d.ox else None)

    def spetters(self, d, cx=0, cy=0):
        for v in self.vonken:
            d.glad(v[0] - cx, v[1] - cy, 0.8 + v[4] * 2.4, v[5])


# --- 3D: losse vlakken, plat gekleurd. Een model = (punten, [(kleur, i, j, k, ...)]) met de vlakken tegen de klok in, van buiten gezien.
def doos3(b, h, l, k, y=0, z=0, x=0, k2=None):
    """Een doos van b breed, h hoog, l lang; y = onderkant."""
    p = [(x + a * b / 2, y + c * h, z + e * l / 2) for e in (-1, 1) for c in (0, 1) for a in (-1, 1)]
    k2 = k2 or k
    return p, [(k, 0, 2, 3, 1), (k, 5, 7, 6, 4), (k, 4, 6, 2, 0), (k, 1, 3, 7, 5), (k2, 2, 6, 7, 3), (meng(k, ZWART, 0.5), 4, 0, 1, 5)]


def samen3(*modellen):
    p, v = [], []
    for q, w in modellen:
        n = len(p)
        p += q
        v += [(f[0], *(i + n for i in f[1:])) for f in w]
    return p, v


class Oog:
    """Een camera. y is omhoog, z is vooruit (bij h = 0)."""

    def __init__(self, foc=220, mx=160, my=110):
        self.foc, self.mx, self.my = foc, mx, my
        self.zet(0, 0, 0, 0)

    def zet(self, x, y, z, h, kantel=0):
        self.x, self.y, self.z, self.c, self.s, self.kc, self.ks = x, y, z, math.cos(h), math.sin(h), math.cos(kantel), math.sin(kantel)

    def punt(self, x, y, z):
        """Naar (sx, sy, diepte), of None achter de camera."""
        x, y, z = x - self.x, y - self.y, z - self.z
        x, z = x * self.c - z * self.s, x * self.s + z * self.c
        if z < 1:
            return None
        k = self.foc / z
        a, b = x * k, -y * k
        return self.mx + a * self.kc - b * self.ks, self.my + a * self.ks + b * self.kc, z

    def model(self, d, m, x, y, z, h=0, rol=0, s=1, mist=None, stamp=0, flits=False):
        """h = draaien om de as omhoog, rol = om de as vooruit, stamp = neus op of neer."""
        c, q, rc, rs, tc, ts = math.cos(h), math.sin(h), math.cos(rol), math.sin(rol), math.cos(stamp), math.sin(stamp)
        w = []
        for a, b, e in m[0]:
            a, b = (a * rc - b * rs) * s, (a * rs + b * rc) * s
            e *= s
            b, e = b * tc - e * ts, b * ts + e * tc
            w.append((x + a * c + e * q, y + b, z - a * q + e * c))
        p = [self.punt(*v) for v in w]
        uit = []
        for f in m[1]:
            u = [p[i] for i in f[1:]]
            if None in u:
                continue
            (ax, ay, _), (bx, by, _), (cx, cy, _) = u[:3]
            if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) <= 0:
                continue
            A, B_, C = w[f[1]], w[f[2]], w[f[3]]
            n = ((B_[1] - A[1]) * (C[2] - A[2]) - (B_[2] - A[2]) * (C[1] - A[1]), (B_[2] - A[2]) * (C[0] - A[0]) - (B_[0] - A[0]) * (C[2] - A[2]), (B_[0] - A[0]) * (C[1] - A[1]) - (B_[1] - A[1]) * (C[0] - A[0]))
            L = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1
            li = 0.72 + 0.32 * (n[0] * 0.35 + n[1] * 0.8 - n[2] * 0.48) / L
            k = WIT if flits else tuple(int(klem(v * li, 0, 255)) for v in f[0])
            dz = sum(v[2] for v in u) / len(u)
            if mist:
                k = meng(k, mist[0], klem((dz - mist[1]) / (mist[2] - mist[1]), 0, 0.6))
            uit.append((dz, u, k))
        uit.sort(key=lambda v: -v[0])
        for _, u, k in uit:
            if all(-900 < v[0] < 1300 and -900 < v[1] < 1200 for v in u):
                d.vlak([(v[0], v[1]) for v in u], k)

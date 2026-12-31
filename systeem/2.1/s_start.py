"""Het startscherm in 3D, overal in dezelfde donkere kleur: een draaiende rij spelldoosjes op een vloer (waar je mee bezig was, sterren, grote games), met de tegels van het
menu als blokken ervoor. De rij loopt rond. Hoe een doos getekend wordt staat in doos.py en ui.py."""
from basis import B, HULP_Y, KLEUR, RAND, Scherm, TEGELS, leesbaar, op, WIT
from doos import CX
from ui import Ui, feller
from spelletjes import ALLE

NAAM_Y, TEGEL, TEGEL_Y, SCHUIF = 272, 52, 384, 0.2


class Rij(Scherm):
    """Een draaiende rij 3D-doosjes (start en Grote games). Zet self.kaarten, en wijs met _schuif(n=...) een andere aan."""

    def __init__(self, os_):
        super().__init__(os_)
        self.n, self.kaarten = 0, []
        self.plek = self.van = self.weg = 0.0
        self.tijd = 1.0                              # 0..1: hoe ver het schuiven is

    @property
    def rond(self):
        """Loopt de rij rond? Met minder dan vijf kaarten zou je dezelfde twee keer zien."""
        return len(self.kaarten) >= 5

    def _schuif(self, **wat):
        self.van = self.plek
        for k, v in wat.items():
            setattr(self, k, v)
        half = len(self.kaarten) / 2         # de rij loopt rond: neem de kortste weg
        self.weg = (self.n - self.plek + half) % len(self.kaarten) - half if self.rond else self.n - self.plek
        self.tijd = 0.0

    @property
    def beweegt(self):
        return self.tijd < 1

    def _schuif_tik(self, dt):
        if self.tijd < 1:
            self.tijd = min(1.0, self.tijd + dt / SCHUIF)
            zacht = 1 - (1 - self.tijd) ** 3
            self.plek = self.van + self.weg * zacht if self.tijd < 1 else float(self.n)

    def _sta_op(self, n):
        self.n, self.plek, self.van, self.tijd = n, float(n), float(n), 1.0

    def plaatje(self, d):
        if d["soort"] == "tegel":
            return dict(naam=d["naam"], kleur=leesbaar(KLEUR[d.get("kleur", d["id"])]), figuur=d.get("figuur", d["id"]))
        return self.os.plaatje(d)

    def teken_rij(self, u):
        """Van achteren naar voren, eerst alle schaduwen."""
        dicht, tal = round(self.plek), len(self.kaarten)
        rij = sorted((i - self.plek for i in range(dicht - 3, dicht + 4) if abs(i - self.plek) < 2.95 and (self.rond or 0 <= i < tal)), key=lambda t: -abs(t))
        for t in rij:
            u.schaduw(t)
        for t in rij:
            d = self.kaarten[round(t + self.plek) % tal]
            u.zet_doos(self.plaatje(d), t, self.os.sleutel_van(d) in self.os.inst["fav"])


class Start(Rij):
    def __init__(self, os_):
        super().__init__(os_)
        self.vak, self.t = 0, 0                      # vak 0 = de plaatjes, 1 = de tegels
        self.pc, self.gedrukt = None, False
        self.bij()

    # --- wat er in de rij staat
    def _maak(self):
        o, uit, had = self.os, [], set()

        def erbij(d):
            s = o.sleutel_van(d)
            if s and s not in had and o.ding_goed(d):
                had.add(s)
                uit.append(d)
        for d in ([o.inst["laatst"]] if o.inst["laatst"] else []) + o.inst["recent"][:8]:
            erbij(d)
        for s in o.inst["fav"][:20]:
            erbij(o.ding_van_sleutel(s))
        for g in o.stroom.games[:6]:
            erbij({"soort": "pc", "naam": g["naam"], "id": g["id"]})
        if len(uit) < 4:                             # nog bijna leeg: dan staan de eigen spelletjes er
            for s in ALLE:
                erbij({"soort": "eigen", "naam": s.naam})
        if not o.stroom.games:
            uit.append({"soort": "tegel", "id": "groot", "naam": "Grote games"})
        uit.append({"soort": "tegel", "id": "winkel", "naam": "Meer spellen"})
        return uit

    def bij(self):
        """De rij opnieuw maken; je blijft staan op wat je gekozen had."""
        wie = self.os.sleutel_van(self.kaarten[self.n]) if self.kaarten else None
        self.pc = [g["id"] for g in self.os.stroom.games]
        self.kaarten = self._maak()
        self._sta_op(next((i for i, d in enumerate(self.kaarten) if self.os.sleutel_van(d) == wie), min(self.n, len(self.kaarten) - 1)))

    def vooraan(self):
        self.vak, self.n = 0, 0
        self.bij()
        self._sta_op(0)

    @property
    def ding(self):
        return self.kaarten[self.n]

    @property
    def hulp(self):
        if self.vak:
            return [("a", "Open"), ("<>", "Kies"), ("^v", "Naar je spellen")]
        d = self.ding
        s = self.os.sleutel_van(d) if d["soort"] in ("spel", "app", "eigen", "pc") else None
        return [("a", self.os.doe_woord(d)), ("x", "Opties" if self._opties(d) else ""),
                ("y", "" if not s else "Ster weg" if s in self.os.inst["fav"] else "Ster"), ("^v", "Menu")]

    def _opties(self, d):
        return d["soort"] == "spel" and (self.os.stand_van(d, "auto") or self.os.stand_van(d))

    # --- knoppen
    def toets(self, k):
        naar, self.gedrukt = {"links": -1, "rechts": 1}.get(k), True
        if k in ("op", "neer"):
            self._schuif(vak=1 - self.vak)
        elif self.vak:
            if naar:
                self._schuif(t=(self.t + naar) % len(TEGELS))
            elif k in ("l", "r"):
                self._schuif(t=0 if k == "l" else len(TEGELS) - 1)
            elif k in ("a", "start"):
                self.os.open(TEGELS[self.t][0])
            elif k == "b":
                self._schuif(vak=0)
        elif naar or k in ("l", "r"):
            self._schuif(n=(self.n + (naar or (-3 if k == "l" else 3))) % len(self.kaarten))
        elif k in ("a", "start"):
            d = self.ding
            self.os.open(d["id"]) if d["soort"] == "tegel" else self.os.start_ding(d, verder=True)
        elif k == "x" and self._opties(self.ding):
            self.os.snelmenu(self.ding)
        elif k == "y":
            s = self.os.sleutel_van(self.ding)
            if self.ding["soort"] in ("spel", "app", "eigen", "pc"):
                fav = self.os.inst["fav"]
                fav.remove(s) if s in fav else fav.append(s)
                self.os.inst.bewaar()
        elif k == "b":
            self._schuif(n=0)

    def tik(self, dt, knoppen):
        if self.pc != [g["id"] for g in self.os.stroom.games]:
            self.bij()
            if not self.gedrukt:             # net aangezet: de pc-spellen komen iets later binnen, en waar je mee bezig was hoort vooraan
                self._sta_op(0)
        super().tik(dt, knoppen)
        self._schuif_tik(dt)

    # --- tekenen
    def teken(self, u):
        doel, w = u.vlak(None), WIT
        u.achtergrond(doel)
        # bovenregel
        u.tekst("ZAKBOY", RAND, 0, 22, w, True, hoog=44)
        x = B - RAND
        if self.os.klok:
            x -= u.tekst(self.os.klok, x, 0, 20, w, True, "rechts", hoog=44) + 14
        x -= 24
        u.icoon("wifi" if self.os.wifi else "geen_wifi", x, 10, 24, w)
        if self.os.accu:
            x -= 40
            u.icoon("accu", x, 8, 28, w)
            u.tekst("Batterij bijna leeg", x - 8, 0, 18, w, lijn="rechts", hoog=44)
        self.teken_rij(u)
        # naam en uitleg
        if self.vak:
            _, naam, _, uitleg = TEGELS[self.t]
        else:
            naam, uitleg = self.ding["naam"], self.os.uitleg(self.ding)
        u.tekst(naam, CX, NAAM_Y, 34, w, True, "midden", breed=B - 2 * RAND)
        u.tekst(uitleg, CX, NAAM_Y + 42, 22, w, lijn="midden", breed=B - 2 * RAND)
        # de tegels: blokken op een rij; de gekozen komt omhoog in de felle kleur
        u.tegels3d([t[0] for t in TEGELS], RAND, TEGEL_Y, TEGEL + 8, TEGEL, feller(doel, 2.9))
        if self.vak:
            u.tegel3d(self.t, TEGELS[self.t][0], RAND + self.t * (TEGEL + 8) - 5, TEGEL_Y - 10, TEGEL + 10, Ui.accent)
        u.hulp(self.hulp, doel)


assert TEGEL_Y + TEGEL < HULP_Y

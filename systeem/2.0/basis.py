"""Wat alle schermen van ZAKBOY OS 2.0 delen: instellingen, kleuren, bestanden zoeken en de schermklassen. Tekenen: zie ui.py.

EEN SCHERM MAKEN
    class Mijn(Scherm):
        titel, kleur = "Mijn", KLEUR["apps"]
        hulp = [("a", "Kies"), ("b", "Terug")]      # mag ook een @property zijn; alleen knoppen die echt iets doen
        def toets(self, k): ...                     # op neer links rechts a b x y l r select start ; b doet vanzelf os.terug()
        def teken(self, u):
            k = self.balk(u)                        # vult het scherm, zet titel + klok + hulpregel; k = het vlak (kleur)
            u.tekst("Hallo", 24, 80, 26, op(k))     # tussen y = 60 en 436
    self.os.duw(Mijn(self.os))  ;  self.os.terug()

    Tekenen gebeurt ALLEEN als er iets verandert: na een knop, als een veld van het scherm (self.iets) verandert, als er een plaatje klaar is,
    of als de klok, wifi of muziek verandert. Een draad hoeft dus niets te melden: zet gewoon self.iets = ... (een heel nieuwe lijst, of een
    lijst die langer of korter wordt, ziet hij; een waarde diep in dezelfde lijst niet).
    beweegt = True   elk beeld tekenen (60 per seconde): alleen zolang er echt iets schuift
    wakker = True    er is een draad bezig: 6 keer per seconde tekenen, os.tel loopt dan op (voor u.bezig en u.staat(tel=...))
    stil = ("klok",) velden die geen nieuw beeld waard zijn

    Lijst(Scherm)    maak() -> rijen, elke rij een tuple met de naam vooraan ; kies(rij) ; rechts_van(rij) -> kort woord rechts in de rij
                     kant(rij) -> None of dict(plaat=<plaatje, zie ui.py>, kop="...", tekst="...", ster=False) voor de rechterkant
                     icoon(rij) -> naam van een icoon links ; sleutel(rij) + ster() + fav_eerst(rijen) voor favorieten
                     leeg = "Kop\nuitleg" als er geen rijen zijn (leeg_icoon erbij; wakker = True laat blokjes lopen)
                     melding = "..." zet een strook onderin ; hij verdwijnt bij de volgende knop
    Bericht(os, titel, tekst, kleur=None, icoon="info")
    Vraag(os, titel, tekst, ja, nee=None, ja_woord="Ja", nee_woord="Nee", kleur=None, icoon=None)     A = ja() , B = nee()
"""
import json
import os
import re
import subprocess
import sys
import threading

from themas import THEMAS
from ui import Ui, B, H, RAND, HULP_Y, KANT, WIT, ZWART, contrast, donker, leesbaar, meng, op      # noqa: F401  (schermen halen ze hier)

HIER = os.path.dirname(os.path.abspath(__file__))
PROEF = "--proef" in sys.argv
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
THUIS = os.path.expanduser("~/.config/zakboy")
BEWAAR = os.path.join(THUIS, "instellingen.json")
THEMA = os.path.join(HIER, "thema.ogg")
CORES = "/usr/lib/aarch64-linux-gnu/libretro"
PYTHON = "/usr/bin/python3"

SYSTEMEN = {    # map: (kort, core, bestanden, kleur, hele naam)
    "gb": ("GB", "gambatte", (".gb",), (92, 122, 36), "Game Boy"),
    "gbc": ("GBC", "gambatte", (".gbc",), (150, 80, 200), "Game Boy Color"),
    "gba": ("GBA", "mgba", (".gba",), (80, 90, 210), "Game Boy Advance"),
    "nes": ("NES", "nestopia", (".nes",), (210, 60, 60), "NES"),
    "snes": ("SNES", "snes9x", (".sfc", ".smc"), (110, 110, 134), "Super Nintendo"),
    # deze twee komen uit de winkel (app ps1 en md); hun bestanden (.bin, .iso) tellen alleen in hun eigen map, zie systeem_van
    "ps1": ("PS1", "pcsx_rearmed", (".cue", ".chd", ".pbp", ".m3u", ".img", ".iso", ".bin", ".exe"), (52, 60, 128), "PlayStation"),
    "md": ("MD", "picodrive", (".md", ".gen", ".smd", ".bin", ".sms", ".gg", ".68k"), (150, 34, 44), "Mega Drive"),
}
UIT_WINKEL = ("ps1", "md")
# de tegels op het startscherm: (id = ook het icoon, naam, kleur, uitleg)
TEGELS = [
    ("spellen", "Spellen", (214, 58, 54), "Alles wat op je case staat"),
    ("groot", "Grote games", (76, 60, 214), "Je pc speelt, jij hebt de knoppen"),
    ("winkel", "Winkel", (246, 190, 40), "Nieuwe spellen en apps halen"),
    ("apps", "Apps", (14, 124, 134), "Wat je uit de winkel hebt"),
    ("youtube", "YouTube", (150, 48, 160), "Filmpjes kijken"),
    ("muziek", "Muziek", (240, 124, 40), "Je eigen muziek"),
    ("browser", "Browser", (32, 104, 196), "Het internet op"),
    ("zoeken", "Zoeken", (200, 58, 118), "Vind een spel, app of liedje"),
    ("instellingen", "Instellingen", (34, 130, 80), "Geluid, wifi en kleuren"),
    ("uit", "Uitzetten", (62, 62, 72), "Tot de volgende keer"),
]
KLEUR = {t[0]: t[2] for t in TEGELS}


def zet_thema(naam):
    Ui.menu, Ui.accent = THEMAS.get(naam, THEMAS["Origineel"])


def lees(pad, anders="?"):
    try:
        with open(pad) as f:
            return f.read().strip("\0\n ")
    except OSError:
        return anders


def draai(opdracht, wacht=20):
    """Voert een opdracht uit en geeft (gelukt, tekst)."""
    try:
        p = subprocess.run(opdracht, capture_output=True, text=True, timeout=wacht)
        return p.returncode == 0, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as fout:
        return False, str(fout)


_schrijf_slot = threading.Lock()


def schrijf_veilig(pad, tekst):
    """Eerst ernaast schrijven, dan omwisselen: stroom eraf halverwege maakt niets stuk. Een draad tegelijk, anders pakken ze elkaars .nieuw af."""
    with _schrijf_slot:
        os.makedirs(os.path.dirname(pad), exist_ok=True)
        with open(pad + ".nieuw", "w", encoding="utf-8") as f:
            f.write(tekst)
            f.flush()
            os.fsync(f.fileno())
        os.replace(pad + ".nieuw", pad)


def snelheid():
    return int(lees("/sys/devices/system/cpu/cpufreq/policy0/scaling_cur_freq", "0") or 0) // 1000


def accu_laag():
    """De case kan zijn accu niet meten. Wat de Pi wel merkt: te weinig spanning (get_throttled, bit 0 = nu)."""
    try:
        return bool(int(lees("/sys/devices/platform/soc/soc:firmware/get_throttled", "0"), 16) & 1)
    except ValueError:
        return False


class Instellingen(dict):
    def __init__(self):
        super().__init__(volume=70, draai=None, scores={}, menumuziek=True, gezocht=[], thema="Origineel", klok=True, intro=True, laatst=None, fav=[], recent=[])
        try:
            with open(BEWAAR, encoding="utf-8") as f:
                ruw = json.load(f)
            for k, v in ruw.items():         # een rare waarde in het bestand mag het menu nooit slopen
                if isinstance(self.get(k), (dict, list)) and not isinstance(v, type(self[k])):
                    continue
                self[k] = v
        except (OSError, ValueError, AttributeError):
            pass

    def bewaar(self):
        try:
            schrijf_veilig(BEWAAR, json.dumps(self))
        except OSError as fout:              # volle of kapotte kaart: gewoon doorspelen
            print("bewaren lukt niet:", fout, flush=True)


def nette_naam(stam):
    return re.sub(r"\s*[\(\[].*?[\)\]]", "", stam).replace("_", " ").strip() or stam


def core_pad(s):
    """De emulator van een systeem: van de kaart zelf, of uit de app die je in de winkel haalde."""
    naam = SYSTEMEN[s][1] + "_libretro.so"
    return os.path.expanduser(f"~/.local/share/zakboy-apps/{s}/{s}/{naam}") if s in UIT_WINKEL else f"{CORES}/{naam}"


def kan_spelen(s):
    return s in SYSTEMEN and (s not in UIT_WINKEL or os.path.isfile(core_pad(s)))


def systeem_van(deel, naam):
    """Bij welk systeem hoort een bestand? deel = de eerste map onder ZAKBOY > spellen. None = geen spel."""
    ext = os.path.splitext(naam)[1].lower()
    if deel in UIT_WINKEL:
        return deel if ext in SYSTEMEN[deel][2] else None
    return next((k for k, v in SYSTEMEN.items() if k not in UIT_WINKEL and ext in v[2]), deel if ext == ".zip" and deel in SYSTEMEN else None)


def _hoort_bij(map_, namen):
    """De losse stukken van een schijf: wat er in een .cue of .m3u genoemd wordt, is zelf geen spel."""
    weg = set()
    for n in namen:
        if n.lower().endswith((".cue", ".m3u")) and n[0] != ".":
            try:
                with open(os.path.join(map_, n), encoding="utf-8", errors="replace") as f:
                    t = f.read(20000)
            except OSError:
                continue
            weg.update(re.findall(r'FILE\s+"([^"]+)"', t, re.I) if n.lower().endswith(".cue") else (r.strip() for r in t.splitlines() if r.strip() and r[0] != "#"))
    return {os.path.normcase(os.path.normpath(os.path.join(map_, w))) for w in weg}


def zoek_spellen():
    """[(naam, systeem, pad)] van alles in ZAKBOY > spellen"""
    uit, weg, kan = [], set(), {s: kan_spelen(s) for s in SYSTEMEN}
    wortel = os.path.join(DATA, "spellen")
    for map_, _, namen in os.walk(wortel):
        deel = os.path.relpath(map_, wortel).split(os.sep)[0].lower()
        if deel == "ps1" and kan["ps1"]:
            weg |= _hoort_bij(map_, namen)
        for n in namen:
            s = None if n.startswith(".") else systeem_van(deel, n)
            if s and kan[s]:
                uit.append((nette_naam(os.path.splitext(n)[0]), s, os.path.join(map_, n)))
    return sorted((r for r in uit if os.path.normcase(r[2]) not in weg), key=lambda x: x[0].lower())


def zoek_muziek():
    uit = []
    for map_, _, namen in os.walk(os.path.join(DATA, "muziek")):
        uit += [os.path.join(map_, n) for n in namen if n.lower().endswith((".mp3", ".ogg", ".wav", ".flac")) and n[0] != "."]
    return sorted(uit, key=str.lower)


def deel_pad(pad):
    """Een bestand op de kaart, zoals hij in de instellingen staat: vanaf ZAKBOY en met gewone schuine strepen."""
    return os.path.relpath(pad, DATA).replace(os.sep, "/")


def groep_van(a):
    """De soort van een app in de winkel: Puzzel, Actie, Handig..."""
    g = a.get("groep")
    return g[:16] if isinstance(g, str) and g else "Retro" if a["soort"] == "spel" else "Online" if a["soort"] == "site" else "Overig"


class GeenStroom:
    """Staat er in voor stroom.Stroom zolang die er niet is, of als hij niet wil starten. Zie bouw/plan-2.0.md voor wat hij kan."""
    pc, stand, tekst, pin, games, motor_app, laatste = None, "geen_motor", "Haal eerst de app Mijn pc.", None, [], "mijn-pc", None
    PROFIELEN = {}

    def _niets(self, *a, **k):
        pass
    zoek = koppel = stop_koppelen = ververs = wek = vergeet = zet_profiel = _niets

    def opdracht(self, game, stand="gewoon"):
        return []

    def profiel(self, game):
        return ""


# --- schermen --------------------------------------------------------------
class Scherm:
    """Een laag in het menu. toets() krijgt de knoppen, teken() tekent op 640x480 (zie ui.py)."""
    kleur, titel, hulp = (62, 62, 72), "", [("a", "Kies"), ("b", "Terug")]
    beweegt = wakker = False
    stil = ()

    def __init__(self, os_):
        self.os = os_

    def toets(self, k):
        if k == "b":
            self.os.terug()

    def tik(self, dt, knoppen):
        for k in knoppen:
            if self.os.stapel[-1] is not self:
                break
            self.toets(k)

    def handtekening(self):
        """Verandert deze, dan wordt er opnieuw getekend."""
        return [(k, v if isinstance(v, (int, float, str, tuple, type(None))) else (id(v), len(v) if hasattr(v, "__len__") else 0))
                for k, v in list(self.__dict__.items()) if k not in self.stil]

    def balk(self, u, titel=None):
        k = u.vlak(self.kleur)
        u.vul(k)
        u.balk(titel or self.titel, k, self.os.klok, self.os.wifi, self.os.accu)
        u.hulp(self.hulp, k)
        return k


class Lijst(Scherm):
    leeg, leeg_icoon, melding, zie, hoog, top = "Hier is nog niets", None, "", 8, 46, 62

    def boven(self, u, k):
        """Voor een strook boven de rijen (zet dan ook top en zie)."""

    def __init__(self, os_):
        super().__init__(os_)
        self.n, self.van = 0, 0
        self.rijen = self.maak()

    def maak(self):
        return []

    def kies(self, rij):
        pass

    def rechts_van(self, rij):
        return ""

    def icoon(self, rij):
        return "ster" if self.sleutel(rij) in self.os.inst["fav"] and self.sleutel(rij) else None

    def kant(self, rij):
        return None

    @property
    def rij(self):
        """De rij waar je op staat, of None."""
        return self.rijen[min(self.n, len(self.rijen) - 1)] if self.rijen else None

    def toets(self, k):
        self.melding = ""
        if k in ("op", "neer", "l", "r") and self.rijen:
            stap = {"op": -1, "neer": 1, "l": -self.zie, "r": self.zie}[k]
            doel = self.n + stap
            self.n = doel % len(self.rijen) if abs(stap) == 1 else max(0, min(len(self.rijen) - 1, doel))
        elif k in ("a", "start") and self.rijen:
            self.kies(self.rij)
        else:
            super().toets(k)

    def sleutel(self, rij):
        """Waaraan een favoriet te herkennen is; None = kan geen favoriet zijn."""

    def ster(self):
        """Y: ster erop of eraf. Favorieten staan bovenaan, ook op het startscherm."""
        wie = self.sleutel(self.rij) if self.rijen else None
        if not wie:
            return
        fav = self.os.inst["fav"]
        fav.remove(wie) if wie in fav else fav.append(wie)
        self.os.inst.bewaar()
        self.rijen = self.maak()
        self.n = next((i for i, r in enumerate(self.rijen) if self.sleutel(r) == wie), 0)

    def fav_eerst(self, rijen):
        return sorted(rijen, key=lambda r: self.sleutel(r) not in self.os.inst["fav"])

    def teken(self, u):
        k, rijen = self.balk(u), self.rijen          # een draad kan self.rijen net verwisselen
        self.boven(u, k)
        if not rijen:
            kop, _, tekst = self.leeg.partition("\n")
            u.staat(self.leeg_icoon, kop, tekst, k, self.os.tel if self.wakker else None)
        else:
            self.n = min(self.n, len(rijen) - 1)
            self.van = max(0, min(self.van, self.n, len(rijen) - self.zie), self.n - self.zie + 1)
            kant = self.kant(rijen[self.n])
            b = 372 if kant else B - 24
            for i, rij in enumerate(rijen[self.van:self.van + self.zie]):
                u.rij(12, self.top + i * self.hoog, b - 6, self.hoog, rij[0], k, i + self.van == self.n, self.rechts_van(rij), self.icoon(rij))
            u.schuif(12 + b, self.top, self.zie * self.hoog, self.van, self.zie, len(rijen), k)
            if kant:
                self.teken_kant(u, kant, k)
        if self.melding:
            u.melding(self.melding, k)

    def teken_kant(self, u, kant, k, x=400):
        """Rechts: het plaatje, de hele naam en een paar woorden uitleg."""
        y = self.top
        if kant.get("plaat"):
            u.zet_kant(dict(kant["plaat"], kaal=True), x, y)
            y += KANT + 12
        if kant.get("kop"):
            y = u.lap(kant["kop"], x, y, KANT, 22, op(k), 2, True) + 2
        if kant.get("tekst"):
            u.lap_past(kant["tekst"], x, y, KANT, HULP_Y - 8 - y, op(k))


class Bericht(Scherm):
    """meer = regels voor wie ZAKBOY maakt (Engels, uit een logboek): die staan achter X."""
    kleur = KLEUR["spellen"]

    def __init__(self, os_, titel, tekst, kleur=None, icoon="info", meer=""):
        super().__init__(os_)
        self.titel, self.tekst, self.kleur, self.icoon, self.meer, self.toon_meer = titel, tekst, kleur or self.kleur, icoon, meer, False

    @property
    def hulp(self):
        return [("a", "Goed"), ("x", "" if not self.meer else "Minder" if self.toon_meer else "Meer")]

    def toets(self, k):
        if k == "x" and self.meer:
            self.toon_meer = not self.toon_meer
        elif k in ("a", "b", "start"):
            self.os.terug()

    def teken(self, u):
        k = self.balk(u)
        if self.toon_meer:
            y = u.lap("Dit is voor wie ZAKBOY maakt. Maak er een foto van als het vaker gebeurt.", RAND, 72, B - 2 * RAND, 22, op(k), 3) + 10
            return u.lap(self.meer, RAND, y, B - 2 * RAND, 20, op(k), int((HULP_Y - 8 - y) // 26))
        u.icoon(self.icoon, RAND, 84, 72, op(k))
        u.lap(self.tekst, RAND, 176, B - 2 * RAND, 24, op(k), 8)


class Vraag(Scherm):
    """Ja of nee. A = ja, B = nee; er is geen 'gekozen' knop, dus je kunt niet per ongeluk de verkeerde hebben staan."""

    def __init__(self, os_, titel, tekst, ja, nee=None, ja_woord="Ja", nee_woord="Nee", kleur=None, icoon=None):
        super().__init__(os_)
        self.titel, self.tekst, self.ja, self.nee, self.woorden = titel, tekst, ja, nee, (ja_woord, nee_woord)
        self.kleur, self.icoon = kleur or self.kleur, icoon
        self.hulp = [("a", ja_woord), ("b", nee_woord)]

    def toets(self, k):
        if k in ("a", "b"):
            self.os.terug()
            doe = self.ja if k == "a" else self.nee
            if doe:
                doe()

    def teken(self, u):
        k, y = self.balk(u), 84
        if self.icoon:
            u.icoon(self.icoon, RAND, y, 72, op(k))
            y += 92
        kop, _, rest = self.tekst.partition("\n")
        y = u.lap(kop, RAND, y, B - 2 * RAND, 28, op(k), 3, True) + 6
        u.lap(rest, RAND, y, B - 2 * RAND, 22, op(k), 5)
        u.knop("a", self.woorden[0], RAND, 366, 290, 58, k)
        u.knop("b", self.woorden[1], RAND + 302, 366, 290, 58, k)

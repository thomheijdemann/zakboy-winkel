"""Het startscherm van de zware spellen: glad, plat, vierkant, 640x480. Gaat met elke app mee, dus werkt op elke versie van ZAKBOY OS.

    v = Venster("LibreQuake")
    while v.open:
        for k in v.knoppen(): ...            # op neer links rechts a b x y start select l r
        v.begin(); v.lijst(rijen, kies); v.hulp([("a", "Speel"), ("b", "Terug")]); v.toon()

Overal de donkere kleur van het menu en een felle keuze (themas.py van de schil). Wat van het spel zelf is, zit in het plaatje.
Ook hier: klaarzetten() zet de grote bestanden op ZAKBOY, speel() maakt plaats voor het spel (zie wacht.py).
"""
import errno
import json
import os
import re
import shutil
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

HIER = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
THUIS = os.path.expanduser("~/.config/zakboy")
ZWAAR = os.path.join(DATA, "zwaar")                 # hier staan de grote bestanden: het systeemdeel van de kaart is klein
WIT, ZWART = (250, 250, 250), (14, 14, 16)
PROEF = "--proef" in sys.argv


def licht(k):
    r = [c / 255 / 12.92 if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in k]
    return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]


def contrast(a, b):
    a, b = licht(a), licht(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def donkerder(k, t):
    return tuple(round(c * (1 - t)) for c in k)


def op(k):
    """Wit of zwart: wat het beste te lezen is op deze kleur."""
    return WIT if contrast(WIT, k) >= contrast(ZWART, k) else ZWART


def kleuren():
    """(menu, fel) zoals gekozen bij Instellingen > Beeld. ZAKBOY 1.5 kent themas.py niet: dan die van Origineel."""
    try:
        from themas import gekozen
        return gekozen()
    except Exception:
        return (22, 24, 31), (255, 128, 44)


class TeVol(OSError):
    """De tekst is voor op het scherm."""


class Venster:
    def __init__(self, titel):
        self.titel, self.open, self.doos = titel, True, {}
        self.kleur, self.fel = kleuren()
        self.letter, self.plaatjes = {}, {}
        self._scherm()
        if not PROEF:
            ruim_op()

    def _scherm(self):
        from knoppen import Knoppen
        pygame.display.init()
        pygame.font.init()
        maat = tuple(int(x) for x in os.environ.get("ZAKBOY_MAAT", "640x480").split("x")) if PROEF else (0, 0)
        self.beeld = pygame.display.set_mode(maat, 0 if PROEF else pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
        self.vel = pygame.Surface((640, 480))
        self.pad, self.vast = Knoppen(), set()

    def dicht(self):
        """Het scherm loslaten: daarna is het voor het spel."""
        d = getattr(self.pad, "dev", None)
        if d:
            d.close()
        self.plaatjes = {}
        pygame.display.quit()

    def knoppen(self, wacht=0.2):
        """Slaapt tot er een knop beweegt: een stil scherm kost dan geen stroom."""
        if not PROEF:
            self.pad.wacht(wacht)
        uit = []
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.open = False
            if ev.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
                self.beeld = pygame.display.get_surface()
                uit.append("")                   # opnieuw tekenen
        return uit + [k for k in self.pad.lees() if k != "home"]

    # --- tekenen
    def _font(self, maat, vet):
        k = (maat, vet)
        if k not in self.letter:
            self.letter[k] = pygame.font.Font(os.path.join(HIER, "Lexend-Bold.ttf" if vet else "Lexend-Regular.ttf"), round(maat * 0.86))
        return self.letter[k]

    def breedte(self, t, maat=22, vet=False):
        return self._font(maat, vet).size(t)[0]

    def tekst(self, t, x, y, maat=22, kleur=WIT, vet=False, lijn="links", breed=None):
        if breed:
            while t and self.breedte(t, maat, vet) > breed:
                t = t[:-2].rstrip() + "…" if len(t) > 2 else ""
        s = self._font(maat, vet).render(t, True, kleur)
        x -= s.get_width() if lijn == "rechts" else s.get_width() // 2 if lijn == "midden" else 0
        self.vel.blit(s, (x, y))
        return s.get_width()

    def regels(self, t, maat, breed, vet=False):
        uit = []
        for alinea in t.split("\n"):
            r = ""
            for w in alinea.split():
                if r and self.breedte(r + " " + w, maat, vet) > breed:
                    uit.append(r)
                    r = w
                else:
                    r = (r + " " + w).strip()
            uit.append(r)
        return uit

    def lap(self, t, x, y, breed, maat=22, kleur=WIT, hooguit=12):
        for r in self.regels(t, maat, breed)[:hooguit]:
            self.tekst(r, x, y, maat, kleur)
            y += round(maat * 1.32)
        return y

    def blok(self, x, y, b, h, kleur):
        self.vel.fill(kleur, (x, y, b, h))

    def plaat(self, pad, x, y, b, h):
        """Een foto die het vak vult (bijgesneden, niet uitgerekt)."""
        k = (pad, b, h)
        if k not in self.plaatjes:
            try:
                p = pygame.image.load(pad).convert()
                f = max(b / p.get_width(), h / p.get_height())
                p = pygame.transform.smoothscale(p, (max(b, round(p.get_width() * f)), max(h, round(p.get_height() * f))))
                self.plaatjes[k] = p.subsurface(((p.get_width() - b) // 2, (p.get_height() - h) // 2, b, h)).copy()
            except (OSError, pygame.error):
                self.plaatjes[k] = None
        if self.plaatjes[k]:
            self.vel.blit(self.plaatjes[k], (x, y))
        else:
            self.blok(x, y, b, h, donkerder(self.kleur, 0.35))

    def begin(self, onder=""):
        self.vel.fill(self.kleur)
        self.tekst(self.titel, 24, 16, 40, WIT, True)
        if onder:
            self.tekst(onder, 24, 66, 22, WIT, breed=592)

    def lijst(self, rijen, kies, y=104, breed=592, hoog=48, zie=7):
        """rijen: [(tekst, waarde rechts)]. De gekozen rij is een fel vlak."""
        van = max(0, min(kies - zie // 2, len(rijen) - zie))
        for i, (t, w) in enumerate(rijen[van:van + zie]):
            aan = van + i == kies
            if aan:
                self.blok(24, y, breed, hoog - 4, self.fel)
            c = op(self.fel) if aan else WIT
            wb = self.tekst(w, 24 + breed - 14, y + (hoog - 32) // 2, 22, c, lijn="rechts") if w else 0
            self.tekst(t, 38, y + (hoog - 34) // 2, 24, c, aan, breed=breed - 40 - wb)
            y += hoog
        if len(rijen) > zie:
            h = zie * hoog - 4
            self.blok(624, y - zie * hoog, 6, h, donkerder(self.kleur, 0.4))
            self.blok(624, y - zie * hoog + h * van // len(rijen), 6, max(12, h * zie // len(rijen)), self.fel)

    def hulp(self, paren):
        """Zelfde regel als in het menu (ui.Ui.hulp)."""
        v = donkerder(self.kleur, 0.34)
        self.blok(0, 444, 640, 36, v)
        x = 24
        for k, w in paren:
            if k in ("<>", "+"):
                b = 30
                pygame.draw.polygon(self.vel, WIT, [(x + 2, 462), (x + 12, 455), (x + 12, 469)])
                pygame.draw.polygon(self.vel, WIT, [(x + 28, 462), (x + 18, 455), (x + 18, 469)])
            else:
                t = k.upper() if len(k) == 1 else k.title()
                b = max(24, self.breedte(t, 18, True) + 12)
                self.blok(x, 450, b, 24, WIT)
                self.tekst(t, x + b // 2, 452, 18, v, True, "midden")
            x += b + 8
            x += self.tekst(w, x, 452, 18, WIT) + 20

    def toon(self):
        if self.beeld.get_size() == (640, 480):
            self.beeld.blit(self.vel, (0, 0))
        else:
            b, h = self.beeld.get_size()
            f = min(b / 640, h / 480)
            m = (round(640 * f), round(480 * f))
            self.beeld.fill(self.kleur)
            self.beeld.blit(pygame.transform.smoothscale(self.vel, m), ((b - m[0]) // 2, (h - m[1]) // 2))
        pygame.display.flip()

    # --- hele schermen
    def knoppen_scherm(self, rijen, onder="De knoppen"):
        nieuw = True
        while self.open:
            for k in self.knoppen():
                nieuw = True
                if k in ("a", "b", "start"):
                    return
            if nieuw:
                self.begin(onder)
                y, hoog = 106, min(44, 326 // max(1, len(rijen)))
                for knop, wat in rijen:
                    self.tekst(knop, 24, y, 22, WIT, True)
                    self.tekst(wat, 238, y, 22, WIT, breed=390)
                    y += hoog
                self.hulp([("b", "Terug")])
                self.toon()
                nieuw = False

    def fout(self, kop, tekst):
        """Een melding die blijft staan tot je op B (of A) drukt."""
        nieuw = True
        while self.open:
            if nieuw:
                self.zeg(kop, tekst, hulp=[("b", "Terug")])
                nieuw = False
            for k in self.knoppen():
                nieuw = True
                if k in ("a", "b", "start"):
                    return

    def zeg(self, kop, tekst, deel=None, hulp=()):
        self.begin()
        self.hulp(hulp)
        self.tekst(kop, 24, 120, 30, WIT, True)
        self.lap(tekst, 24, 172, 592, 24)
        if deel is not None:
            self.blok(24, 330, 592, 26, donkerder(self.kleur, 0.45))
            self.blok(28, 334, round(584 * max(0, min(1, deel))), 18, self.fel)
        pygame.event.pump()
        self.toon()


def ruim_op():
    """Grote bestanden van spellen die je hebt weggegooid gaan ook van ZAKBOY af."""
    try:
        with open(os.path.join(THUIS, "apps.json"), encoding="utf-8") as f:
            heb = json.load(f)
        for n in os.listdir(ZWAAR):
            if re.fullmatch(r"[a-z0-9-]{1,40}", n) and n not in heb:
                shutil.rmtree(os.path.join(ZWAAR, n), ignore_errors=True)
    except (OSError, ValueError, TypeError):
        pass


def verhuis(venster, id_, mappen):
    """De eerste keer: de grote mappen van de app naar ZAKBOY > zwaar > <id>. Geeft die map terug.
    Per bestand: eerst een kopie, dan pas de bron weg. Valt de stroom uit, dan gaat hij de volgende keer verder."""
    doel = os.path.join(ZWAAR, id_)
    werk = [(os.path.join(m, n), os.path.relpath(os.path.join(m, n), HIER)) for k in mappen for m, _, namen in os.walk(os.path.join(HIER, k)) for n in namen]
    if werk:
        totaal, klaar = sum(os.path.getsize(p) for p, _ in werk) or 1, 0
        ruim_op()
        if shutil.disk_usage(DATA).free < totaal + 50 * 1024 * 1024:
            vrij = shutil.disk_usage(DATA).free
            raise TeVol(f"Er is te weinig ruimte.\n{totaal // 1048576 + 51} MB nodig, {vrij // 1048576} MB vrij.\nGooi iets weg wat je niet meer speelt.")
        for van, naam in werk:
            naar = os.path.join(doel, naam)
            os.makedirs(os.path.dirname(naar), exist_ok=True)
            try:
                with open(van, "rb") as a, open(naar + ".nieuw", "wb") as b:
                    while stuk := a.read(1 << 20):
                        b.write(stuk)
                        klaar += len(stuk)
                        venster.zeg("Klaarzetten...", "Dit is alleen de eerste keer.\nDaarna start hij meteen.", klaar / totaal)
                    b.flush()
                    os.fsync(b.fileno())
                os.replace(naar + ".nieuw", naar)
            finally:
                if os.path.exists(naar + ".nieuw"):
                    os.remove(naar + ".nieuw")
            os.remove(van)
    return doel


def klaarzetten(venster, id_, mappen):
    """verhuis(), maar gaat het mis dan staat er waarom, tot je op B drukt. Geeft dan None."""
    try:
        return verhuis(venster, id_, mappen)
    except OSError as fout:
        print("klaarzetten:", repr(fout), flush=True)
        vol = fout.errno == errno.ENOSPC
        venster.fout("Dat lukt niet", str(fout) if isinstance(fout, TeVol) else "De kaart is vol.\nGooi iets weg wat je niet meer speelt." if vol else "Klaarzetten lukt niet.\nProbeer het nog een keer.")
        return None


def speel(venster, opdracht, log, omgeving=None):
    """Start de motor en komt NIET terug: dit programma maakt plaats voor wacht.py (scheelt 90 MB geheugen tijdens het spel).
    Na het spel begint main.py gewoon opnieuw; staat er iets in vlak.MELDING, dan ging het mis."""
    os.makedirs(os.path.dirname(log), exist_ok=True)
    os.makedirs(THUIS, exist_ok=True)
    werk = os.path.join(THUIS, "zwaar-werk.json")
    bewaar(werk, {"opdracht": opdracht, "log": log, "omgeving": omgeving or {}, "terug": sys.argv})
    venster.dicht()
    pygame.quit()
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, "-u", os.path.join(HIER, "wacht.py"), werk])


MELDING = os.environ.pop("ZWAAR_MELDING", "")


def lees_stand(pad, anders):
    try:
        with open(pad, encoding="utf-8") as f:
            d = json.load(f)
        return {k: d[k] if isinstance(d.get(k), type(v)) else v for k, v in anders.items()}
    except (OSError, ValueError, AttributeError):
        return dict(anders)


def bewaar(pad, wat):
    os.makedirs(os.path.dirname(pad), exist_ok=True)
    with open(pad + ".nieuw", "w", encoding="utf-8") as f:
        f.write(wat if isinstance(wat, str) else json.dumps(wat))
        f.flush()
        os.fsync(f.fileno())
    os.replace(pad + ".nieuw", pad)

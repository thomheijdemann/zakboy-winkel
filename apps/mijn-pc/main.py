"""Mijn pc: Roblox en andere grote games van je pc op de case. De pc rekent, de case laat het beeld zien en stuurt de knoppen.

main.py --spel "Roblox" [--stand zuinig|gewoon|mooi]    meteen spelen (zo start ZAKBOY 2.0 hem, vanuit Grote games)
main.py                                                 eigen menu, voor ZAKBOY 1.5 en ouder

Op de pc draait Sunshine (gratis), hier moonlight-embedded met onze eigen laag (GPL-3.0, zie moonlight/BRON.txt).
stroom.py = pc vinden, koppelen, spellen, uitslag.  stuur.py = de knoppen.  Dit bestand = scherm en het spelen zelf.
"""
import argparse
import hashlib
import os
import queue
import select
import signal
import subprocess
import sys
import threading
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import stroom
from stroom import KAARTEN, KWALITEIT, Stroom, Uitslag
from stuur import Stuur

PROEF = os.environ.get("ZAKBOY_PROEF_MAAT")                  # "640x480": venster in plaats van het hele scherm
PIJP = os.environ.get("ZAKBOY_PROEF_PAD")                    # proef: knoppen uit een pijp in plaats van de echte pad
WIT, ZWART, GRIJS = (250, 250, 250), (14, 14, 16), (178, 178, 186)



def kleuren():
    """(menu, fel) zoals gekozen bij Instellingen > Beeld. ZAKBOY 1.5 kent themas.py niet: dan die van Origineel."""
    try:
        from themas import gekozen
        return gekozen()
    except Exception:
        return (22, 24, 31), (255, 128, 44)


KLEUR, FEL = kleuren()
VAK, STROOK = tuple(c + (255 - c) // 8 for c in KLEUR), tuple(c * 2 // 3 for c in KLEUR)      # een toets, en de hulpregel onderin


class Beeld:
    """Getekend op 640x480, gladde letters, plat en vierkant. Een ander scherm krijgt het netjes geschaald."""

    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        maat = tuple(int(x) for x in PROEF.split("x")) if PROEF else (0, 0)
        self.scherm = pygame.display.set_mode(maat, 0 if PROEF else pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
        self.s = pygame.Surface((640, 480))
        self.letters = {}

    def letter(self, maat, vet=False):
        if (maat, vet) not in self.letters:
            self.letters[maat, vet] = pygame.font.Font(os.path.join(HIER, f"Lexend-{'Bold' if vet else 'Regular'}.ttf"), maat)
        return self.letters[maat, vet]

    def tekst(self, t, x, y, maat=22, kleur=WIT, vet=False, lijn="links", breed=None, op=None):
        f = self.letter(maat, vet)
        if breed and f.size(t)[0] > breed:
            while t and f.size(t + "…")[0] > breed:
                t = t[:-1]
            t = t.rstrip() + "…"
        r = f.render(t, True, kleur)
        x -= r.get_width() // 2 if lijn == "midden" else r.get_width() if lijn == "rechts" else 0
        (op or self.s).blit(r, (x, y))
        return r.get_width()

    def lap(self, t, x, y, breed, maat=22, kleur=WIT, op=None, hooguit=8):
        f, n = self.letter(maat), 0
        for stuk in t.split("\n"):
            rij = ""
            for w in stuk.split() + [None]:
                if w is not None and (not rij or f.size(rij + " " + w)[0] <= breed):
                    rij = (rij + " " + w).strip()
                else:
                    if n < hooguit:
                        self.tekst(rij, x, y, maat, kleur, op=op, breed=breed)
                        y += int(maat * 1.45)
                    n, rij = n + 1, w or ""
        return y

    def blok(self, x, y, b, h, kleur, op=None):
        pygame.draw.rect(op or self.s, kleur, (x, y, b, h))

    def knop(self, k, x, y, h=28, op=None):
        """Een knopje van de case, als vierkantje met de letter erin. Geeft de breedte terug."""
        namen = {"pijltjes": "Pijltjes", "select": "Select", "start": "Start", "select + r": "Select + R", "select + l": "Select + L", "select + start": "Select + Start"}
        t = namen.get(k, k.upper())
        b = max(h, self.letter(18, True).size(t)[0] + 14)
        self.blok(x, y, b, h, WIT, op)
        self.tekst(t, x + b // 2, y + h // 2 - 12, 18, ZWART, True, "midden", op=op)
        return b

    def kop(self, titel, hulp=()):
        self.s.fill(KLEUR)
        self.blok(0, 444, 640, 36, STROOK)
        self.tekst(titel, 24, 9, 30, WIT, True, breed=592)
        x = 24
        for k, woord in hulp:
            x += self.knop(k, x, 450, 24) + 8
            x += self.tekst(woord, x, 450, 18) + 20

    def toon(self):
        w, h = self.scherm.get_size()
        if (w, h) == (640, 480):
            self.scherm.blit(self.s, (0, 0))
        else:
            m = min(w / 640, h / 480)
            r = pygame.transform.smoothscale(self.s, (int(640 * m), int(480 * m)))
            self.scherm.fill((0, 0, 0))
            self.scherm.blit(r, ((w - r.get_width()) // 2, (h - r.get_height()) // 2))
        pygame.display.flip()


class Pad:
    """De pad van de case, rauw: geeft (soort, code, waarde). Valt hij weg, dan zoeken we hem elke tel opnieuw."""

    def __init__(self):
        self.d, self.na, self.weg, self.rest = None, 0, False, b""
        self.zoek()

    def zoek(self):
        if self.d or time.monotonic() < self.na:
            return
        self.na = time.monotonic() + 1
        if PIJP:
            self.d = os.open(PIJP, os.O_RDWR | os.O_NONBLOCK)
            return
        import evdev
        for p in evdev.list_devices():
            try:
                d = evdev.InputDevice(p)
                if evdev.ecodes.BTN_SOUTH in d.capabilities().get(evdev.ecodes.EV_KEY, []):
                    self.d = d
                    return
                d.close()
            except OSError:
                pass

    def lees(self, wacht):
        self.zoek()
        if self.d is None:
            time.sleep(min(wacht, 0.1))
            return []
        fd = self.d if PIJP else self.d.fd
        try:
            if not select.select([fd], [], [], wacht)[0]:
                return []
            if PIJP:
                *r, self.rest = (self.rest + os.read(fd, 4096)).split(b"\n")
                return [tuple(int(x) for x in w.split()) for w in r if len(w.split()) == 3]
            return [(ev.type, ev.code, ev.value) for ev in self.d.read()]
        except OSError:
            self.d, self.weg = None, True
            return []

    def sluit(self):
        if self.d is not None:
            os.close(self.d) if PIJP else self.d.close()
            self.d = None


class MijnPc:
    def __init__(self):
        self.st = Stroom(motor=HIER)
        self.b = Beeld()
        self.stop, self.p = False, None
        self.pad = Pad()
        self.menu = Stuurloos()
        self.gezegd = None

    # --- knoppen en schermen
    def knoppen(self, wacht=0.1):
        """Voor de menu's: welke knoppen zijn er net ingedrukt."""
        uit = [k for ev in self.pad.lees(wacht) for k in self.menu.gebeurt(*ev)] + self.menu.herhaal()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.stop = True
            elif ev.type == pygame.WINDOWSIZECHANGED:
                self.b.scherm, self.gezegd = pygame.display.get_surface(), None
        if self.stop:
            raise SystemExit
        return uit

    def zeg(self, kop, tekst="", hulp=(), fout=False, tel=None, klein=()):
        """Een rustig scherm met een zin. Tekent alleen als er iets veranderde."""
        nu = (kop, tekst, tuple(hulp), fout, tel, tuple(klein))
        if nu == self.gezegd:
            return
        self.gezegd = nu
        b = self.b
        b.kop("Mijn pc", hulp)
        groot = kop.isdigit() and len(kop) == 4              # de pincode: ook van ver te lezen
        x = 24
        if fout:                                             # een fel blokje met een uitroepteken, zoals bij Oeps in het menu
            b.blok(24, 96, 44, 44, FEL)
            b.tekst("!", 46, 97, 34, ZWART, True, "midden")
            x = 82
        b.tekst(kop, x, 70 if groot else 96, 72 if groot else 34, WIT, True, breed=616 - x)
        y = b.lap(tekst, 24, 172 if groot else 152, 592, 24)
        for k, wat in klein:
            y += 4
            b.tekst(wat, 24 + b.knop(k, 24, y) + 14, y + 1, 22)
            y += 34
        if tel is not None:
            for i in range(3):
                b.blok(24 + i * 34, 392, 24, 24, FEL if i == tel % 3 else VAK)
        b.toon()

    def vraag(self, kop, tekst, ja, nee="Terug", fout=False):
        while True:
            self.zeg(kop, tekst, [("a", ja), ("b", nee)], fout)
            for k in self.knoppen(0.3):
                if k in ("a", "b"):
                    return k == "a"

    def meld(self, kop, tekst, fout=True):
        while True:
            self.zeg(kop, tekst, [("a", "Goed")], fout)
            if {"a", "b", "start"} & set(self.knoppen(0.3)):
                return

    def wacht(self, kop):
        """Tot de motor klaar is met zoeken. False als je op B drukt."""
        n = 0
        while self.st.stand == "zoeken":
            self.zeg(kop, self.st.tekst, [("b", "Stop")], tel=n // 3)
            if "b" in self.knoppen(0.12):
                return False
            n += 1
        return True

    # --- spelen
    def speel(self, naam, soort):
        """Van tegel tot spel. Alles wat er tussen kan komen krijgt een zin en iets wat je kunt doen."""
        st = self.st
        if not st.pc:
            return self.meld("Nog geen pc", "Koppel eerst je pc bij Grote games.")
        kop = "Bureaublad" if naam.lower() == "desktop" else naam
        st.ververs(platen=False)
        if not self.wacht(kop):
            return
        if st.stand == "uit":
            if not stroom.eigen_ip():
                return self._mislukt(naam, soort, "geen_wifi")
            if not self.vraag("Je pc staat uit", "Of hij slaapt, of Sunshine is niet gestart.", "Maak wakker"):
                return
            st.wek()
            if not self.wacht("Wakker worden..."):
                return
        if st.stand == "koppelen":
            return self._mislukt(naam, soort, "niet_gekoppeld")
        if st.stand != "klaar":
            return self.meld("Dat lukte niet", st.tekst)
        g = next((g for g in st.games if g["id"] == naam), None)
        if not g:
            return self._mislukt(naam, soort, "spel_weg")
        if st.bezig and st.bezig != g["nr"]:
            ander = next((x["naam"] for x in st.games if x["nr"] == st.bezig), "een ander spel")
            if ander != "Bureaublad" and not self.vraag("Er draait al iets", f"Op je pc loopt nog {ander}.\nDat gaat dan dicht. Is het daar opgeslagen?", "Sluit en speel"):
                return
            st.stop_spel()
        while True:
            r = self.draai(g, soort)
            if r["goed"]:
                return
            tekst = r["tekst"] + ("\n" + r["advies"] if r["advies"] else "")
            if r["reden"] in ("niet_gekoppeld", "spel_weg"):
                return self.meld("Dat lukte niet", tekst)
            if not self.vraag("Verbinding weg" if r["reden"] == "weg" else "Dat lukte niet", tekst, "Nog een keer", fout=True):
                return

    def _mislukt(self, naam, soort, reden):
        stroom.schrijf(self.st._pad("laatste.json"), dict(spel=naam, kwaliteit=soort, tijd=int(time.time()), duur=0, reden=reden, tekst=Uitslag.TEKST[reden], goed=False, advies=""))
        self.meld("Dat lukte niet", Uitslag.TEKST[reden])

    def strook(self, kop, regels=(), tip=""):
        """Een plat balkje als plaatje: moonlight legt het onderin over het beeld."""
        rijen = [regels[i:i + 2] for i in range(0, len(regels), 2)]
        h = 52 + 36 * (len(rijen) + bool(tip))
        s = pygame.Surface((640, h))
        s.fill(KLEUR)
        self.b.blok(0, 0, 640, 4, FEL, s)
        self.b.tekst(kop, 24, 13, 24, WIT, True, op=s, breed=592)
        for i, rij in enumerate(rijen):
            for j, (k, wat) in enumerate(rij):
                x, y = 24 + j * 300, 50 + i * 36
                bk = self.b.knop(k, x, y, op=s)
                self.b.tekst(wat, x + bk + 10, y + 1, 20, WIT, op=s, breed=282 - bk)
        if tip:
            self.b.tekst(tip, 24, 50 + 36 * len(rijen), 20, op=s, breed=592)
        d = pygame.image.tobytes(s, "RGB")
        pad = os.path.join(self.st.cache, "strook-" + hashlib.sha256(d).hexdigest()[:16] + ".bmp")
        if not os.path.isfile(pad):
            os.makedirs(self.st.cache, exist_ok=True)
            pygame.image.save(s, pad + ".nieuw.bmp")
            os.replace(pad + ".nieuw.bmp", pad)
        return pad

    def kaartje(self, naam, kort=False):
        """De knoppen van een kaart. kort = zonder de vaste combinaties, dan zie je meer van het spel."""
        k = KAARTEN[naam]["knoppen"]
        rij = [(b, k[b][0]) for b in "abxyrl"]
        tip = "Doet hij niets? Zet ViGEmBus op je pc, of kies een andere." if naam == "Controller" else ""
        return self.strook(f"Knoppen: {naam}", rij if kort else rij + [("select + r", "Andere"), ("select + start", "Stoppen")], tip)

    def draai(self, g, soort):
        """Het spelen zelf: moonlight krijgt het scherm, wij lezen de pad en sturen de knoppen door."""
        st, u, rij = self.st, Uitslag(), queue.SimpleQueue()
        kaart = st.profiel(g)
        self.zeg(g["naam"], "Verbinden...", klein=[("select + r", "Andere knoppen"), ("select + l", "Muis aan of uit"), ("select + start", "Stoppen")])
        op, env = st.stroom_opdracht(g, soort)
        begin, kaartjes = self.kaartje(kaart), {n: self.kaartje(n, True) for n in (kaart, "Muis")}         # nu maken: straks heeft het spel alle rekentijd
        slecht, stil = self.strook("De wifi is zwak. Ga dichterbij zitten."), self.strook("Even geen beeld. Wacht...")
        pygame.display.quit()                                            # het scherm vrijgeven
        p = self.p = subprocess.Popen(op, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)

        def zeg(r):
            try:
                p.stdin.write(r.encode() + b"\n")
            except (OSError, ValueError):
                pass

        def lees():
            n = 0
            with open(st._pad("stroom.log"), "w", encoding="utf-8", buffering=1) as log:
                for r in iter(p.stdout.readline, b""):
                    r = r.decode("utf-8", "replace")
                    n += len(r)
                    if n < 300000:
                        log.write(r)
                    wat = u.regel(r)
                    if wat:
                        rij.put(wat)
        draad = threading.Thread(target=lees, daemon=True)
        draad.start()

        def gewisseld(naam):
            if naam not in kaartjes:
                kaartjes[naam] = self.kaartje(naam, True)
            zeg(f"t {kaartjes[naam]} 3500")
            if naam != "Muis":
                st.zet_profiel(g, naam)
        s, gevraagd = Stuur(zeg, kaart, gewisseld), None
        while p.poll() is None:
            if gevraagd is None and (self.stop or u.opgeven()):
                u.zelf, gevraagd = self.stop, time.monotonic()
                s.alles_los()
                zeg("q")
            if gevraagd and time.monotonic() - gevraagd > 2.5:
                p.terminate() if time.monotonic() - gevraagd < 4 else p.kill()
            for ev in self.pad.lees(0.016 if s.bezig() else 0.15):
                s.gebeurt(*ev)
            if self.pad.weg:                                             # pad even weg: niets op de pc laten hangen
                self.pad.weg = False
                s.alles_los()
                s = Stuur(zeg, s.kaart, gewisseld)
            s.tik()
            while not rij.empty():
                wat = rij.get()
                zeg({"beeld": f"t {begin} 6000", "slecht": f"t {slecht} 3000", "stil": f"t {stil} 9000"}.get(wat, "t x 0"))
        u.eind = time.monotonic()
        draad.join(2)
        r = st.bewaar_uitslag(u, g["naam"], soort)
        print("uitslag:", r, flush=True)
        if self.stop:
            os._exit(0)
        self.b, self.gezegd, self.menu = Beeld(), None, Stuurloos()
        return r

    # --- eigen menu (ZAKBOY 1.5)
    def rijen(self):
        if self.st.stand == "klaar" or self.st.games and self.st.stand in ("uit", "zoeken"):
            return [("spel", g["naam"], g) for g in self.st.games] + [("beeld", f"Beeld: {self.soort}", None), ("zoek", "Zoek mijn pc opnieuw", None), ("adres", "Adres typen", None)]
        if self.st.stand == "koppelen":
            return [("koppel", "Koppelen", None), ("zoek", "Zoek opnieuw", None), ("adres", "Adres typen", None)]
        return [("zoek", "Zoek mijn pc", None), ("adres", "Adres typen", None), ("uitleg", "Wat heb ik nodig?", None)]

    def lus(self):
        self.soort, n, oud = stroom.lees_json(self.st._pad("app.json"), {}).get("beeld", "gewoon"), 0, None
        self.soort = self.soort if self.soort in KWALITEIT else "gewoon"
        self.st.ververs()
        tel = 0
        while True:
            st, rij = self.st, self.rijen()
            n = min(n, len(rij) - 1)
            if st.pin:
                self.zeg(st.pin, st.tekst, [("b", "Stop")], tel=tel // 6)
            elif st.stand == "zoeken" and not st.games:
                self.zeg("Even zoeken...", st.tekst, [("b", "Terug")], tel=tel // 6)
            else:
                nu = (n, st.stand, st.tekst, tuple(r[1] for r in rij), st.profiel(rij[n][2]) if rij[n][0] == "spel" else "")
                if nu != self.gezegd:
                    self.gezegd = nu
                    self.teken_menu(rij, n)
            tel += 1
            for k in self.knoppen(0.1):
                if st.pin or st.stand == "zoeken" and not st.games:
                    if k == "b":
                        if not st.pin:
                            raise SystemExit
                        st.stop_koppelen()
                elif k in ("op", "neer"):
                    n = (n + (1 if k == "neer" else -1)) % len(rij)
                elif k == "b":
                    raise SystemExit
                elif k == "x" and rij[n][0] == "spel":
                    namen = list(KAARTEN)
                    st.zet_profiel(rij[n][2], namen[(namen.index(st.profiel(rij[n][2])) + 1) % len(namen)])
                elif k in ("a", "start"):
                    self.kies(*rij[n])
                    self.gezegd = None

    def kies(self, wat, naam, g):
        if wat == "spel":
            self.speel(g["id"], self.soort)
        elif wat == "beeld":
            s = list(KWALITEIT)
            self.soort = s[(s.index(self.soort) + 1) % len(s)]
            stroom.schrijf(self.st._pad("app.json"), {"beeld": self.soort})
        elif wat == "zoek":
            self.st.zoek()
        elif wat == "koppel":
            self.st.koppel()
        elif wat == "adres":
            a = self.typ((self.st.pc or {}).get("adres", ""))
            if a:
                self.st.koppel(a)
        else:
            self.meld("Wat heb je nodig?", "Zet op je pc het gratis programma Sunshine (van LizardByte). Laat je pc aan staan, op dezelfde wifi of met een kabel. Kies dan hier: Zoek mijn pc.", False)

    def teken_menu(self, rij, n):
        b = self.b
        spel = rij[n][0] == "spel"
        b.kop("Mijn pc", [("a", "Speel" if spel else "Kies")] + ([("x", "Knoppen")] if spel else []) + [("b", "Terug")])
        b.tekst(self.st.tekst.replace("\n", " "), 24, 54, 20, breed=592)
        zie, van = 7, max(0, min(n - 3, len(rij) - 7))
        for i, (_, naam, _) in enumerate(rij[van:van + zie]):
            y, op = 92 + i * 48, i + van == n
            if op:
                b.blok(0, y, 640, 48, FEL)
            b.tekst(naam, 24, y + 8, 24, ZWART if op else WIT, op, breed=360 if op and spel else 592)
            if op and spel:
                b.tekst("Knoppen: " + self.st.profiel(rij[n][2]), 616, y + 11, 20, ZWART, lijn="rechts")
        b.toon()

    def typ(self, t):
        """Het adres van de pc typen, als zoeken niets vindt."""
        rijen, r, k = ["123", "456", "789", ".0-", "abcdefghi", "jklmnopqr", "stuvwxyz"], 0, 0
        while True:
            b = self.b
            b.kop("Adres van je pc", [("a", "Typ"), ("b", "Wis"), ("start", "Klaar"), ("select", "Stop")])
            b.blok(24, 60, 592, 48, WIT)
            b.tekst(t or "bijvoorbeeld 192.168.1.20", 36, 68, 26, ZWART if t else (96, 96, 104), bool(t), breed=560)
            for i, rij in enumerate(rijen):
                for j, c in enumerate(rij):
                    op = (i, j) == (r, k)
                    b.blok(24 + j * 66, 118 + i * 45, 62, 41, FEL if op else VAK)
                    b.tekst(c, 55 + j * 66, 122 + i * 45, 24, ZWART if op else WIT, True, "midden")
            b.toon()
            for kn in self.knoppen(0.5) or ():
                if kn in ("op", "neer"):
                    r = (r + (1 if kn == "neer" else -1)) % len(rijen)
                    k = min(k, len(rijen[r]) - 1)
                elif kn in ("links", "rechts"):
                    k = (k + (1 if kn == "rechts" else -1)) % len(rijen[r])
                elif kn == "a" and len(t) < 60:
                    t += rijen[r][k]
                elif kn == "b":
                    t = t[:-1]
                elif kn == "select":
                    return None
                elif kn == "start" and stroom.ADRES.fullmatch(t):
                    return t


class Stuurloos:
    """De pad voor menu's: rauwe gebeurtenissen worden namen, met herhalen bij de pijltjes."""

    def __init__(self):
        self.as_, self.na = {}, {}

    def gebeurt(self, soort, code, waarde):
        from stuur import KNOP
        if soort == 1 and code in KNOP and waarde == 1:
            return [KNOP[code]]
        if soort == 3 and code in (0, 1, 16, 17):
            w = waarde if code > 1 else (waarde > 16000) - (waarde < -16000)
            paar = ("links", "rechts") if code in (0, 16) else ("op", "neer")
            nieuw = paar[1] if w > 0 else paar[0] if w < 0 else None
            if nieuw != self.as_.get(code):
                self.na.pop(self.as_.get(code), None)
                self.as_[code] = nieuw
                if nieuw:
                    self.na[nieuw] = time.monotonic() + 0.35
                    return [nieuw]
        return []

    def herhaal(self):
        nu, uit = time.monotonic(), []
        for k, t in list(self.na.items()):
            if nu >= t:
                self.na[k] = nu + 0.1
                uit.append(k)
        return uit


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--spel")
    a.add_argument("--stand", choices=list(KWALITEIT), default="gewoon")
    w = a.parse_args()
    m = MijnPc()

    def uit(*_):
        m.stop = True
        if not (m.p and m.p.poll() is None):
            os._exit(0)
    signal.signal(signal.SIGTERM, uit)
    try:
        m.speel(w.spel, w.stand) if w.spel else m.lus()
    except SystemExit:
        pass
    m.st.stop_koppelen()
    os._exit(0)


if __name__ == "__main__":
    main()

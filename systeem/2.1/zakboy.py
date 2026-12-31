#!/usr/bin/env python3
"""ZAKBOY OS: de schil. Alles wat je op het scherm ziet buiten de emulators en de browser.

Hier staat de hoofdlus en het starten van programma's. De schermen staan in s_*.py, wat ze delen in basis.py, het tekenen in ui.py.
Op de pc:  python zakboy.py --proef   (pijltjes, Z=A, X=B, A=X, S=Y, Enter=Start, Shift=Select, H=home)
"""
import glob
import json
import os
import re
import shutil
import subprocess
import threading
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
import doos
from knoppen import Knoppen
from spelletjes import ALLE
import reserve          # noqa: F401
import winkel
import youtube          # noqa: F401
from basis import (BEWAAR, Bericht, CORES, DATA, GeenStroom, HIER, Instellingen, KLEUR, Lijst, PROEF, PYTHON, SYSTEMEN, Scherm, TEGELS, THEMA, THEMAS, THUIS, Vraag,      # noqa: F401
                   accu_laag, core_pad, draai, groep_van, kan_spelen, lees, nette_naam, schrijf_veilig, snelheid, systeem_van, UIT_WINKEL, zet_thema, zoek_muziek, zoek_spellen)
from s_start import Start
from s_spellen import SnelMenu, SpelScherm, Spellen, plaat_van_stand, systeem_naam
from s_instel import Beeld, Bijwerk, Geluid, Instel, Kleuren, Over, Reserve, Systeem, Typ, Uit, Vorige, Wifi      # noqa: F401
from s_media import Korte, Muziek, Speler, YouTube      # noqa: F401
from s_winkel import AppScherm, Apps, HaalAlles, Store, Zoek, koppel, plaatje_app, stil_verversen      # noqa: F401
from s_groot import Groot, kwaliteit, na_spelen
from ui import HOES, Ui, WIT, op      # noqa: F401

VERSIE = "2.1"
SCHERMEN = {"spellen": Spellen, "groot": Groot, "winkel": Store, "apps": Apps, "youtube": YouTube, "muziek": Muziek, "zoeken": Zoek, "instellingen": Instel, "uit": Uit}


def start_stroom(os_):
    """De motor voor Grote games. Is hij er niet of gaat hij stuk, dan werkt de rest gewoon."""
    try:
        import stroom
        return stroom.Stroom(os_)
    except Exception as fout:
        print("stroom:", repr(fout), flush=True)
        return GeenStroom()


class Zakboy:
    versie = VERSIE
    TOETSEN = {pygame.K_UP: "op", pygame.K_DOWN: "neer", pygame.K_LEFT: "links", pygame.K_RIGHT: "rechts",
               pygame.K_z: "a", pygame.K_x: "b", pygame.K_a: "x", pygame.K_s: "y", pygame.K_RETURN: "start",
               pygame.K_RSHIFT: "select", pygame.K_h: "home", pygame.K_q: "l", pygame.K_w: "r"}

    def __init__(self):
        self.inst = Instellingen()
        zet_thema(self.inst.get("thema", "Origineel"))
        # alles wat kan zonder scherm gebeurt hier: de intro (intro.py) is dan nog bezig
        self.winkel = winkel.Winkel(DATA, THUIS)
        koppel(self)
        vooraf = False
        if not PROEF:
            self.zet_stand()
            try:
                doos.lees_licht()
            except Exception as fout:
                print("licht:", repr(fout), flush=True)
            self.maak_retroarch()
            # tijdens de intro een venster dat je niet ziet: daar tekenen we het eerste beeld vast in
            try:
                pygame.display.init()
                self.beeld = pygame.display.set_mode((640, 480), pygame.HIDDEN)
                vooraf = True
            except pygame.error as fout:
                print("vooraf tekenen:", fout, flush=True)
                pygame.display.quit()
                self.wacht_op_intro()
        pygame.display.init()
        pygame.font.init()
        if not vooraf:
            self.open_venster()
        self.u = Ui(self.beeld)
        self.knoppen = Knoppen()
        self.app, self.app_naam, self.app_start = None, "", 0
        self.nummer, self.rij_muziek, self.pauze = None, [], False
        self.net, self.toets_vast, self.hz = "", set(), getattr(self, "hz", 60.0)
        self.meet_op, self.meet_cpu, self.traagst = 0, None, 0.0
        self.spel, self.verder, self.pc_voor = None, None, None
        self.accu, self._plaatjes, self._vorig, self._nu = False, {}, None, 0.0
        self.beelden = 0                     # hoe vaak er echt getekend is (voor de proef en meting.txt)
        self.stroom = start_stroom(self) if PROEF else GeenStroom()
        self.kijk_verder()
        self.stapel = [Start(self)]
        if PROEF:
            self.maak_retroarch()
        else:
            self.u.wacht_platen(0)
            self.stapel[0].teken(self.u)     # vraagt de plaatjes aan
            self.u.wacht_platen(2.5)         # zo is het eerste beeld meteen af; tot dan staat de intro er nog
            self.stapel[0].teken(self.u)
            self.tijd("eerste beeld klaar")
            if vooraf:
                self.wacht_op_intro()
                self.tijd("intro voorbij")
                self.open_venster()
                self.u.nieuw_scherm(self.beeld)
            self.beeld_bij()
            threading.Thread(target=self._net_lus, daemon=True).start()
        self.stop_intro()
        self.meting("start", nieuw=True)
        self.thema()

    def open_venster(self):
        maat = tuple(int(x) for x in os.environ.get("ZAKBOY_MAAT", "640x480").split("x")) if PROEF else (0, 0)
        self.beeld = pygame.display.set_mode(maat, 0 if PROEF else pygame.FULLSCREEN)
        pygame.display.set_caption("ZAKBOY OS")
        pygame.mouse.set_visible(False)
        print("scherm", self.beeld.get_size(), flush=True)

    @staticmethod
    def tijd(wat):
        """Voor logboek.txt: waar blijft de tijd bij het opstarten."""
        if not PROEF:
            print(f"start: {time.monotonic():5.1f} s {wat}", flush=True)

    # --- systeem -----------------------------------------------------------
    @property
    def klok_goed(self):
        # een Pi heeft geen klokbatterij: pas tonen als internet hem gezet heeft
        return PROEF or os.path.exists("/run/systemd/timesync/synchronized")

    @property
    def toon_klok(self):
        return self.klok_goed and self.inst.get("klok", True)

    @property
    def klok(self):
        """De tijd voor bovenin, of "" als hij uit staat of (nog) niet klopt."""
        return time.strftime("%H:%M") if self.toon_klok else ""

    @property
    def wifi(self):
        return bool(self.net)

    @property
    def tel(self):
        """Loopt zes keer per seconde op: voor bewegende blokjes op een scherm met wakker = True."""
        return int(self._nu * 6)

    @property
    def vast(self):
        return set(self.knoppen.vast) | self.toets_vast

    INTRO = os.environ.get("ZAKBOY_INTRO", "")            # hier zet intro.py een bestandje neer als hij klaar is; start.sh zet zijn nummer ernaast

    def wacht_op_intro(self):
        eind = time.monotonic() + 9
        while self.INTRO and os.path.exists(self.INTRO + ".nummer") and not os.path.exists(self.INTRO) and time.monotonic() < eind:
            time.sleep(0.02)

    def stop_intro(self):
        if PROEF or not self.INTRO:
            return
        try:
            nummer = int(lees(self.INTRO + ".nummer", "0") or 0)
            if nummer > 1 and "intro.py" in lees(f"/proc/{nummer}/cmdline", ""):
                os.kill(nummer, 9)               # 15 vangt SDL op: dan draait hij gewoon door
            os.remove(self.INTRO + ".nummer")
        except (OSError, ValueError):
            pass
        self.knoppen.lees()                  # de knop waarmee je de intro oversloeg mag niets starten
        print(f"menu klaar na {time.monotonic():.1f} s", flush=True)

    def _net_lus(self):
        self.volume(self.inst["volume"], bewaar=False)
        self.stroom = start_stroom(self)
        while True:
            if not self.app:             # tijdens een spel niet storen
                self.kijk_net()
                self.accu = accu_laag()
            if not self.net and time.monotonic() < 90:      # de wifi begint pas na het menu (na-menu.sh): even vaker kijken
                time.sleep(3)
                continue
            time.sleep(30)
            if not self.app:
                stil_verversen(self)

    def kijk_net(self):
        ok, t = draai(["nmcli", "-t", "-f", "TYPE,STATE,CONNECTION", "dev"])
        self.net = next((r.split(":", 2)[2] for r in t.splitlines() if r.startswith("wifi:connected:")), "") if ok else ""

    def volume(self, v, bewaar=True):
        self.inst["volume"] = max(0, min(100, v))
        if not PROEF:
            draai(["amixer", "-q", "-M", "sset", "PCM", f"{self.inst['volume']}%"], 5)
        if bewaar:
            self.inst.bewaar()

    def uitgang(self):
        """De naam van het schermpje. Andere uitgangen (de oude case heeft ook een tv-uitgang) gaan uit, anders ligt het menu over twee schermen."""
        ok, t = draai(["wlr-randr"], 5)
        namen = [r.split()[0] for r in t.splitlines() if r and not r[0].isspace()] if ok else []
        if not namen:
            return None
        goed = [n for n in namen if n.startswith(("DSI", "DPI"))] or [n for n in namen if not n.startswith(("Composite", "HDMI"))] or namen
        uit = max(goed)
        hz = re.search(r"([\d.]+) Hz[^\n]*current", t[t.find(uit):])
        if hz and 40 < float(hz[1]) < 90:
            self.hz = float(hz[1])
        for n in namen:
            if n != uit:
                print("uitgang uit", n, draai(["wlr-randr", "--output", n, "--off"], 5), flush=True)
        return uit

    def zet_stand(self):
        stand = self.inst["draai"] or os.environ.get("ZAKBOY_DRAAI", "normal")
        uit = self.uitgang()
        if uit:
            print("draaien", uit, stand, draai(["wlr-randr", "--output", uit, "--transform", stand], 5), flush=True)

    def draai_scherm(self):
        """Voor de oude case: die heeft een staand paneel. Er is maar één andere stand die zin heeft: ondersteboven."""
        nu = self.inst["draai"] or os.environ.get("ZAKBOY_DRAAI", "normal")
        self.inst["draai"] = {"normal": "180", "180": "normal", "90": "270", "270": "90"}[nu]
        self.inst.bewaar()
        if not PROEF:
            self.zet_stand()

    def maak_retroarch(self):
        try:
            def zet(naam, tekst):        # alleen schrijven als het anders is: schrijven op de kaart is traag
                if lees(os.path.join(THUIS, naam), "") != tekst.strip():
                    schrijf_veilig(os.path.join(THUIS, naam), tekst)
            with open(os.path.join(HIER, "retroarch.cfg"), encoding="utf-8") as f:
                zet("retroarch.cfg", f.read().replace("@DATA@", DATA).replace("@HZ@", f"{getattr(self, 'hz', 60.0):.4f}"))
            for s in SYSTEMEN:           # de lichte consoles zonder extra beeld-thread: minder vertraging
                zet(s + ".cfg", f'video_threaded = "{"false" if s in ("gb", "gbc", "nes") else "true"}"\n')
            for m in ("spellen", "muziek", "opgeslagen"):
                os.makedirs(os.path.join(DATA, m), exist_ok=True)
        except OSError as fout:
            print("retroarch.cfg:", fout, flush=True)

    # --- menu --------------------------------------------------------------
    def duw(self, s):
        self.stapel.append(s)

    def open(self, naam):
        """Een tegel van het menu openen: een naam uit TEGELS."""
        if naam == "browser":
            return self.open_app([PYTHON, os.path.join(HIER, "browser.py")], "Browser")
        self.duw(SCHERMEN[naam](self))

    def terug(self):
        if len(self.stapel) > 1:
            self.stapel.pop()
            if len(self.stapel) == 1:
                self.kijk_verder()
                self.stapel[0].bij()

    def snelmenu(self, spel, bezig=False):
        self.duw(SnelMenu(self, spel, bezig))

    def haal_app(self, wie):
        """Naar de winkelpagina van een app (id). Kent de case hem nog niet, dan naar de winkel zelf."""
        a = next((a for a in self.winkel.lijst if a["id"] == wie), None)
        self.duw(AppScherm(self, a) if a else Store(self))

    # --- "dingen": wat je kunt spelen of openen. Zo staan ze in de instellingen (laatst, recent) en in de rij op start:
    #     {"soort": "spel", "naam", "systeem", "pad"}   {"soort": "app", "naam", "id"}   {"soort": "eigen", "naam"}   {"soort": "pc", "naam", "id"}
    def sleutel_van(self, d):
        """Een vaste naam voor een ding, ook gebruikt voor de sterren (inst["fav"])."""
        try:
            return {"spel": "spel:" + str(d.get("pad")), "eigen": "eigen:" + d["naam"]}.get(d["soort"]) or f"{d['soort']}:{d['id']}"
        except (KeyError, TypeError, AttributeError):
            return None

    def ding_van_sleutel(self, s):
        soort, _, wie = str(s).partition(":")
        if soort == "spel":
            stam, deel = os.path.splitext(os.path.basename(wie))[0], (wie.split("/") + ["", ""])[1].lower()
            return {"soort": "spel", "naam": nette_naam(stam), "systeem": systeem_van(deel, wie) or deel, "pad": wie}
        if soort == "app":
            return {"soort": "app", "naam": self.winkel.heb.get(wie, {}).get("naam", ""), "id": wie}
        naam = next((g["naam"] for g in self.stroom.games if g["id"] == wie), wie) if soort == "pc" else wie
        return {"soort": soort, "naam": naam, "id": wie}

    def ding_goed(self, d):
        """Bestaat het nog? Rare of verouderde gegevens zijn nooit goed."""
        try:
            if not isinstance(d["naam"], str):
                return False
            if d["soort"] == "spel":
                return kan_spelen(d["systeem"]) and ".." not in d["pad"] and os.path.isfile(os.path.join(DATA, d["pad"]))
            if d["soort"] == "app":
                return d["id"] in self.winkel.heb
            if d["soort"] == "pc":
                return any(g["id"] == d["id"] for g in self.stroom.games)
            return d["soort"] == "eigen" and any(s.naam == d["naam"] for s in ALLE)
        except (KeyError, TypeError):
            return False

    def plaatje(self, d):
        """Het plaatje van een ding, zoals ui.zet_plaat het wil. Wordt onthouden tot vergeet_platen()."""
        s = self.sleutel_van(d)
        if s not in self._plaatjes:
            p = dict(naam=d["naam"])
            if d["soort"] == "spel":
                p["pad"] = plaat_van_stand(self, d)
            elif d["soort"] == "eigen":
                p["figuur"] = d["naam"].lower()
            elif d["soort"] == "app" and d["id"] in self.winkel.heb:
                p = plaatje_app(self.winkel.heb[d["id"]])
            elif d["soort"] == "pc":
                p["pad"] = next((g.get("plaat") for g in self.stroom.games if g["id"] == d["id"]), None)
                if d["naam"] == "Bureaublad" and not p["pad"]:
                    p.update(figuur="groot", kleur=KLEUR["groot"])
            self._plaatjes[s] = p
        return self._plaatjes[s]

    def vergeet_platen(self):
        """Na een spel, opslaan of weggooien: opnieuw kijken welk plaatje erbij hoort."""
        self._plaatjes = {}

    def uitleg(self, d, waar=False):
        """Een korte regel onder de naam. waar = ook zeggen waar het voor is (Game Boy...)."""
        if d["soort"] == "spel":
            bezig = "Verder spelen" if self.stand_van(d, "auto") else "Opgeslagen spel laden" if self.stand_van(d) else ""
            return "\n".join(r for r in (systeem_naam(d), bezig) if r) if waar else bezig or systeem_naam(d)
        if d["soort"] == "eigen":
            top = self.inst["scores"].get(d["naam"], 0)
            return f"Jouw beste score: {top}" if top else "Zit altijd op je ZAKBOY"
        if d["soort"] == "app":
            return "Website, je hebt wifi nodig" if self.winkel.heb.get(d["id"], {}).get("soort") == "site" else "App uit de winkel"
        if d["soort"] == "pc":
            return "Speelt op je pc" if self.stroom.stand in ("klaar", "zoeken") else "Speelt op je pc. Zet je pc aan."
        return next((t[3] for t in TEGELS if t[0] == d["id"]), "")

    def doe_woord(self, d):
        """Wat A doet, voor in de hulpregel."""
        if d["soort"] == "spel":
            return "Verder" if self.stand_van(d, "auto") else "Speel"
        return "Speel" if d["soort"] in ("eigen", "pc") else "Open"

    def start_ding(self, d, verder=True):
        if d["soort"] == "spel":
            self.start_spel(d, verder=verder)
        elif d["soort"] == "app":
            self.start_winkel_app(self.winkel.heb[d["id"]])
        elif d["soort"] == "pc":
            game = next((g for g in self.stroom.games if g["id"] == d["id"]), None)
            opdracht = self.stroom.opdracht(game, kwaliteit(self)) if game else None
            if not opdracht:
                return self.open("groot")
            self.zet_laatst(d)
            self.pc_voor = (self.stroom.laatste or {}).get("tijd", 0)      # zo zien we straks of er een nieuwe uitslag is
            self.open_app(opdracht, d["naam"])
        else:
            self.zet_laatst({"soort": "eigen", "naam": d["naam"]})
            self.duw(SpelScherm(self, next(s for s in ALLE if s.naam == d["naam"])))

    # --- verder spelen
    def zet_laatst(self, wat):
        """Onthoud waar je mee bezig bent: vooraan op het startscherm."""
        s, i = self.sleutel_van(wat), self.inst
        rij = [d for d in ([i["laatst"]] if i["laatst"] else []) + i["recent"] if self.sleutel_van(d) not in (None, s)]
        if i["laatst"] != wat or i["recent"] != rij[:11]:
            i["laatst"], i["recent"] = wat, rij[:11]
            i.bewaar()
        self.kijk_verder()
        self.stapel[0].vooraan()

    def kijk_verder(self):
        """self.verder = waar je laatst mee bezig was; None als het weg is."""
        self.verder = self.inst["laatst"] if self.ding_goed(self.inst["laatst"]) else None

    def stand_van(self, spel, soort=""):
        """Het bestand van een opgeslagen stand: "" = Select + X, "auto" = waar je was toen je stopte. None als het er niet is."""
        stam = os.path.splitext(os.path.basename(spel["pad"]))[0]
        k = ("stand", stam, soort)           # vergeet_platen() wist dit ook
        if k not in self._plaatjes:
            r = glob.glob(os.path.join(DATA, "opgeslagen", "**", glob.escape(stam) + ".state" + ("." + soort if soort else "")), recursive=True)
            self._plaatjes[k] = r[0] if r else None
        return self._plaatjes[k]

    def kopieer_stand(self, spel, van, naar):
        self.vergeet_platen()
        bron = self.stand_van(spel, van)
        if not bron:
            return False
        doel = bron[:bron.rindex(".state")] + ".state" + ("." + naar if naar else "")
        try:
            shutil.copyfile(bron, doel + ".nieuw")
            os.replace(doel + ".nieuw", doel)
            if os.path.isfile(bron + ".png"):        # het plaatje hoort erbij
                shutil.copyfile(bron + ".png", doel + ".png")
            self.vergeet_platen()
            return True
        except OSError as fout:
            print("stand:", fout, flush=True)
            return False

    def start_spel(self, spel, verder=False):
        s = spel["systeem"]
        self.zet_laatst(spel)
        eigen = os.path.join(THUIS, "spel.cfg")
        try:
            with open(os.path.join(THUIS, s + ".cfg"), encoding="utf-8") as f:
                basis = f.read()
            if s in UIT_WINKEL:
                import consoles
                basis += consoles.extra(s, THUIS, DATA, core_pad(s), schrijf_veilig)
            schrijf_veilig(eigen, basis + f'savestate_auto_save = "true"\nsavestate_auto_load = "{"true" if verder else "false"}"\n')
        except OSError as fout:
            print("spel.cfg:", fout, flush=True)
            eigen = os.path.join(THUIS, s + ".cfg")
        self.open_app(["retroarch", "--config", os.path.join(THUIS, "retroarch.cfg"), "--appendconfig", eigen,
                       "-L", core_pad(s), os.path.join(DATA, spel["pad"])], spel["naam"], spel)

    def speel(self, pad, lijst=()):
        self.rij_muziek, self.pauze = list(lijst), False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, buffer=2048)
            pygame.mixer.music.stop()
            if pad:
                pygame.mixer.music.load(pad)
                pygame.mixer.music.set_volume(1)
                pygame.mixer.music.play()
            self.nummer = pad
            if not pad:
                self.thema()
        except pygame.error as fout:
            print("muziek:", pad, fout, flush=True)
            self.nummer = None
            self.duw(Bericht(self, "Muziek", f"Dit nummer speelt niet.\n{os.path.splitext(os.path.basename(pad or ''))[0][:60]}\n\nMisschien is het bestand stuk.", KLEUR["muziek"], "fout"))
            self.thema()

    def pauzeer(self):
        """De muziek even stil, of weer verder."""
        if self.nummer:
            self.pauze = not self.pauze
            pygame.mixer.music.pause() if self.pauze else pygame.mixer.music.unpause()

    def buur_nummer(self, stap):
        """Het volgende (1) of vorige (-1) nummer van de rij; None als de rij op is."""
        r = self.rij_muziek
        i = r.index(self.nummer) + stap if self.nummer in r else -1
        return r[i] if 0 <= i < len(r) else None

    def thema(self):
        """Het eigen muziekje, alleen als er verder niets speelt."""
        if self.nummer or self.app:
            return
        try:
            if not self.inst["menumuziek"]:
                if pygame.mixer.get_init():
                    pygame.mixer.music.stop()
                return
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, buffer=2048)
            pygame.mixer.music.load(THEMA)
            pygame.mixer.music.set_volume(0.45)
            pygame.mixer.music.play(-1, fade_ms=800)
        except pygame.error as fout:
            print("thema:", fout, flush=True)

    def meting(self, wat, nieuw=False):
        """Een regel per minuut in ZAKBOY > meting.txt: zo is achteraf te zien of hij het zwaar had."""
        if PROEF:
            return
        try:
            c = [int(x) for x in lees("/proc/stat", "").split("\n")[0].split()[1:9]]
            oud, self.meet_cpu = self.meet_cpu, c
            v = [a - b for a, b in zip(c, oud)] if oud else c
            bezig = 100 - 100 * (v[3] + v[4]) // max(1, sum(v))
            vrij = int(re.search(r"MemAvailable:\s+(\d+)", lees("/proc/meminfo", "MemAvailable: 0"))[1]) // 1024
            graden = int(lees("/sys/class/thermal/thermal_zone0/temp", "0") or 0) // 1000
            rem = lees("/sys/devices/platform/soc/soc:firmware/get_throttled", "?")
            with open(os.path.join(DATA, "meting.txt"), "w" if nieuw else "a", encoding="utf-8") as f:
                f.write(f"{time.monotonic():6.0f}s {wat[:30]}: cpu {bezig}% {snelheid()} MHz {graden} gr rem {rem} vrij {vrij} MB "
                        f"menu traagst {self.traagst * 1000:.0f} ms\n")
            self.traagst = 0.0
        except (OSError, ValueError, TypeError, IndexError) as fout:
            print("meting:", fout, flush=True)

    # --- andere programma's ------------------------------------------------
    def open_app(self, opdracht, naam, spel=None):
        self.nummer, self.spel = None, spel
        if pygame.mixer.get_init():
            pygame.mixer.quit()          # geluid vrijgeven voor de emulator
        self.laadscherm(naam, spel)
        self.meting("menu")
        try:
            self.log = open(os.path.join(THUIS, "app.log"), "w")
            self.app = subprocess.Popen(opdracht, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
            self.app_naam, self.app_start, self.app_stop = naam, time.monotonic(), None
        except OSError as fout:
            print("start niet:", fout, flush=True)
            self.duw(Bericht(self, naam, "Dit start niet.\nHaal hem opnieuw uit de winkel, of werk ZAKBOY OS bij.", icoon="fout"))
            self.thema()

    def laadscherm(self, naam, spel=None):
        """Meteen laten zien dat hij bezig is: starten duurt op een Zero 2 W een paar tellen."""
        u, v = self.u, self.verder
        d = spel or (v if v and v["naam"] == naam else None)
        p = self.plaatje(d) if d else None
        k = u.vlak(None)
        u.achtergrond(k, "leeg")
        if p:
            u.schaduw(0)
            u.zet_doos(p, 0)
        u.tekst(naam, 320, 272, 34, op(k), True, "midden", breed=592)
        u.tekst("Even laden", 320, 314, 22, op(k), lijn="midden")
        u.toon()

    def start_winkel_app(self, a):
        if a["id"] == self.stroom.motor_app:         # de motor heeft zelf niets te laten zien: dat doet Grote games
            return self.open("groot")
        if a["soort"] != "spel":
            self.zet_laatst({"soort": "app", "naam": a["naam"], "id": a["id"]})
        if a["soort"] == "site":
            self.open_app([PYTHON, os.path.join(HIER, "browser.py"), "--app",
                           json.dumps({k: a[k] for k in ("naam", "url", "pc", "zoom") if k in a})], a["naam"])
        elif a["soort"] == "python":
            self.open_app(["/usr/bin/env", "PYTHONPATH=" + HIER, "/usr/bin/python3", "-u", os.path.join(self.winkel.app_map(a), "main.py")], a["naam"])
        else:
            pad = os.path.join(DATA, "spellen", a["systeem"], a["bestanden"][0]["naam"])
            Spellen(self).kies((a["naam"], a["systeem"], pad))

    def app_tik(self, knoppen):
        code = self.app.poll()
        if code is not None:
            self.app = None
            self.log.close()
            self.vergeet_platen()            # er kan een nieuwe schermfoto zijn
            self._vorig = None               # en teken alles opnieuw: er stond een ander beeld
            self.stapel[0].bij()
            self.meting(self.app_naam)
            self.thema()
            if code not in (0, -15) and not self.app_stop:
                with open(os.path.join(THUIS, "app.log"), errors="replace") as f:
                    laatste = [r[-60:] for r in f.read().strip().splitlines()[-3:]]
                self.duw(Bericht(self, "Oeps", f"{self.app_naam[:30]} stopte vanzelf.\nProbeer het nog een keer.", icoon="fout", meer="\n".join(laatste)))
            elif self.spel and self.app_stop:        # home: het snelmenu van dit spel
                self.snelmenu(self.spel, bezig=True)
            elif self.pc_voor is not None:
                na_spelen(self, self.pc_voor)
            self.spel = self.pc_voor = None
            return
        if "home" in knoppen and not self.app_stop:
            self.app.terminate()         # netjes: RetroArch bewaart dan eerst je spel
            self.app_stop = time.monotonic()
        if self.app_stop and time.monotonic() - self.app_stop > 6:
            os.killpg(self.app.pid, 9)

    # --- hoofdlus ----------------------------------------------------------
    def invoer(self):
        uit = []
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                raise SystemExit
            if ev.type == pygame.VIDEORESIZE or ev.type == pygame.WINDOWSIZECHANGED:
                self.beeld = pygame.display.get_surface()
                self.u.nieuw_scherm(self.beeld)
                self._vorig = None
            if PROEF and ev.type == pygame.KEYDOWN and ev.key in self.TOETSEN:
                uit.append(self.TOETSEN[ev.key])
                self.toets_vast.add(self.TOETSEN[ev.key])
            if PROEF and ev.type == pygame.KEYUP and ev.key in self.TOETSEN:
                self.toets_vast.discard(self.TOETSEN[ev.key])
        return uit + self.knoppen.lees()

    def stap(self, dt, knoppen):
        self._nu += dt
        if self.nummer and not self.pauze and not pygame.mixer.music.get_busy():      # afgelopen: het volgende nummer
            self.speel(self.buur_nummer(1), self.rij_muziek)
        if "home" in knoppen:
            self.inst.bewaar()
            del self.stapel[1:]
            self.kijk_verder()
            self.stapel[0].vooraan()
            return
        self.stapel[-1].tik(dt, knoppen)

    def beeld_bij(self, knoppen=()):
        """Tekent alleen als er iets veranderd is. Geeft True als er getekend is."""
        s = self.stapel[-1]
        nu = (id(s), s.handtekening(), self.u.vers, self.klok, self.net, self.accu, self.nummer, self.pauze, self.tel if s.wakker else 0)
        if nu == self._vorig and not s.beweegt and not knoppen:
            return False
        s.teken(self.u)
        self.u.toon()
        self._vorig = nu
        self.beelden += 1
        return True

    def lus(self):
        klok, rust, bewoog, klaar = pygame.time.Clock(), 0.0, False, os.environ.pop("ZAKBOY_KLAAR", "")
        while True:
            s = self.stapel[-1]
            if self.app:                     # slapen tot er een knop komt: alle kracht naar het spel
                self.knoppen.wacht(0.1)
            elif not s.beweegt and rust >= 1:
                self.knoppen.wacht(0.15 if s.wakker or self.u.laadt else 0.5)
            dt = min(0.1, klok.tick(60) / 1000)
            knoppen = self.invoer()
            if self.app:
                self.app_tik(knoppen)
                if self.app and time.monotonic() > self.meet_op:
                    self.meet_op = time.monotonic() + 60
                    self.meting(self.app_naam)
                rust = 0
                continue
            rust = 0 if knoppen or self.vast else rust + dt
            self.stap(dt, knoppen)
            if self.app:                     # net gestart: het laadscherm laten staan
                continue
            if bewoog and s.beweegt and dt < 0.1:
                self.traagst = max(self.traagst, dt)
            bewoog = s.beweegt
            self.beeld_bij(knoppen)
            if klaar:                        # het menu staat er: start.sh hoeft niet meer op ons te letten
                open(klaar, "w").close()
                klaar = ""


if __name__ == "__main__":
    Zakboy().lus()

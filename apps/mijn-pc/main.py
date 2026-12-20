"""Mijn pc: het beeld van je pc op de case, met de knoppen als Xbox-controller. Voor Roblox en andere spellen op je pc.

Op de pc draait Sunshine (gratis, sunshine.lizardbyte.dev), hier moonlight-embedded (GPL-3.0, github.com/moonlight-stream/moonlight-embedded).
De case heeft geen stickjes. Daarom maken we een nagemaakte controller: pijltjes = lopen, L of Select ingehouden + pijltjes = rondkijken.
"""
import json
import os
import re
import select
import signal
import subprocess
import threading
import time

import evdev
from evdev import AbsInfo, UInput, ecodes as e

HIER = os.path.dirname(os.path.abspath(__file__))
ML = os.path.join(HIER, "moonlight", "bin", "moonlight")
SLEUTELS = os.path.expanduser("~/.config/zakboy/mijn-pc")
BEWAAR = os.path.join(SLEUTELS, "pc.json")
KLEUR = (190, 60, 110)
NAAM = "ZAKBOY controller"


def omgeving():
    lib = [os.path.join(HIER, "moonlight", m) for m in ("lib", "lib/aarch64-linux-gnu")]
    v = dict(os.environ, LD_LIBRARY_PATH=":".join(lib))
    v["SDL_GAMECONTROLLER_IGNORE_DEVICES"] = "0x045e/0x028e"        # de echte knoppen niet dubbel doorsturen
    return v


class Stuur(threading.Thread):
    """Leest de knoppen van de case en speelt een Xbox-controller met stickjes na."""
    RECHT = {304: e.BTN_SOUTH, 305: e.BTN_EAST, 307: e.BTN_NORTH, 308: e.BTN_WEST, 315: e.BTN_START}

    def __init__(self):
        super().__init__(daemon=True)
        stick, trek = AbsInfo(0, -32768, 32767, 16, 128, 0), AbsInfo(0, 0, 255, 0, 0, 0)
        self.uit = UInput({e.EV_KEY: [e.BTN_SOUTH, e.BTN_EAST, e.BTN_NORTH, e.BTN_WEST, e.BTN_TL, e.BTN_TR, e.BTN_SELECT, e.BTN_START, e.BTN_MODE, e.BTN_THUMBL, e.BTN_THUMBR],
                           e.EV_ABS: [(e.ABS_X, stick), (e.ABS_Y, stick), (e.ABS_RX, stick), (e.ABS_RY, stick), (e.ABS_Z, trek), (e.ABS_RZ, trek),
                                      (e.ABS_HAT0X, AbsInfo(0, -1, 1, 0, 0, 0)), (e.ABS_HAT0Y, AbsInfo(0, -1, 1, 0, 0, 0))]},
                          name=NAAM, vendor=0x045e, product=0x028f, version=0x110, bustype=3)
        self.pad = None
        for p in evdev.list_devices():
            d = evdev.InputDevice(p)
            if d.name != NAAM and e.BTN_SOUTH in d.capabilities().get(e.EV_KEY, []):
                self.pad = d
        self.x = self.y = 0
        self.kijk = self.gekeken = False

    def sticks(self):
        # rondkijken wat rustiger dan lopen, anders tolt de camera
        loop, kijk = ((0, 0), (self.x * 20000, self.y * 14000)) if self.kijk else ((self.x * 32767, self.y * 32767), (0, 0))
        for c, w in zip((e.ABS_X, e.ABS_Y, e.ABS_RX, e.ABS_RY), loop + kijk):
            self.uit.write(e.EV_ABS, c, w)

    def ding(self, ev):
        if ev.type == e.EV_KEY:
            if ev.code in self.RECHT:
                self.uit.write(e.EV_KEY, self.RECHT[ev.code], ev.value)
            elif ev.code == 311:                                    # R = schieten / gebruiken
                self.uit.write(e.EV_ABS, e.ABS_RZ, 255 * (ev.value > 0))
            elif ev.code in (310, 314):                             # L of Select ingehouden = rondkijken
                if ev.value and not self.kijk:
                    self.gekeken = False
                self.kijk = ev.value > 0
                self.sticks()
                if ev.code == 314 and not ev.value and not self.gekeken:
                    self.uit.write(e.EV_KEY, e.BTN_SELECT, 1)
                    self.uit.syn()
                    time.sleep(0.05)
                    self.uit.write(e.EV_KEY, e.BTN_SELECT, 0)
        elif ev.type == e.EV_ABS and ev.code in (e.ABS_HAT0X, e.ABS_HAT0Y, e.ABS_X, e.ABS_Y):
            w = ev.value if ev.code in (e.ABS_HAT0X, e.ABS_HAT0Y) else (ev.value > 16000) - (ev.value < -16000)
            if ev.code in (e.ABS_HAT0X, e.ABS_X):
                self.x = w
            else:
                self.y = w
            self.gekeken = self.gekeken or self.kijk
            self.sticks()
        self.uit.syn()

    def run(self):
        while self.pad:
            try:
                select.select([self.pad.fd], [], [])
                for ev in self.pad.read():
                    self.ding(ev)
            except OSError:
                return


class MijnPc:
    def __init__(self):
        from app import App
        self.App, self.a = App, App(15)
        self.fase, self.tekst, self.t, self.bord, self.p, self.n = "menu", "", "", None, None, 0
        os.makedirs(SLEUTELS, mode=0o700, exist_ok=True)
        try:
            with open(BEWAAR, encoding="utf-8") as f:
                self.pc = json.load(f)
        except (OSError, ValueError):
            self.pc = {"adres": "", "klaar": False}
        if not self.pc["adres"]:
            self.naar_bord()

    def bewaar(self):
        with open(BEWAAR, "w", encoding="utf-8") as f:
            json.dump(self.pc, f)

    def naar_bord(self):
        from toetsen import Bord
        self.bord, self.t, self.fase = Bord(), self.pc["adres"], "adres"

    @property
    def rijen(self):
        return (["Spelen"] if self.pc["klaar"] else ["Koppelen"]) + ["Adres: " + self.pc["adres"]] + (["Opnieuw koppelen"] if self.pc["klaar"] else []) + ["Uitleg"]

    def draai(self, *op):
        return subprocess.Popen([ML, *op, "-keydir", SLEUTELS, self.pc["adres"]], env=omgeving(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def koppel(self):
        self.fase, self.tekst = "wacht", "Je pc zoeken..."

        def werk():
            p = self.p = self.draai("pair")
            klok = threading.Timer(120, p.kill)
            klok.start()
            alles = ""
            for r in p.stdout:
                alles += r
                print("moonlight:", r.rstrip(), flush=True)
                pin = re.search(r"\b(\d{4})\b", r) if "PIN" in r.upper() else None
                if pin:
                    self.tekst = f"Pincode: {pin[1]}\nTyp die op je pc in Sunshine,\nbij het kopje PIN."
            p.wait()
            klok.cancel()
            if self.fase != "wacht":
                return
            if "Succesfully paired" in alles or "Successfully paired" in alles or "already paired" in alles.lower():
                self.pc["klaar"] = True
                self.bewaar()
                self.fase, self.tekst = "melding", "Gekoppeld!"
            else:
                self.fase, self.tekst = "melding", "Koppelen lukte niet.\nStaat Sunshine aan op je pc?\nKlopt het adres?"
        threading.Thread(target=werk, daemon=True).start()

    def speel(self):
        """Scherm vrijgeven, streamen, en daarna het menu terug."""
        import pygame
        a = self.a
        a.balk("Mijn pc", KLEUR)
        a.doek.tekst("Verbinden...", 160, 100, 14, lijn="midden")
        a.doek.tekst("Select + Start = stoppen", 160, 126, 10, lijn="midden")
        a.toon()
        stuur = Stuur()
        stuur.start()
        time.sleep(0.6)
        a.pad.dev and a.pad.dev.close()
        pygame.quit()
        begin = time.monotonic()
        with open(os.path.join(SLEUTELS, "stroom.log"), "w") as log:
            self.p = subprocess.Popen([ML, "stream", "-app", "Desktop", "-width", "640", "-height", "480", "-fps", "30", "-bitrate", "2500", "-codec", "h264",
                                       "-packetsize", "1024", "-nosops", "-platform", "sdl", "-keydir", SLEUTELS, self.pc["adres"]],
                                      env=omgeving(), stdout=log, stderr=subprocess.STDOUT)
            code = self.p.wait()
        stuur.pad = None
        stuur.uit.close()
        print("stroom gestopt", code, flush=True)
        self.a = self.App(15)
        if code or time.monotonic() - begin < 8:
            with open(os.path.join(SLEUTELS, "stroom.log"), errors="replace") as f:
                r = f.read().strip().splitlines()
            print("\n".join(r[-12:]), flush=True)
            self.fase, self.tekst = "melding", "Verbinden lukte niet.\nStaat je pc aan met Sunshine?\n" + (r[-1][:44] if r else "")

    def toets(self, k):
        if self.fase == "adres":
            if k in ("op", "neer", "links", "rechts"):
                self.bord.beweeg(k)
            elif k == "a":
                self.t += self.bord.teken
            elif k == "x":
                self.bord.wissel()
            elif k == "b":
                if not self.t:
                    self.a.stop()
                self.t = self.t[:-1]
            elif k == "start" and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", self.t):
                if self.t != self.pc["adres"]:
                    self.pc = {"adres": self.t, "klaar": False}
                    self.bewaar()
                self.fase = "menu"
        elif self.fase in ("melding", "uitleg"):
            if k in "ab":
                self.fase = "menu"
        elif self.fase == "wacht":
            if k == "b":
                self.fase = "menu"
                self.p and self.p.poll() is None and self.p.kill()
        elif k == "b":
            self.a.stop()
        elif k in ("op", "neer"):
            self.n = (self.n + (1 if k == "neer" else -1)) % len(self.rijen)
        elif k in ("a", "start"):
            r = self.rijen[self.n]
            if r == "Spelen":
                self.speel()
            elif "oppelen" in r:
                self.koppel()
            elif r == "Uitleg":
                self.fase = "uitleg"
            else:
                self.naar_bord()

    def teken(self):
        from app import WIT, GRIJS, ZWART
        a, d = self.a, self.a.doek
        if self.fase == "adres":
            a.balk("Adres van je pc", KLEUR, "A typ   B wis   X ander blad   Start klaar")
            d.blok(8, 36, 304, 28, WIT)
            d.tekst(self.t[-26:] + "_", 14, 41, 14, ZWART)
            for r, rij in enumerate(self.bord.rijen):
                for k, c in enumerate(rij):
                    op = (r, k) == (self.bord.r, self.bord.k)
                    d.blok(10 + k * 30, 76 + r * 35, 29, 34, WIT if op else (44, 44, 50))
                    d.tekst(c, 24.5 + k * 30, 82 + r * 35, 15, ZWART if op else WIT, lijn="midden")
        elif self.fase == "uitleg":
            a.balk("Uitleg", KLEUR, "B terug")
            for i, r in enumerate(["1. Zet Sunshine op je pc:", "    sunshine.lizardbyte.dev", "    en ViGEmBus, voor de knoppen.", "2. Koppelen: typ de pincode op je pc.", "3. Spelen: je ziet je bureaublad.", "    Start daar Roblox.",
                                   "Pijltjes = lopen    A = springen", "L of Select + pijltjes = rondkijken", "R = schieten of gebruiken", "Select + Start = stoppen"]):
                d.tekst(r, 10, 32 + i * 19, 12)
        elif self.fase == "menu":
            a.balk("Mijn pc", KLEUR, "A kies   B terug")
            self.n = min(self.n, len(self.rijen) - 1)
            for i, r in enumerate(self.rijen):
                op = i == self.n
                if op:
                    d.blok(0, 31 + i * 27, 320, 26, WIT)
                d.tekst(d.knip(r, 13, 300), 10, 36 + i * 27, 13, ZWART if op else WIT)
        else:
            a.balk("Mijn pc", KLEUR, "B stop" if self.fase == "wacht" else "A goed")
            for i, r in enumerate(self.tekst.split("\n")):
                d.tekst(r, 10, 44 + i * 22, 14 if i == 0 else 12)
        a.toon()

    def lus(self):
        while self.a.open:
            for k in self.a.knoppen():
                self.toets(k)
            self.teken()


if __name__ == "__main__":
    m = MijnPc()

    def uit(*_):
        if m.p and m.p.poll() is None:
            m.p.terminate()
            try:
                m.p.wait(3)
            except subprocess.TimeoutExpired:
                m.p.kill()
        os._exit(0)
    signal.signal(signal.SIGTERM, uit)
    m.lus()

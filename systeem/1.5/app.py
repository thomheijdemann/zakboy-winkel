"""Voor apps uit de winkel: scherm, knoppen en tekenen in een paar regels.

    from app import App
    a = App()
    while a.open:
        for k in a.knoppen(): ...        # op neer links rechts a b x y start select l r
        a.doek.vul(...); a.toon()
B of home afhandelen: a.stop(). Select + Start (home) doet het menu van ZAKBOY zelf.
"""
import os
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from knoppen import Knoppen
from teken import Doek, ZWART, WIT, GRIJS

PROEF = "--proef" in sys.argv
TOETSEN = {pygame.K_UP: "op", pygame.K_DOWN: "neer", pygame.K_LEFT: "links", pygame.K_RIGHT: "rechts", pygame.K_z: "a", pygame.K_x: "b",
           pygame.K_a: "x", pygame.K_s: "y", pygame.K_RETURN: "start", pygame.K_RSHIFT: "select", pygame.K_q: "l", pygame.K_w: "r"}


class App:
    def __init__(self, beelden=30):
        pygame.display.init()
        pygame.font.init()
        maat = tuple(int(x) for x in os.environ.get("ZAKBOY_MAAT", "640x480").split("x")) if PROEF else (0, 0)
        self.beeld = pygame.display.set_mode(maat, 0 if PROEF else pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
        self.doek, self.pad, self.open, self.klok, self.beelden, self.dt = Doek(self.beeld), Knoppen(), True, pygame.time.Clock(), beelden, 0
        self._vast = set()

    @property
    def vast(self):
        return set(self.pad.vast) | self._vast

    def knoppen(self):
        self.dt = min(0.1, self.klok.tick(self.beelden) / 1000)
        uit = []
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.open = False
            if ev.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
                self.beeld = pygame.display.get_surface()
                self.doek = Doek(self.beeld)
            if PROEF and ev.type == pygame.KEYDOWN and ev.key in TOETSEN:
                uit.append(TOETSEN[ev.key])
                self._vast.add(TOETSEN[ev.key])
            if PROEF and ev.type == pygame.KEYUP and ev.key in TOETSEN:
                self._vast.discard(TOETSEN[ev.key])
        return uit + [k for k in self.pad.lees() if k != "home"]

    def balk(self, titel, kleur, hulp=""):
        d = self.doek
        d.vul(ZWART)
        d.blok(0, 0, 320, 26, kleur)
        d.tekst(titel, 8, 2, 16, WIT, True)
        d.tekst(hulp, 8, 224, 9, GRIJS)

    def toon(self):
        pygame.display.flip()

    def stop(self):
        self.open = False

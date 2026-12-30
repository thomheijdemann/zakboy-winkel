"""LibreQuake: een heel vrij 3D-schietspel (BSD) op de motor QuakeSpasm (GPL-2.0). Start meteen in het spel, zonder toetsenbord."""
import os

from vlak import DATA, HIER, MELDING, Venster, bewaar, klaarzetten, lees_stand, speel

THUIS = os.path.join(DATA, "opgeslagen", "librequake")        # opgeslagen spellen: ook op de pc te zien, en mee in de reservekopie
SAVE = os.path.join(THUIS, "id1", "verder.sav")
STAND = os.path.join(THUIS, "stand.json")
LICHT = [("Donker", 0), ("Gewoon", .6), ("Fel", .75)]       # zak_licht: zie bouw/zwaar/qs-zakboy.py
KNOPPEN = [("Op en neer", "vooruit en achteruit"), ("Links en rechts", "draaien"), ("L en R", "opzij stappen"), ("X", "schieten"), ("A", "springen (en omhoog zwemmen)"),
           ("Y", "volgend wapen"), ("B", "vorig wapen"), ("Start", "menu, met bewaren"), ("Home", "stoppen, hij onthoudt waar je was")]
# hoger richten hoeft niet: sv_aim laat je schot vanzelf naar de vijand voor je gaan, ook als die hoger staat
CFG = """// ZAKBOY: wordt bij elke start opnieuw gemaakt
unbindall
bind UPARROW +forward
bind DOWNARROW +back
bind LEFTARROW +left
bind RIGHTARROW +right
bind LSHOULDER +moveleft
bind RSHOULDER +moveright
bind XBUTTON +attack
bind ABUTTON +jump
bind YBUTTON "impulse 10"
bind BBUTTON "impulse 12"
bind TAB +showscores
bind ESCAPE togglemenu
-mlook
sv_aim 0.93
cl_alwaysrun 1
cl_yawspeed 130
lookspring 1
crosshair 1
gl_texturemode GL_LINEAR_MIPMAP_LINEAR
r_particles 1
gamma 1
contrast 1
zak_licht {licht}
r_shadows 0
r_dynamic 1
gl_flashblend 0
scr_sbarscale 2
scr_menuscale 2
scr_conscale 2
scr_showfps {fps}
host_maxfps 60
volume 0.8
bgmvolume {muziek}
"""


def main():
    v = Venster("LibreQuake")
    stand, melding, kies, nieuw = lees_stand(STAND, {"licht": 1, "muziek": True}), MELDING, 0, True
    spelmap = klaarzetten(v, "librequake", ["id1"])
    if not spelmap:
        return
    plaat = os.path.join(HIER, "plaat.png")

    def rijen():
        r = [("verder", "Verder spelen", "")] if os.path.exists(SAVE) else []
        return r + [("nieuw", "Nieuw spel", ""), ("licht", "Licht", LICHT[stand["licht"] % 3][0]), ("muziek", "Muziek", "Aan" if stand["muziek"] else "Uit"),
                    ("knoppen", "Knoppen", "")]

    def start(verder):
        m = os.path.join(THUIS, "id1")
        os.makedirs(m, exist_ok=True)
        # quake.rc leest autoexec.cfg als laatste: onze knoppen gaan dus altijd voor
        bewaar(os.path.join(m, "autoexec.cfg"), CFG.format(licht=LICHT[stand["licht"] % 3][1], muziek="0.6" if stand["muziek"] else "0", fps=int("ZAKBOY_FPS" in os.environ)))
        op = [os.path.join(HIER, "motor", "quakespasm"), "-basedir", spelmap, "-userdir", THUIS, "-fullscreen", "-width", "640", "-height", "480", "-bpp", "32", "-heapsize", "65536", "-zone", "1024"]
        op += ["+load", "verder"] if verder else ["+map", "start"]
        speel(v, op, os.path.join(THUIS, "log.txt"), {"HOME": THUIS, "XDG_CACHE_HOME": os.path.expanduser("~/.cache"), "vblank_mode": "1"})

    while v.open:
        for k in v.knoppen():
            nieuw, melding, r = True, "" if k else melding, rijen()
            wat = r[kies % len(r)][0]
            if k == "b":
                v.open = False
            elif k in ("op", "neer"):
                kies = (kies + (1 if k == "neer" else -1)) % len(r)
            elif wat in ("licht", "muziek") and k in ("links", "rechts", "a"):
                stand[wat] = (stand[wat] + (-1 if k == "links" else 1)) % 3 if wat == "licht" else not stand[wat]
                bewaar(STAND, stand)
            elif k in ("a", "start"):
                if wat == "knoppen" and k == "a":
                    v.knoppen_scherm(KNOPPEN)
                else:
                    start(r[0][0] == "verder" if k == "start" else wat == "verder")
        if nieuw and v.open:
            nieuw, r = False, rijen()
            kies %= len(r)
            v.begin("Vecht je door oude kastelen vol monsters")
            v.plaat(plaat, 400, 104, 216, 216)
            v.lijst([(t, w) for _, t, w in r], kies, breed=360)
            v.lap(melding or "Loop in de zaal door een poort: easy is makkelijk, normal gewoon, hard moeilijk.", 24, 366, 592, 20, hooguit=2)
            v.hulp([("a", "Kies")] + ([("<>", "Anders")] if r[kies][0] in ("licht", "muziek") else []) + [("start", "Meteen spelen"), ("b", "Terug")])
            v.toon()


if __name__ == "__main__":
    main()

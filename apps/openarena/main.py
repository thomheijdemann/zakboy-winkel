"""OpenArena: een vrij 3D-arenaspel (GPL-2.0) op de motor ioquake3 (GPL-2.0). Jij tegen spelers van de computer. Geen internet nodig, en er gaat ook niets naar internet."""
import os

from vlak import DATA, HIER, MELDING, Venster, bewaar, klaarzetten, lees_stand, speel

THUIS = os.path.join(DATA, "opgeslagen", "openarena")
STAND = os.path.join(THUIS, "stand.json")
BANEN = [("Aggressor", "aggressor"), ("Kaos", "kaos2"), ("Hydronex", "hydronex2"), ("Lava-arena", "am_lavaarena"), ("Het huis", "oa_shouse"), ("Sleekgrinder", "sleekgrinder"),
         ("Arena 1", "oa_dm1"), ("Arena 2", "oa_dm2"), ("Arena 3", "oa_dm3"), ("Arena 4", "oa_dm4"), ("Arena 5", "oa_dm5"), ("Arena 6", "oa_dm6"), ("Arena 7", "oa_dm7")]
VLAG = [("Vlag 1", "oa_ctf2"), ("Vlag 2", "oa_bases3"), ("Vlag 3", "ps9ctf")]
SOORTEN = ["Ieder voor zich", "Twee teams", "Pak de vlag"]
NIVEAUS = ["Heel makkelijk", "Makkelijk", "Gewoon", "Moeilijk", "Heel moeilijk"]
LICHT = [("Donker", 1, 1), ("Gewoon", 1.4, 1.2), ("Fel", 1.8, 1.4)]          # r_gamma en r_intensity: worden bij het laden in de plaatjes gerekend, kost dus geen snelheid
SPELERS = ["Sarge", "Penguin", "Skelebot", "Merman", "Gargoyle", "Kyonshi", "Major", "Beret", "Sergei", "Grism"]
KNOPPEN = [("Op en neer", "vooruit en achteruit"), ("Links en rechts", "draaien"), ("L en R", "opzij stappen"), ("X", "schieten"), ("A", "springen"),
           ("Y", "volgend wapen"), ("B", "inzoomen"), ("Select", "wie staat er voor?"), ("Start", "menu"), ("Home", "stoppen")]
CFG = """// ZAKBOY: wordt bij elke start opnieuw gemaakt
unbindall
bind PAD0_DPAD_UP +forward
bind PAD0_DPAD_DOWN +back
bind PAD0_DPAD_LEFT +left
bind PAD0_DPAD_RIGHT +right
bind PAD0_LEFTSHOULDER +moveleft
bind PAD0_RIGHTSHOULDER +moveright
bind PAD0_X +attack
bind PAD0_A +moveup
bind PAD0_Y weapnext
bind PAD0_B +zoom
bind PAD0_BACK +scores
seta cl_run 1
seta cl_yawspeed 150
seta cl_zakricht 1
seta cg_autoswitch 1
seta cg_drawCrosshair 4
seta cg_drawFPS {fps}
seta cg_fov 90
seta name "Jij"
seta model sarge
seta headmodel sarge
seta s_volume 0.8
seta s_musicvolume {muziek}
"""


def main():
    v = Venster("OpenArena")
    stand = lees_stand(STAND, {"soort": 0, "baan": 0, "vijanden": 3, "niveau": 0, "licht": 1, "muziek": True})
    melding, kies, nieuw = MELDING, 0, True
    thuis = klaarzetten(v, "openarena", ["baseoa"])
    if not thuis:
        return
    banen = lambda: VLAG if stand["soort"] % 3 == 2 else BANEN

    def rijen():
        return [("speel", "Spelen", ""), ("baan", "Waar", banen()[stand["baan"] % len(banen())][0]), ("soort", "Wat", SOORTEN[stand["soort"] % 3]),
                ("vijanden", "Tegenstanders" if stand["soort"] % 3 == 0 else "Andere spelers", str(stand["vijanden"])), ("niveau", "Niveau", NIVEAUS[stand["niveau"] % 5]),
                ("licht", "Licht", LICHT[stand["licht"] % 3][0]), ("muziek", "Muziek", "Aan" if stand["muziek"] else "Uit"), ("knoppen", "Knoppen", "")]

    def start():
        soort, baan = stand["soort"] % 3, banen()[stand["baan"] % len(banen())][1]
        cfg = CFG.format(fps=int("ZAKBOY_FPS" in os.environ), muziek="0.5" if stand["muziek"] else "0")
        teams = ["" if soort == 0 else ("blue" if i % 2 == 0 else "red") for i in range(stand["vijanden"])]
        regels = [f"addbot {SPELERS[i % len(SPELERS)]} {stand['niveau'] % 5 + 1} {t or 'free'} {i * 400}" for i, t in enumerate(teams)]
        # wachten tot de baan er staat: pas dan kunnen de anderen erbij
        bewaar(os.path.join(thuis, "baseoa", "zakboy.cfg"), "wait 60\n" + "\n".join(regels) + "\n")
        zet = {"fs_basepath": os.path.join(HIER, "motor"), "fs_homepath": thuis, "com_basegame": "baseoa", "com_homepath": "", "vm_game": 0, "vm_cgame": 0, "vm_ui": 0,
               "net_enabled": 0, "sv_pure": 0, "com_hunkMegs": 72, "com_zoneMegs": 16, "com_soundMegs": 8, "com_introplayed": 1, "in_joystick": 1, "in_nograb": 1,
               "r_mode": -1, "r_customwidth": 640, "r_customheight": 480, "r_fullscreen": 1, "r_picmip": 0, "r_gamma": LICHT[stand["licht"] % 3][1], "r_intensity": LICHT[stand["licht"] % 3][2], "r_mapOverBrightBits": 2, "con_notifytime": 0, "r_colorbits": 24, "r_depthbits": 24, "r_stencilbits": 0,
               "r_textureMode": "GL_LINEAR_MIPMAP_NEAREST", "r_ext_compressed_textures": 0, "r_ext_multisample": 0, "r_vertexLight": 0, "r_dynamiclight": 0, "r_flares": 0, "r_bloom": 0,
               "r_swapInterval": 1, "r_subdivisions": 20, "r_lodbias": 1, "cg_shadows": 0, "cg_marks": 0, "cg_brassTime": 0, "cg_simpleItems": 0, "com_maxfps": 60, "com_blood": 0, "cg_gibs": 0,
               "s_khz": 22, "s_useOpenAL": 0, "bot_enable": 1, "g_gametype": [0, 3, 4][soort], "g_spskill": stand["niveau"] % 5 + 1, "fraglimit": 15, "capturelimit": 5, "timelimit": 10,
               "g_doWarmup": 0, "g_teamAutoJoin": 1, "sv_maxclients": 12}
        # de motor neemt hooguit 32 opdrachten aan bij het starten: alleen wat er voor de instellingen al moet zijn gaat daar, de rest in autoexec.cfg
        eerst = ("fs_basepath", "fs_homepath", "com_basegame", "com_homepath", "com_hunkMegs", "com_zoneMegs", "com_soundMegs", "com_introplayed", "sv_pure", "vm_game", "vm_cgame", "vm_ui")
        op = [os.path.join(HIER, "motor", "openarena")]
        for k in eerst:
            op += ["+set", k, str(zet[k])]
        bewaar(os.path.join(thuis, "baseoa", "autoexec.cfg"), cfg + "".join(f'set {k} "{w}"\n' for k, w in zet.items() if k not in eerst))
        op += ["+map", baan, "+exec", "zakboy.cfg"]
        speel(v, op, os.path.join(THUIS, "log.txt"), {"HOME": THUIS, "XDG_CACHE_HOME": os.path.expanduser("~/.cache"), "vblank_mode": "1"})

    while v.open:
        for k in v.knoppen():
            nieuw, melding, r = True, "" if k else melding, rijen()
            wat = r[kies][0]
            if k == "b":
                v.open = False
            elif k in ("op", "neer"):
                kies = (kies + (1 if k == "neer" else -1)) % len(r)
            elif k == "start" or (wat == "speel" and k == "a"):
                start()
            elif wat == "knoppen" and k == "a":
                v.knoppen_scherm(KNOPPEN)
            elif k in ("links", "rechts", "a") and wat not in ("speel", "knoppen"):
                d = -1 if k == "links" else 1
                if wat == "muziek":
                    stand[wat] = not stand[wat]
                elif wat == "vijanden":
                    stand[wat] = (stand[wat] - 1 + d) % 7 + 1
                else:
                    stand[wat] = (stand[wat] + d) % {"baan": len(banen()), "soort": 3, "niveau": 5, "licht": 3}[wat]
                bewaar(STAND, stand)
        if nieuw and v.open:
            nieuw, r = False, rijen()
            baan = banen()[stand["baan"] % len(banen())]
            v.begin("Snelle gevechten in een arena")
            v.plaat(os.path.join(HIER, "banen", baan[1] + ".png"), 432, 104, 184, 184)
            v.tekst(baan[0], 432, 296, 22, vet=True, breed=184)
            v.lijst([(t, w) for _, t, w in r], kies, breed=392, hoog=40, zie=8)
            if melding:
                v.lap(melding, 432, 330, 192, 18, hooguit=4)
            v.hulp([("a", "Kies")] + ([("<>", "Anders")] if r[kies][0] not in ("speel", "knoppen") else []) + [("start", "Meteen spelen"), ("b", "Terug")])
            v.toon()


if __name__ == "__main__":
    main()

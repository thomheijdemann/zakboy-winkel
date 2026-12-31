"""Neverputt: minigolf in 3D (GPL-2.0). Het spel zelf, met eigen menu's in het Nederlands."""
import os

from vlak import DATA, HIER, MELDING, Venster, bewaar, klaarzetten, speel

THUIS = os.path.join(DATA, "opgeslagen", "neverputt")
KNOPPEN = [("Links, rechts", "richten"), ("Op, neer", "harder of zachter slaan"), ("A", "slaan, en kiezen in de menu's"), ("X", "vasthouden: heel precies richten"), ("B", "terug"), ("Start", "pauze"),
           ("Home", "stoppen")]
VAST = {"fullscreen": 1, "width": 640, "height": 480, "reflection": 0, "shadow": 1, "background": 1, "multisample": 0, "aniso": 0, "mipmap": 1, "textures": 1, "vsync": 1,
        "audio_buff": 2048, "sound_volume": 9, "music_volume": 5, "language": "nl", "fps": int("ZAKBOY_FPS" in os.environ), "highdpi": 0,
        # de knoppen van de case zoals SDL ze telt
        "joystick_button_a": 0, "joystick_button_b": 1, "joystick_button_x": 2, "joystick_button_y": 3, "joystick_button_l1": 4, "joystick_button_r1": 5,
        "joystick_button_select": 6, "joystick_button_start": 7, "joystick_dpad_l": 20, "joystick_dpad_r": 21, "joystick_dpad_u": 22, "joystick_dpad_d": 23}


def instellen():
    """Onze waarden erin zetten en de rest laten staan (het spel schrijft daar zelf ook in)."""
    pad = os.path.join(THUIS, ".neverball", "neverballrc")
    oud = {}
    try:
        with open(pad, encoding="utf-8", errors="replace") as f:
            for r in f:
                k = r.split(None, 1)
                if len(k) == 2:
                    oud[k[0]] = k[1].strip()
    except OSError:
        oud = {"player": "Speler"}
    vrij = ("sound_volume", "music_volume", "language")
    oud.update({k: str(w) for k, w in VAST.items() if k not in vrij or k not in oud})
    bewaar(pad, "".join(f"{k:<25} {w}\n" for k, w in oud.items()))


def main():
    v, melding, kies, nieuw = Venster("Neverputt"), MELDING, 0, True
    spelmap = klaarzetten(v, "neverputt", ["data"])
    if not spelmap:
        return
    rijen = [("Spelen", ""), ("Knoppen", "")]
    while v.open:
        for k in v.knoppen():
            nieuw, melding = True, "" if k else melding
            if k == "b":
                v.open = False
            elif k in ("op", "neer"):
                kies = 1 - kies
            elif k == "start" or (k == "a" and kies == 0):
                instellen()
                speel(v, [os.path.join(HIER, "motor", "neverputt"), "--data", os.path.join(spelmap, "data")], os.path.join(THUIS, "log.txt"),
                                     {"HOME": THUIS, "XDG_CACHE_HOME": os.path.expanduser("~/.cache"), "NEVERBALL_LOCALE": os.path.join(HIER, "locale"), "LC_ALL": "en_GB.UTF-8",
                                      "LANGUAGE": "nl", "vblank_mode": "1"})
            elif k == "a":
                v.knoppen_scherm(KNOPPEN)
        if nieuw and v.open:
            nieuw = False
            v.begin("Minigolf in 3D, alleen of om de beurt")
            v.plaat(os.path.join(HIER, "plaat.png"), 400, 104, 216, 216)
            v.lijst(rijen, kies, breed=360)
            v.lap(melding or "Zo weinig mogelijk slagen. Tot vier spelers: geef de case door.", 24, 220, 350, 22, hooguit=5)
            v.hulp([("a", "Kies"), ("start", "Meteen spelen"), ("b", "Terug")])
            v.toon()


if __name__ == "__main__":
    main()

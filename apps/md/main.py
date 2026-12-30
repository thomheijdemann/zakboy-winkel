"""MD: Mega Drive, Master System en Game Gear, met PicoDrive (vrij te gebruiken, niet te koop)."""
import console

OPTIES = {
    "picodrive_drc": "enabled",
    "picodrive_renderer": "accurate",
    "picodrive_sound_rate": "44100",
    "picodrive_frameskip": "disabled",
    "picodrive_input1": "3 button pad",
}
KEUZES = {"zes": ("Controller", ("3 knoppen", "6 knoppen"), {"picodrive_input1": "3 button pad"}, {"picodrive_input1": "6 button pad"}, {}, {})}
KNOPPEN = [("Pijltjes", "lopen en kiezen"), ("Y", "A"), ("B", "B"), ("A", "C"), ("L, X en R", "X, Y en Z (bij zes knoppen)"), ("Start", "Start"),
           ("Select + X", "bewaren"), ("Select + Y", "laden wat je bewaarde"), ("Home", "stoppen, hij onthoudt waar je was")]
UITLEG = ("Zet je eigen spellen op de kaart, in de map\nZAKBOY > spellen > md.\n"
          "Voor de Mega Drive, Master System en Game Gear.\n\n"
          "Goed is: .md, .gen, .smd, .bin, .sms en .gg.")

if __name__ == "__main__":
    console.main("md", "Mega Drive", "picodrive_libretro.so", "PicoDrive", (".md", ".gen", ".smd", ".bin", ".sms", ".gg", ".68k"), OPTIES, KEUZES, KNOPPEN, UITLEG)

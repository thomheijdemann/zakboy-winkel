"""PS1: PlayStation-spellen die je zelf hebt, met PCSX-ReARMed (GPL-2.0). Geen BIOS van Sony nodig: de motor heeft een eigen vervanger."""
import console

OPTIES = {
    "pcsx_rearmed_bios": "HLE",                       # nooit een BIOS zoeken: wij leveren er geen
    "pcsx_rearmed_drc": "enabled",
    "pcsx_rearmed_frameskip_type": "auto",            # komt de Pi tijd tekort, dan een beeld overslaan in plaats van haperend geluid
    "pcsx_rearmed_dithering": "disabled",
    "pcsx_rearmed_spu_interpolation": "off",
    "pcsx_rearmed_spu_reverb": "enabled",
    "pcsx_rearmed_gpu_thread_rendering": "auto",      # tekenen op een andere kern
    "pcsx_rearmed_neon_enhancement_no_main": "disabled",
    "pcsx_rearmed_memcard1": "libretro",
}
KEUZES = {
    # de case heeft maar twee knoppen bovenop: L en R kunnen ook L2 en R2 zijn
    "l2": ("L en R zijn", ("L1 en R1", "L2 en R2"), {}, {}, {"input_player1_l_btn": 4, "input_player1_r_btn": 5, "input_player1_l2_btn": "nul", "input_player1_r2_btn": "nul"},
           {"input_player1_l_btn": "nul", "input_player1_r_btn": "nul", "input_player1_l2_btn": 4, "input_player1_r2_btn": 5}),
    "scherp": ("Scherper 3D (kost snelheid)", ("Uit", "Aan"), {"pcsx_rearmed_neon_enhancement_enable": "disabled"}, {"pcsx_rearmed_neon_enhancement_enable": "enabled"}, {}, {}),
}
KNOPPEN = [("Pijltjes", "lopen en kiezen"), ("B", "Kruis"), ("A", "Rondje"), ("Y", "Vierkant"), ("X", "Driehoek"), ("L en R", "L1 en R1 (L2 en R2 bij Keuzes)"),
           ("Select + X", "bewaren"), ("Select + Y", "laden wat je bewaarde"), ("Home", "stoppen, hij onthoudt waar je was")]
UITLEG = ("Zet je eigen PS1-spellen op de kaart, in de map\nZAKBOY > spellen > ps1.\n"
          "Dat mag met spellen die je zelf op schijf hebt.\n\n"
          "Goed is: .chd, .pbp, of .cue met .bin erbij.\n"
          "Zet .cue en .bin samen in de map.")

if __name__ == "__main__":
    console.main("ps1", "PlayStation", "pcsx_rearmed_libretro.so", "PCSX-ReARMed", (".cue", ".chd", ".pbp", ".m3u", ".img", ".iso", ".bin", ".exe"),
                 OPTIES, KEUZES, KNOPPEN, UITLEG)

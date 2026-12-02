"""Compare both rotating Legacy titles to built Red and Blue Full Color ROMs.

Run with PyBoy 2.x. Pass the Legacy ROM, its native .sym file, and the Full
Color checkout containing pokered.gbc, pokeblue.gbc and their .sym files.
"""

import argparse
import io
from pathlib import Path

from pyboy import PyBoy


def symbol_addresses(path):
    symbols = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if len(fields) == 2 and ":" in fields[0]:
            bank, address = fields[0].split(":")
            symbols[fields[1]] = int(bank, 16), int(address, 16)
    return symbols


def capture(rom, symbols_path, style, legacy):
    symbols = symbol_addresses(symbols_path)
    ram = bytearray(32768)
    name = ("Red", "Blue")[style - 1]
    if legacy:
        bank, address = symbols["sIntroStyleMagic"]
        offset = bank * 0x2000 + address - 0xa000
        ram[offset:offset + 3] = b"YL" + bytes([style])
    game = PyBoy(str(rom), window="null", cgb=True, ram_file=io.BytesIO(ram), sound_emulated=False)
    try:
        game.set_emulation_speed(0)
        table = name + "TitleMons" if legacy else "TitleMons"
        bank, address = symbols[table]
        expected = set(game.memory[bank, address:address + 16])
        assert len(expected) == 16, (rom, table, expected)

        # This loop starts after the first bounce or the next slide has settled.
        # Let the game select its own species and run its normal portrait loader.
        loop = ("ClassicTitleScreen" if legacy else "DisplayTitleScreen") + ".awaitUserInterruptionLoop"
        arrivals = []
        game.hook_register(*symbols[loop], lambda _: arrivals.append(game.memory[symbols["wTitleMonSpecies"][1]]), None)
        portraits = {}
        for _ in range(5000):
            game.tick(30, False)
            if not arrivals:
                continue
            species = arrivals.pop()
            assert species in expected
            if species in portraits:
                continue
            game.tick(6, False)
            # Hide the trainer for one frame so its hand and palette cannot
            # affect the comparison of the full 7 × 7 background tile portrait.
            lcdc = game.memory[0xff40]
            game.memory[0xff40] = lcdc & ~2
            game.tick()
            portrait = game.screen.image.crop((40, 80, 96, 136)).convert("RGB")
            game.memory[0xff40] = lcdc
            assert len(portrait.getcolors()) >= 2, (rom, species, "blank portrait")
            portraits[species] = portrait.tobytes()
            if portraits.keys() == expected:
                return portraits
        raise AssertionError((rom, "title rotation missing species", expected - portraits.keys()))
    finally:
        game.stop(False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("symbols", type=Path)
    parser.add_argument("full_color_checkout", type=Path)
    args = parser.parse_args()
    for style, name in enumerate(("red", "blue"), 1):
        reference = args.full_color_checkout / f"poke{name}.gbc"
        expected = capture(reference, reference.with_suffix(".sym"), style, False)
        actual = capture(args.rom, args.symbols, style, True)
        assert actual.keys() == expected.keys(), (name, "species tables differ")
        for species in expected:
            assert actual[species] == expected[species], (name, f"species ID {species:#04x}", "pixel mismatch")
        print(f"{name.title()} title verified all {len(actual)} portraits")


if __name__ == "__main__":
    main()

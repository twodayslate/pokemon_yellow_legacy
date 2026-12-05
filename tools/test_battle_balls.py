"""Check the party indicators rendered during battle openings in PyBoy."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_field_colors import hardware_colors, remap, rom_bytes
from test_shinies import Game, SPECIES, addr, packed_name


def check_row(g, start, x, y, dx, tiles, cgb, settled):
    data = bytes(g.mem[0xfe00 + start * 4:0xfe00 + (start + 6) * 4])
    row = list(iter_unpack("4B", data))
    if [(sy, sx, tile) for sy, sx, tile, _ in row] != [
            (y, x + i * dx, tile) for i, tile in enumerate(tiles)]:
        return False
    if cgb and settled:
        # PyBoy can expose the next OAM DMA before its pixels reach the screen.
        pixels = g.gb.screen.image
        assert pixels.getpixel((x - 4, y - 14))[:3] == (224, 40, 40)
        assert pixels.getpixel((x - 4, y - 10))[:3] == (248, 248, 248)
        for _, sx, tile, _ in row:
            if tile == 0x34:  # the hollow ring must stand out against white
                assert pixels.getpixel((sx - 5, y - 15))[:3] == (24, 24, 24)
    if cgb:
        for slot in {flags & 7 for _, _, _, flags in row}:
            assert hardware_colors(g, 0xff6a, slot) == bytes.fromhex("ff7f ff7f bc14 630c")
    else:
        assert all(flags & 0x10 == 0 for _, _, _, flags in row)
        assert bytes(g.mem[0x8310:0x8350]) == rom_bytes(g, "PokeballTileGraphics", 0, 64)
    return True


def opening(g, kind, cgb, hp):
    player = [0x31, 0x32, 0x33, 0x31, 0x34, 0x34]  # healthy, status, fainted, healthy, two empty
    opponent = [0x31, 0x31, 0x34, 0x34, 0x34, 0x34]
    g.put("wPartyCount", 4)
    g.mem[addr("wPartySpecies") + 4] = 255
    g.put("wPartyMon1HP", [0, hp])
    g.put("wPartyMon2Status", 8)
    g.put("wPartyMon3HP", [0, 0])
    g.put("wCurEnemyLVL", 8)
    g.put("wTrainerNo", 1)
    g.put("wCurOpponent", SPECIES["GYARADOS"] if kind == "wild" else 201)  # Youngster 1
    if kind == "versus":
        # Seed the exchanged party to exercise the actual link VS screen on one console.
        g.put("wLinkState", 4)
        g.put("wLinkEnemyTrainerName", packed_name("BLUE"))
        g.put("wEnemyPartyCount", 2)
        g.put("wEnemyPartySpecies", [SPECIES["EEVEE"], SPECIES["LAPRAS"], 255])
        for n in (1, 2):
            g.put(f"wEnemyMon{n}HP", [0, 30])
            g.put(f"wEnemyMon{n}Status", 0)
    player_pos = (80, 64, 8) if kind == "versus" else (96, 96, 8)
    opponent_pos = (80, 104, 8) if kind == "versus" else (72, 32, -8)
    visible = 0
    settled = False
    for frame in range(1500):
        if frame % 32 == 0:
            g.gb.button("a", 2)
        g.tick()
        ours = check_row(g, 0, *player_pos, player, cgb, settled)
        theirs = kind == "wild" or check_row(g, 6, *opponent_pos, opponent, cgb, settled)
        settled = ours and theirs
        visible += settled
        if kind == "versus" and visible == 50:
            break
        if kind != "versus" and "FIGHT" in g.text():
            break
    else:
        raise AssertionError((kind, g.text()))
    assert visible >= 30, (kind, visible)
    if cgb and kind != "versus":
        # HP bars still use their own green, yellow and red palettes in battle.
        hp_color = {30: 0, 12: 1, 5: 2}[hp]
        assert g.get("wPlayerHPBarColor") == hp_color
        for slot, color in ((0, hp_color), (1, 0)):
            base = rom_bytes(g, "GBCBasePalettes", (31 + color) * 8, 8)
            assert hardware_colors(g, 0xff68, slot) == remap(base, g.mem[0xff47])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    for cgb in (True, False):
        g = Game(args.rom, cgb, None)
        start = g.state()
        for kind, hp in (("wild", 30), ("wild", 5), ("trainer", 12), ("versus", 30)):
            g.restore(start)
            opening(g, kind, cgb, hp)
            print("CGB" if cgb else "DMG", kind, hp, "HP passed", flush=True)
        g.gb.stop(False)

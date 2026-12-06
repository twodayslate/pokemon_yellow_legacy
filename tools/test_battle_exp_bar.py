"""Check the rendered battle EXP strip across damage, menus and a knockout in PyBoy."""
import argparse
from pathlib import Path

from test_field_colors import hardware_colors, rom_bytes
from test_shinies import Game, SPECIES

BLUE = (48, 128, 232)
HP_COLORS = ((0, 248, 0), (248, 144, 0), (248, 0, 0))


def strip(g):
    return g.gb.screen.image.convert("RGB").crop((80, 89, 144, 90))


def check_hud(g, cgb):
    length = g.get("wEXPBarPixelLength")
    assert 0 < length < 64
    pixels = list(strip(g).getdata())
    fill = pixels[-1]
    assert pixels == [pixels[0]] * (64 - length) + [fill] * length
    assert fill != pixels[0]
    if cgb:
        assert fill == BLUE
        index = g.get("wPlayerHPBarColor")
        hp = g.gb.screen.image.convert("RGB").crop((96, 72, 144, 80))
        assert HP_COLORS[index] in hp.getdata()
        for base in (0x9800, 0x9c00):
            row = base + 32 * 11
            assert bytes(g.mem[1, row + 9:row + 19]) == bytes([0] + [4] * 8 + [0])
    return length


def run(rom, cgb):
    g = Game(rom, cgb, None)
    g.put("wPartyMon1Exp", (780).to_bytes(3, "big"))  # between levels 8 and 9
    g.put("wPartyMon1Moves", [150, 61, 0, 0])  # Splash, BubbleBeam
    g.put("wPartyMon1PP", [40, 35, 0, 0])
    g.put("wOptions", 0x81)
    g.put("wCurEnemyLVL", 5)
    g.put("wCurOpponent", SPECIES["PIDGEY"])
    g.until("FIGHT")
    g.tick(12)
    initial = check_hud(g, cgb)
    fill = strip(g).getpixel((63, 0))

    # Real turns. Super Fang removes half of the current HP, including across
    # the two warning thresholds. A miss simply takes another turn.
    g.put("wEnemyMonMoves", [162, 0, 0, 0])
    seen = set()
    for _ in range(12):
        assert check_hud(g, cgb) == initial
        seen.add(g.get("wPlayerHPBarColor"))
        if seen == {0, 1, 2}:
            break
        g.tap("a", 35)
        assert "SPLASH" in g.text()
        g.tap("a", 20)
        g.until("FIGHT")
        g.tick(12)
    assert seen == {0, 1, 2}, seen

    # Open the party's stats, then return to the battle HUD at low HP.
    g.tap("right")
    g.tap("a", 50)
    g.tap("a", 35)
    g.action("STATS", 90)
    for _ in range(8):
        if "FIGHT" in g.text():
            break
        g.tap("b", 65)
    assert "FIGHT" in g.text(), g.text()
    assert check_hud(g, cgb) == initial
    assert bytes(g.mem[0x8c00:0x8c90]) == rom_bytes(g, "EXPBarGraphics", 0, 144)

    # Finish a real battle and sample the visible fill as the game awards EXP.
    g.put("wOptions", 1)  # BubbleBeam flashes the entire screen.
    g.put("wEnemyMonHP", [0, 1])
    g.put("wEnemyMonMoves", [150, 0, 0, 0])
    g.put("wEnemyMonLevel", 20)  # enough EXP to fill the strip and reach level 9
    g.tap("left")
    g.tap("a", 35)
    assert "BUBBLEBEAM" in g.text(), g.text()
    g.tap("down")  # from Splash to BubbleBeam
    g.tap("a", 12)
    widths = set()
    next_level_widths = set()
    phases = []
    if cgb:
        base = rom_bytes(g, "BattleEXPColors", 0, 8)
        inverted = b"".join(base[i:i + 2] for i in (6, 4, 2, 0))
        white = base[:2] * 4
    for frame in range(1200):
        g.tick()
        if g.get("wIsInBattle") == 0:
            break
        if cgb:
            colors = hardware_colors(g, 0xff68, 4)
            if colors in (inverted, white, base) and (not phases or colors != phases[-1]):
                phases.append(colors)
        if g.mem[0xff47] == 0xe4:
            row = list(strip(g).getdata())
            width = row.count(fill)
            if width and row[-width:] == [fill] * width:
                widths.add(width)
                if 64 in widths and g.get("wBattleMonLevel") == 9:
                    next_level_widths.add(width)
                if cgb:
                    assert hardware_colors(g, 0xff68, 4) == base
        if frame % 20 == 0:
            g.gb.button("a", 2)
    assert g.get("wIsInBattle") == 0 and len(widths) >= 3, (widths, g.text(), g.get("wPartyMon1Exp", 3))
    assert g.get("wPartyMon1Level") == 9 and any(0 < w < initial for w in next_level_widths), next_level_widths
    if cgb:
        assert any(phases[i:i + 3] == [inverted, white, base] for i in range(len(phases))), phases
    g.gb.stop(False)
    print("CGB" if cgb else "DMG", "all HP thresholds, stats return and animated EXP passed", sorted(widths))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    for mode in (True, False):
        run(args.rom, mode)

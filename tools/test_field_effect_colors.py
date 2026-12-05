"""Check CGB field effects against the palette RAM used by their visible sprites."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_field_colors import hardware_colors, remap
from test_machines import warp
from test_shinies import Game, ROOT, SYMBOL, addr

ALERT = bytes.fromhex("ff7f ff7f ad35 0000")
LEAVES = bytes.fromhex("f62b 2c07 c501 e71c")
CAVE_DUST = bytes.fromhex("cf61 2c3d 8814 0000")
SMOKE = bytes.fromhex("fb6f 7f2a 4f0d 0000")


def visible_effect(g, index, first_tile):
    start = 0xfe00 + 4 * index
    entries = list(iter_unpack("4B", bytes(g.mem[start:start + 16])))
    if sorted(tile for _, _, tile, _ in entries) != list(range(first_tile, first_tile + 4)):
        return None
    slots = {flags & 7 for y, x, _, flags in entries if 0 < x < 168 and 0 < y < 160}
    if slots:
        assert len(slots) == 1, entries
        return slots.pop()


def run_field_animation(g, routines, observe):
    # Enter the native effect on the main thread at a frame boundary so that
    # real VBlank, OAM DMA, audio and the LCD renderer run throughout.
    start = 0x150
    stub = bytearray()
    switch = addr("Bankswitch")
    for name in routines:
        bank, pc = SYMBOL[name]
        stub.extend((0x06, bank, 0x21, pc & 255, pc >> 8, 0xcd, switch & 255, switch >> 8))
    end = start + len(stub)
    stub.extend((0x76, 0x18, 0xfd))  # halt between interrupts at the return checkpoint
    old = bytes(g.mem[0, start:start + len(stub)])
    called, returned = [], []

    def enter(_):
        if not called:
            sp = g.gb.register_file.SP
            g.mem[sp:sp + 2] = start.to_bytes(2, "little")
            called.append(True)

    g.mem[0, start:start + len(stub)] = stub
    g.gb.hook_register(*SYMBOL["DelayFrame"], enter, None)
    g.gb.hook_register(0, end, returned.append, True)
    try:
        for _ in range(200):
            g.tick()
            observe()
            if returned:
                return
        raise AssertionError(routines)
    finally:
        g.gb.hook_deregister(0, end)
        g.gb.hook_deregister(*SYMBOL["DelayFrame"])
        g.mem[0, start:start + len(stub)] = old


def animated_objects(g, routines, index, first_tile, colors):
    original = hardware_colors(g, 0xff6a, count=64)
    seen = set()

    def observe():
        slot = visible_effect(g, index, first_tile)
        if slot is None:
            return
        assert 0 < slot < 7
        palettes = hardware_colors(g, 0xff6a, count=64)
        start = slot * 8
        assert palettes[:start] == original[:start] and palettes[start + 8:] == original[start + 8:]
        seen.add(palettes[start:start + 8])

    run_field_animation(g, routines, observe)
    assert seen == colors, (routines, seen)
    assert hardware_colors(g, 0xff6a, count=64) == original, routines


def dock(g):
    warp(g, "VERMILION_DOCK", 14, 3)
    # HM01 collected, S.S. Anne and walk-out flags clear. The warp and
    # event flags trigger the regular departure script.
    g.mem[addr("wEventFlags") + 0x5e0 // 8] = 1
    g.put("wDestinationWarpID", 1)
    smoke = False
    for _ in range(1700):
        g.tick()
        slot = visible_effect(g, 4, 0xfc)
        if slot is not None:
            assert hardware_colors(g, 0xff6a, slot) == SMOKE
            smoke = True
        if smoke and bytes(g.mem[0, 0x9940:0x9a00]) == bytes([0x14]) * 192:
            assert bytes(g.mem[1, 0x9940:0x9a00]) == bytes([3]) * 192
            return
    raise AssertionError("dock departure")


def audit(rom):
    g = Game(rom, True, None)
    try:
        field = g.state()
        for town, x, y, tile in (("VIRIDIAN_CITY", 15, 21, 0x3d), ("ROUTE_1", 9, 29, 0x52),
                                 ("SEAFOAM_ISLANDS_1F", 18, 11, None)):
            g.restore(field)
            warp(g, town, x, y)
            g.tick(25)
            if tile is None:
                routines, base = ["AnimateBoulderDust"], CAVE_DUST
            else:
                g.put("wCutTile", tile)
                g.put("wUpdateSpritesEnabled", 255)
                routines, base = ["RedrawMapViewForCut", "AnimCut"], LEAVES
            animated_objects(g, routines, 36, 0xfc, {base, remap(base, 0x80)})
        g.restore(field)
        warp(g, "FUCHSIA_CITY", 30, 22)
        g.tick(25)
        crowded_map = g.state()
        for reaction in range(8):
            g.restore(crowded_map)
            g.put("wEmotionBubbleSpriteIndex", 0)
            g.put("wWhichEmotionBubble", reaction)
            animated_objects(g, ["EmotionBubble"], 0, 0xf8, {ALERT})
        g.restore(field)
        dock(g)
    finally:
        g.gb.stop(False)
    print("Cut, Strength, eight Fuchsia bubbles, field palette restoration, S.S. Anne smoke and water passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?", default=ROOT / "pokeyellow_portable.gbc")
    audit(parser.parse_args().rom)

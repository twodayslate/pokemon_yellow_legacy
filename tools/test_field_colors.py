"""Audit the built CGB ROM's field palettes, visible tiles and doorway fades in PyBoy."""
import argparse
import re
from pathlib import Path
from struct import iter_unpack

from test_machines import warp
from test_shinies import DEX, Game, ROOT, SHINY, SPECIES, SYMBOL, addr

MAPS = {name: (int(map_id, 16), int(width), int(height)) for name, width, height, map_id in
        re.findall(r"map_const\s+(\w+),\s*(\d+),\s*(\d+)\s*;\s*\$(\w+)",
                   (ROOT / "constants/map_constants.asm").read_text())
        if int(width) and int(height) and not name.startswith("UNUSED")}
DOORS = [
    ("PALLET_TOWN", 5, 5, "REDS_HOUSE_1F"), ("VIRIDIAN_CITY", 23, 25, "VIRIDIAN_POKECENTER"),
    ("PEWTER_CITY", 14, 7, "MUSEUM_1F"), ("CERULEAN_CITY", 19, 17, "CERULEAN_POKECENTER"),
    ("LAVENDER_TOWN", 3, 5, "LAVENDER_POKECENTER"), ("VERMILION_CITY", 11, 3, "VERMILION_POKECENTER"),
    ("CELADON_CITY", 8, 13, "CELADON_MART_1F"), ("FUCHSIA_CITY", 5, 13, "FUCHSIA_MART"),
    ("CINNABAR_ISLAND", 11, 11, "CINNABAR_POKECENTER"), ("INDIGO_PLATEAU", 9, 5, "INDIGO_PLATEAU_LOBBY"),
    ("SAFFRON_CITY", 25, 11, "SAFFRON_MART"),
]


def rom_bytes(g, symbol, offset, size):
    bank, address = SYMBOL[symbol]
    return bytes(g.mem[bank, address + offset:address + offset + size])


def indirect(g, table, index, size):
    pointer = int.from_bytes(rom_bytes(g, table, 2 * index, 2), "little")
    return bytes(g.mem[SYMBOL[table][0], pointer:pointer + size])


def hardware_colors(g, port, slot=0, count=8):
    saved_index = g.mem[port]
    data = bytearray()
    for index in range(8 * slot, 8 * slot + count):
        g.mem[port] = index
        data.append(g.mem[port + 1])
    g.mem[port] = saved_index
    return bytes(data)


def remap(colors, shades):
    if shades == 0:
        return b"\xff\x7f" * 4
    if shades == 255:
        return bytes(8)
    result = bytearray()
    for shift in range(0, 8, 2):
        start = 2 * ((shades >> shift) & 3)
        result.extend(colors[start:start + 2])
    return bytes(result)


def check_scene(g, name):
    map_id = MAPS[name][0]
    assert g.get("wCurMap") == map_id and g.get("hMapColorActive"), name
    ts = g.get("wCurMapTileset")
    if name.endswith("_POKECENTER") or name == "INDIGO_PLATEAU_LOBBY":
        # The healing machine uses slot 4 while the room's characters stay on screen.
        assert g.get("wSprite05StateData2FieldPaletteID") == 0xff, name
    bank, _ = SYMBOL["FieldAttributePages"]
    page = rom_bytes(g, "FieldAttributePages", ts, 1)[0] << 8
    if name in ("CELADON_MART_1F", "CELADON_MART_ROOF"):
        special = "CeladonMart1FPalMap" if name.endswith("1F") else "CeladonMartRoofPalMap"
        page = SYMBOL[special][1]
    assert g.get("hMapColorPage") == page >> 8, name
    attrs = bytes(g.mem[bank, page:page + 256])
    if name == "CELADON_MART_ROOF":
        assert attrs[0x4b:0x50] == bytes([3]) * 5
    if name == "CELADON_MART_1F":
        assert all(attrs[tile] == 4 for tile in (7, 8, 0x17, 0x18))
    # Check the scrolling plane at the actual camera position, including wrap.
    sx, sy = g.mem[0xff43], g.mem[0xff42]
    bg = 0x9c00 if g.mem[0xff40] & 8 else 0x9800
    for y in range(sy // 8, (sy + 143) // 8 + 1):
        for x in range(sx // 8, (sx + 159) // 8 + 1):
            pos = bg + (y % 32) * 32 + x % 32
            tile, color = g.mem[0, pos], g.mem[1, pos]
            assert color == attrs[tile], (name, x, y, tile, color)
    expected = bytearray()
    for slot, palette_id in enumerate(indirect(g, "MapPaletteSets", ts, 8)):
        colors = rom_bytes(g, "MapPalettes", 8 * palette_id, 8)
        if slot == 6 and ts in (0, 23) and map_id < MAPS["REDS_HOUSE_1F"][0]:
            roof = MAPS["SAFFRON_CITY"][0] if name == "ROUTE_6" and g.get("wYCoord") < 2 else map_id
            colors = indirect(g, "RoofPalettes", roof, 8)
        expected.extend(remap(colors, g.mem[0xff47]))
    assert hardware_colors(g, 0xff68, count=64) == expected, name
    return ts


def door(g, town, x, y, inside):
    warp(g, town, x, y + 1)
    original = hardware_colors(g, 0xff68, 6)
    assert original == indirect(g, "RoofPalettes", MAPS[town][0], 8)
    for move, target in (("up", inside), ("down", town)):
        g.gb.button(move, 32)
        previous = None
        checked = set()
        for _ in range(160):
            g.tick()
            shade = g.mem[0xff47]
            if shade == previous and g.mem[0xff40] & 0x80:
                if move == "up" and shade in (0xf9, 0xfe) and g.get("wCurMapTileset") in (0, 23):
                    assert hardware_colors(g, 0xff68, 6) == remap(original, shade), (town, shade)
                    checked.add(shade)
                if shade == 255 and g.mem[0xff48] == 255:
                    assert hardware_colors(g, 0xff68, count=64) == bytes(64), town
                    assert hardware_colors(g, 0xff6a, count=64) == bytes(64), town
                    checked.add(shade)
            previous = shade
        assert checked == ({0xf9, 0xfe, 255} if move == "up" else {255}), (town, move, checked)
        check_scene(g, target)


def party_fade(g):
    g.tap("start", 65)
    choices = [row.strip() for row in g.text().splitlines() if row.strip()]
    g.choose(next(i for i, label in enumerate(choices) if "MON" in label))
    g.gb.button("a", 3)
    white_frames = 0
    for _ in range(80):
        g.tick()
        if g.get("hFieldOBJColorsActive") and g.mem[0xff40] & 0x80 and g.mem[0xff47] == g.mem[0xff48] == 0:
            for port in (0xff68, 0xff6a):
                assert hardware_colors(g, port, count=64) == b"\xff\x7f" * 32
            white_frames += 1
    assert white_frames > 1 and g.get("wPartyIconColorsActive")


def pokedex_colors(g):
    # Unlock the full list in the fixture, then open each regular DATA screen.
    g.mem[addr("wEventFlags") + 4] |= 32  # EVENT_GOT_POKEDEX
    seen = bytes([255] * 18 + [127])
    g.put("wPokedexSeen", seen)
    g.put("wPokedexOwned", seen)
    g.start_item("DEX")
    contents = g.state()
    normal_palettes = addr("ShinyBattlePalettes") - len(DEX) * 8
    for index, species in enumerate(DEX):
        g.restore(contents)
        scroll = min(len(DEX) - 7, index)
        g.put("wListScrollOffset", scroll)
        g.put("wCurrentMenuItem", index - scroll)
        g.tap("a", 35)
        g.tap("a", 140)
        pointer = normal_palettes + index * 8
        assert g.palette(1) == pointer, species
        bank = SYMBOL["GBCBasePalettes"][0]
        colors = bytes(g.mem[bank, pointer:pointer + 8])
        assert hardware_colors(g, 0xff68, 1) == remap(colors, g.mem[0xff47]), species


def healing_colors(g, town, party_slot, shiny, party_size=6):
    g.put("wPartyCount", party_size)
    g.mem[addr("wPartySpecies") + party_size] = 0xff
    mon = f"wPartyMon{party_slot}"
    g.put(mon, SPECIES["PIKACHU"])
    g.mem[addr("wPartySpecies") + party_slot - 1] = SPECIES["PIKACHU"]
    g.put(mon + "OT", g.get("wPlayerName", 11))
    g.put(mon + "OTID", g.get("wPlayerID", 2))
    g.put(mon + "HP", [0, 5])
    if shiny:
        g.put(mon + "DVs", SHINY)
    g.put("wPreferredFollowerSlot", party_slot if party_slot > 1 else 0)
    warp(g, town, 3, 5)
    g.gb.button("up", 43)
    g.tick(65)
    assert (g.get("wXCoord"), g.get("wYCoord")) == (3, 3)
    assert g.get("wFollowerPartySlot") == party_slot - 1
    player = rom_bytes(g, "FieldSpriteColors", 0, 8)
    pikachu = g.table("ShinyFollowerColors" if shiny else "FollowerColors", DEX.index("PIKACHU") + 1)
    field_palettes = hardware_colors(g, 0xff6a, count=64)
    normal = remap(player, 0xe4)
    lit = remap(player, 0x90)
    light_frames = []
    balls_seen = set()
    visited = set()
    phases = ("ApplyPikachuMovementData_", "AnimateHealingMachine", "HealParty")
    for name in phases:
        g.gb.hook_register(*SYMBOL[name], visited.add, name)

    def field_loop(_):
        if "HealParty" in visited:
            visited.add("field")

    g.gb.hook_register(*SYMBOL["OverworldLoopLessDelay"], field_loop, None)
    returned = 0
    jump_frames = 0
    for frame in range(2200):
        if frame % 28 == 0 and "field" not in visited:
            g.gb.button("a", 3)
        g.tick()
        visible = set()
        machine = []
        for y, x, tile, flags in iter_unpack("4B", bytes(g.mem[0xfe00:0xfea0])):
            if not (0 < x < 168 and 0 < y < 160):
                continue
            if (tile & 0x7f) < 12:
                visible.add(("player", flags & 7))
            elif 12 <= (tile & 0x7f) < 24 or 0xcc <= tile < 0xd8:
                # Joy's script relocates Pikachu's walking frames to $cc-$d7.
                visible.add(("pikachu", flags & 7))
            if tile in (0x7c, 0x7d):
                assert flags & 7 == 4
                machine.append((x - 8, y - 16, tile, flags))
        if machine:
            assert machine[0][2] == 0x7c and all(m[2] == 0x7d for m in machine[1:])
            balls_seen.add(len(machine) - 1)
            palette = hardware_colors(g, 0xff6a, 4)
            assert palette in (normal, lit)
            bright = palette == lit
            if bright != (light_frames[-1][1] if light_frames else False):
                light_frames.append((frame, bright))
            if light_frames and frame == light_frames[-1][0] + 2:
                assert len(machine) == 1 + party_size
                image = g.gb.screen.image.convert("RGB")
                for x, y, tile, flags in machine:
                    # One opaque pixel on each screen/ball, mirrored on the right.
                    x += 4 if flags & 0x20 else 3
                    if tile == 0x7c:
                        expected = (216, 248, 216) if bright else (248, 152, 80)
                    else:
                        expected = (248, 56, 8) if bright else (0, 0, 0)
                    assert image.getpixel((x, y + 3)) == expected, (town, tile, frame)
        for who, slot in visible:
            assert hardware_colors(g, 0xff6a, slot) == (player if who == "player" else pikachu), (
                town, who, slot, frame)
        both_visible = len({who for who, _ in visible}) == 2
        if g.get("wSpritePlayerStateData2ImageBaseOffset") == 2 and both_visible:
            jump_frames += 1
        if "field" in visited and both_visible:
            returned += 1
            if returned == 12:
                break
    for name in (*phases, "OverworldLoopLessDelay"):
        g.gb.hook_deregister(*SYMBOL[name])
    assert visited == {*phases, "field"} and jump_frames > 10 and returned == 12, (town, visited, jump_frames, returned)
    assert g.get(mon + "HP", 2) == g.get(mon + "MaxHP", 2)
    assert balls_seen == set(range(party_size + 1)), (town, balls_seen)
    assert [on for _, on in light_frames] == [True, False] * 4
    assert all(b - a == 10 for (a, _), (b, _) in zip(light_frames, light_frames[1:]))
    assert hardware_colors(g, 0xff6a, count=64) == field_palettes


def audit(rom):
    g = Game(rom, True, None)
    seed = g.state()
    tilesets = set()
    for name, (_, width, height) in MAPS.items():
        g.restore(seed)
        warp(g, name, width, height)
        tilesets.add(check_scene(g, name))
    for y in (1, 8):
        warp(g, "ROUTE_6", 10, y)
        check_scene(g, "ROUTE_6")
    print(f"Checked visible BG tiles and all eight BG palettes on {len(MAPS)} maps across {len(tilesets)} tilesets.", flush=True)
    for entry in DOORS:
        g.restore(seed)
        door(g, *entry)
    print(f"Checked doorway entry and exit in {len(DOORS)} towns, including roof colors and the blackout.", flush=True)
    for town, slot, shiny, party_size in (("VIRIDIAN_POKECENTER", 1, False, 6),
                                         ("SAFFRON_POKECENTER", 6, True, 6),
                                         ("VIRIDIAN_POKECENTER", 1, False, 1)):
        g.restore(seed)
        healing_colors(g, town, slot, shiny, party_size)
    print("Checked all four healing pulses with parties of one and six, including ordinary and shiny Pikachu.", flush=True)
    g.restore(seed)
    party_fade(g)
    g.restore(seed)
    pokedex_colors(g)
    g.gb.stop(False)
    print(f"Checked the full party-menu whiteout and the displayed palette for all {len(DEX)} Pokédex entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    audit(parser.parse_args().rom)

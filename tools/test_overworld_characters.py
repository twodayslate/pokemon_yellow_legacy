"""Check overworld character colors against a built dannye/pokered-gbc checkout."""
import argparse
import re
from pathlib import Path
from struct import iter_unpack

from compare_title_portraits import symbol_addresses
from test_field_colors import MAPS, hardware_colors, remap, rom_bytes
from test_machines import invoke, warp
from test_shinies import Game, ROOT, addr

# Red uses the following shared pictures for leaders with bespoke Legacy art.
COUNTERPARTS = dict(BROCK="SUPER_NERD", MISTY="BRUNETTE_GIRL", SURGE="ROCKER",
                    ERIKA="SILPH_WORKER_F", SABRINA="GIRL", BLAINE="MIDDLE_AGED_MAN")
EXCLUSIVE = dict(OFFICER_JENNY=1, JESSIE=0, JAMES=1, JANINE=4, KRIS=1,
                 UNUSED_RED_1=0, UNUSED_RED_2=0, UNUSED_RED_3=0)


def sprite_ids(tree):
    return re.findall(r"^\s*const SPRITE_(\w+)", (tree / "constants/sprite_constants.asm").read_text(), re.M)


def human_rules(reference):
    symbols = symbol_addresses(reference / "pokered.sym")
    rom = (reference / "pokered.gbc").read_bytes()

    def read(label, size):
        bank, address = symbols[label]
        start = bank * 0x4000 + address % 0x4000
        return rom[start:start + size]

    ref_ids = sprite_ids(reference)
    rules = dict(zip(ref_ids[1:], read("SpritePaletteAssignments", len(ref_ids) - 1)))
    names = sprite_ids(ROOT)
    people = (set(names[1:names.index("LORELEI") + 1]) - {"BIRD", "MONSTER", "FAIRY"}
              | set(COUNTERPARTS) | set(EXCLUSIVE) | {n for n in names if "GAMBLER_ASLEEP" in n})
    human = {n: EXCLUSIVE[n] if n in EXCLUSIVE else rules[COUNTERPARTS.get(n, n)] for n in people}
    return read("SpritePalettes", 64), human, read("ShockEmote", 64)


def outfit(rule, index, town):
    if rule != 8:
        return rule
    return 3 if town == "BILLS_HOUSE" else index % 4


def objects(path):
    if not path.exists():
        return []
    return [[s.strip() for s in line.split(";")[0].split(",")]
            for line in re.findall(r"^\s*object_event\s+(.+)$", path.read_text(), re.M)]


def sprite_fields(g, name, count):
    return [g.mem[addr(name) + i * 16] for i in range(count)]


def viridian_walk(g, seed, colors):
    for obj, x, y, expected in ((1, 15, 21, 1), (3, 28, 26, 3)):
        g.restore(seed)
        warp(g, "VIRIDIAN_CITY", x, y)
        tile_base = (g.get(f"wSprite{obj:02d}StateData2ImageBaseOffset") - 1) * 12
        seen = set()
        positions = set()
        for _ in range(520):
            g.tick()
            tiles = [(sx, sy, tile, flags) for sy, sx, tile, flags in iter_unpack("4B", bytes(g.mem[0xfe00:0xfea0]))
                     if 0 < sx < 168 and 0 < sy < 160 and tile_base <= tile & 0x7f < tile_base + 12]
            if tiles:
                positions.add((min(t[0] for t in tiles), min(t[1] for t in tiles)))
                for _, _, tile, flags in tiles:
                    assert flags & 7 == expected, (obj, tile, flags)
                    seen.add(bool(tile & 0x80))
                assert hardware_colors(g, 0xff6a, expected) == colors[expected * 8:expected * 8 + 8]
        assert seen == {False, True} and len(positions) > 1, obj


def trainer_alert(g, cgb, colors):
    # The south-facing Youngster at (14, 4) spots the player on this step.
    warp(g, "ROUTE_3", 15, 5)
    g.tick(20)
    g.gb.button("left", 16)
    frames = 0
    for _ in range(200):
        g.tick()
        sprites = list(iter_unpack("4B", bytes(g.mem[0xfe00:0xfe10])))
        if [tile for _, _, tile, _ in sprites] != [0xf8, 0xf9, 0xfa, 0xfb]:
            if frames:
                break
            continue
        frames += 1
        attrs = {flags for _, _, _, flags in sprites}
        assert len(attrs) == 1, sprites
        slot = attrs.pop()
        if cgb:
            assert 0 < slot < 7 and hardware_colors(g, 0xff6a, slot) == colors
            assert sprite_fields(g, "wSprite01StateData2FieldPaletteID", 8)[slot] == 0xff
        else:
            assert slot == 0
    assert 59 <= frames <= 62, (cgb, frames)


def audit(rom, reference):
    colors, rules, alert_art = human_rules(reference)
    alert_colors = colors[5 * 8:6 * 8]
    names = sprite_ids(ROOT)
    g = Game(rom, True, None)
    seed = g.state()
    assert rom_bytes(g, "FieldSpriteColors", 0, 40) == colors[:40]
    assert rom_bytes(g, "ShockEmote", 0, 64) == alert_art
    # Include unused pictures and all four possible outfits, even when a
    # character appears only once in the actual game.
    for name, rule in rules.items():
        g.restore(seed)
        g.put("wCurMap", MAPS["PALLET_TOWN"][0])
        for i in range(1, 15):
            g.mem[addr("wSpriteStateData1") + i * 16] = names.index(name) if i <= 4 else 0
        invoke(g, "BuildFieldSpritePalettes")
        assert sprite_fields(g, "wSprite01StateData2FieldSlot", 4) == [outfit(rule, i, "PALLET_TOWN") for i in range(1, 5)], name
    worn = {n: set() for n in rules}
    totals = dict(maps=0, people=0, others=0, reference_placements=0)
    high = 0
    pointers = (ROOT / "data/maps/map_header_pointers.asm").read_text()
    stems = re.findall(r"^\s*dw (\w+)_h\b", pointers, re.M)
    for town, (map_id, x, y) in MAPS.items():
        stem = stems[map_id]
        file = Path("data/maps/objects") / (stem + ".asm")
        local, other = objects(ROOT / file), objects(reference / file)
        g.restore(seed)
        warp(g, town, x, y)
        assert g.get("hFieldOBJColorsActive") and g.get("wFollowerPaletteSlot") == 7, town
        shade = g.mem[0xff48]
        shade = 0xe4 if shade == 0xd0 else shade
        assert hardware_colors(g, 0xff6a, 0) == remap(colors[:8], shade), town
        slots = sprite_fields(g, "wSpritePlayerStateData2FieldSlot", 16)
        ids = sprite_fields(g, "wSprite01StateData2FieldPaletteID", 8)
        if any(any(field.startswith("OPP_") for field in row[6:]) for row in local):
            assert 0xff in ids[1:7], (town, "no free palette for trainer alert")
        used = {0, 7}
        for i, row in enumerate(local, 1):
            name, slot = row[2][7:], slots[i]
            assert g.mem[addr("wSpriteStateData1") + 16 * i] == names.index(name), (town, i, name)
            assert slot < 7, (town, name, slot)
            used.add(slot)
            if name in rules:
                color = outfit(rules[name], i, town)
                # Match returning NPCs by tile and picture or dialogue, so extra
                # objects inserted by Yellow do not change a returning outfit.
                for j, candidate in enumerate(other, 1):
                    if row[:2] == candidate[:2] and (row[2] == candidate[2] or row[5] == candidate[5]):
                        old_name = candidate[2][7:]
                        if old_name in rules:
                            color = outfit(rules[old_name], j, town)
                            totals["reference_placements"] += 1
                        break
                if town == "VIRIDIAN_CITY" and row[5].endswith("OLD_MAN2"):
                    color = 3  # additional standing pose of the same old man
                assert ids[slot] == color, (town, name, i, color, ids[slot])
                expected = colors[color * 8:color * 8 + 8]
                worn[name].add(color)
                totals["people"] += 1
            else:
                color = rom_bytes(g, "FieldSpritePalettes", names.index(name), 1)[0]
                assert ids[slot] == color, (town, name, i, color, ids)
                expected = rom_bytes(g, "FieldSpriteColors", color * 8, 8)
                totals["others"] += 1
            assert hardware_colors(g, 0xff6a, slot) == remap(expected, shade), (town, name, i)
        high = max(high, len(used))
        totals["maps"] += 1
    viridian_walk(g, seed, colors)
    g.restore(seed)
    trainer_alert(g, True, alert_colors)
    g.gb.stop(False)
    g = Game(rom, False, None)
    trainer_alert(g, False, alert_colors)
    g.gb.stop(False)
    print(f"{len(rules)} human sprite IDs, including all four object indices. {totals}. Peak {high}/8 OBJ palettes. Viridian standing and walking frames passed.")
    return worn


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("red_full_color_checkout", type=Path)
    args = p.parse_args()
    audit(args.rom, args.red_full_color_checkout)

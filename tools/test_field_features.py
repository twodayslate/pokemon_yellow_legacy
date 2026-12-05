"""Exercise catch rollover, follower dialogue and the HERE Pokédex in PyBoy."""
import argparse
import io
import re
from pathlib import Path
from struct import iter_unpack

from test_machines import invoke, warp
from test_shinies import DEX, ROOT, SHINY, SPECIES, SYMBOL, Game, addr, old_save, packed_name


def box(items):
    start = addr("wBoxCount")
    data = bytearray(addr("wBoxDataEnd") - start)
    data[0] = len(items)
    data[1:2 + len(items)] = bytes([*(SPECIES[name] for name in items), 255])
    for i, name in enumerate(items, 1):
        offset = addr(f"wBoxMon{i}") - start
        data[offset:offset + 4] = bytes([SPECIES[name], 0, 30, 8])
        for suffix, label in (("Nick", name), ("OT", "TEST")):
            offset = addr(f"wBoxMon{i}{suffix}") - start
            data[offset:offset + 11] = packed_name(label)
    return data


def boxed_save(current, boxes, initialized=True):
    data = bytearray(old_save())
    active = addr("sCurBoxData") - 0x8000
    data[active:active + len(boxes[current])] = boxes[current]
    offset = addr("sMainData") - 0x8000 + addr("wCurrentBoxNum") - addr("wMainDataStart")
    data[offset] = current | (128 if initialized else 0)
    for index, record in enumerate(boxes):
        offset = 0x4000 + index // 6 * 8192 + index % 6 * len(record)
        data[offset:offset + len(record)] = record if index != current else box([])
    for offset in (0x4000, 0x6000):
        end = offset + len(boxes[0]) * 6
        data[end] = ~sum(data[offset:end]) & 255
        for i in range(6):
            a = offset + i * len(boxes[0])
            data[end + 1 + i] = ~sum(data[a:a + len(boxes[0])]) & 255
    data[0x3523] = ~sum(data[0x2598:0x3523]) & 255
    return bytes(data)


def open_ball(g, before_throw=None):
    g.put("wPokedexOwned", bytes([255]) * 19)
    g.put("wCurEnemyLVL", 8)
    g.put("wCurOpponent", SPECIES["GYARADOS"])
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [1, 3, 255])
    g.until("FIGHT")
    g.tap("down")
    g.tap("a", 65)
    assert "BALL" in g.text(), g.text()
    if before_throw:
        before_throw(g)
    g.tap("a", 180)


def cartridge_ram(g):
    output = io.BytesIO()
    g.gb.stop(ram_file=output)
    return output.getvalue()


def catch_and_check_destination(g, box_number, met_bill):
    event_byte = addr("wEventFlags") + 0x550 // 8  # EVENT_MET_BILL is bit 0.
    g.mem[event_byte] = (g.mem[event_byte] & 0xfe) | int(met_bill)
    open_ball(g)
    for _ in range(55):
        if "PC BOX" in g.text():
            break
        g.tap("b" if "YES" in g.text() else "a", 36)
    expected = ("BILL's " if met_bill else "") + f"PC BOX {box_number}!"
    for _ in range(40):
        if expected in (row.strip() for row in g.text().splitlines()):
            return
        g.tick()
    raise AssertionError((expected, g.text()))


def boxes_test(rom, cgb):
    full = box(["LAPRAS"] * 20)
    for current, met_bill in ((0, False), (11, True)):
        g = Game(rom, cgb, None, boxed_save(current, [box([])] * 12))
        catch_and_check_destination(g, current + 1, met_bill)
        assert g.get("wBoxMon1") == SPECIES["GYARADOS"]
        assert g.get("wCurrentBoxNum") == 128 + current and not g.get("wPendingCatchBoxSave")
        g.gb.stop(False)
    for current, target, initialized in ((0, 1, False), (10, 1, True)):
        boxes = [full] * 12
        boxes[target] = box(["KRABBY"])
        save = boxed_save(current, boxes, initialized)
        g = Game(rom, cgb, None, save)
        catch_and_check_destination(g, target + 1, met_bill=initialized)
        assert g.get("wCurrentBoxNum") == 128 + target
        assert g.get("wBoxCount") == (2 if initialized else 1)
        assert g.get("wBoxMon1") == SPECIES["GYARADOS"]
        pending = g.state()
        # Reset before the overworld save, with all intervening SRAM writes.
        interrupted = cartridge_ram(g)
        g = Game(rom, cgb, None, interrupted)
        assert g.get("wCurrentBoxNum") == save[addr("sMainData") - 0x8000 + addr("wCurrentBoxNum") - addr("wMainDataStart")]
        assert g.get("wBoxCount") == 20
        if initialized:
            offset = 0x4000 + target * len(full)
            assert interrupted[offset:offset + len(full)] == boxes[target]
        g.restore(pending)
        for _ in range(35):
            g.tap("a", 40)
            if not g.get("wIsInBattle") and not g.get("wPendingCatchBoxSave"):
                break
        g.tick(180)
        saved = cartridge_ram(g)
        g = Game(rom, cgb, None, saved)
        assert g.get("wCurrentBoxNum") == 128 + target
        assert g.get("wBoxMon1") == SPECIES["GYARADOS"]
        assert g.get("wBoxCount") == (2 if initialized else 1)
        if initialized:
            assert g.get("wBoxMon2") == SPECIES["KRABBY"]
        offset = 0x4000 + current // 6 * 8192 + current % 6 * len(full)
        assert saved[offset:offset + len(full)] == full
        assert g.get("wBagItems", 2) == bytes([1, 2])
        g.gb.stop(False)
    g = Game(rom, cgb, None, boxed_save(5, [full] * 12))
    open_ball(g)
    assert "Every PC BOX" in g.text() and g.get("wBagItems", 2) == bytes([1, 3]), g.text()
    assert g.get("wCurrentBoxNum") == 133 and not g.get("wPendingCatchBoxSave")
    g.gb.stop(False)
    # A failed throw with available storage must leave the old box active.
    boxes = [full, box([]), *([full] * 10)]
    save = boxed_save(0, boxes)
    g = Game(rom, cgb, None, save)
    open_ball(g, lambda game: game.put("wCurMap", 0x90))  # Pokémon Tower with no Scope
    for _ in range(20):
        if g.get("wBagItems", 2)[1] == 2:
            break
        g.tap("a", 42)
    assert g.get("wBagItems", 2) == bytes([1, 2])
    assert g.get("wCurrentBoxNum") == 128 and not g.get("wPendingCatchBoxSave")
    assert cartridge_ram(g)[0x4000:] == save[0x4000:]

    # An unconfirmed new trainer cannot replace an existing adventure by catching.
    g = Game(rom, cgb, None, save)
    g.put("wPlayerID", bytes(b ^ 255 for b in g.get("wPlayerID", 2)))
    open_ball(g)
    assert "Save your game" in g.text(), g.text()
    assert g.get("wBagItems", 2) == bytes([1, 3])
    assert cartridge_ram(g)[0x2000:] == save[0x2000:]
    print("Rollover, wraparound, reset, all boxes full, failed throw and overwrite protection", flush=True)


def dex_test(rom, cgb):
    g = Game(rom, cgb, None)
    field = g.state()
    for mapname, expected in [
        ("ROUTE_1", {"GRASS": {"PIDGEY", "RATTATA", "SPEAROW"}}),
        ("ROUTE_19", {"SURF": {"TENTACOOL", "TENTACRUEL"}, "OLD ROD": {"GOLDEEN", "POLIWAG"},
            "GOOD ROD": {"HORSEA", "KRABBY"}, "SUPER ROD": {"TENTACOOL", "STARYU", "TENTACRUEL"}}),
        ("CERULEAN_GYM", {"OLD ROD": {"GOLDEEN", "POLIWAG"}, "GOOD ROD": {"HORSEA", "KRABBY"}}),
        ("OAKS_LAB", {}),
    ]:
        g.restore(field)
        warp(g, mapname, 4, 4)
        g.mem[addr("wEventFlags") + 4] |= 32  # EVENT_GOT_POKEDEX
        g.put("wPokedexSeen", bytes(19))
        owned = bytearray(19)
        for species in ("TENTACOOL", "SPEAROW", "POLIWAG"):
            i = DEX.index(species)
            owned[i // 8] |= 1 << (i % 8)
        g.put("wPokedexOwned", owned)
        g.start_item("DEX")
        g.tap("select", 80)
        all_species = set().union(*expected.values())
        assert g.get("wHereTotal") == len(all_species)
        caught = all_species.intersection({"TENTACOOL", "SPEAROW", "POLIWAG"})
        assert g.get("wHereOwned") == len(caught)
        for method, species in expected.items():
            rows = g.text().splitlines()
            assert rows[5].strip() == method and set(row.strip() for row in rows[7:17] if row.strip()) == species, rows
            tiles = g.get("wTileMap", 360)
            for row in range(7, 7 + len(species)):
                assert (tiles[row * 20 + 1] == 0x72) == (rows[row].strip() in caught)
            g.tap("right", 24)
        if not expected:
            assert "No wild encounters" in g.text()
        g.tap("b", 65)
        assert "HERE" in g.text() and "SEEN" in g.text()
    g.gb.stop(False)
    print("HERE menu, land, Surf, all rods, caught icons, overlap, empty map and return", flush=True)


def follower_palette_crossings(rom):
    g = Game(rom, True, None)
    g.put("wPartyMon1", SPECIES["PIKACHU"])
    g.put("wPartySpecies", SPECIES["PIKACHU"])
    g.put("wPartyMon1OT", g.get("wPlayerName", 11))
    g.put("wPartyMon1OTID", g.get("wPlayerID", 2))
    g.tick(40)
    field = g.state()
    for shiny in (False, True):
        expected = g.table("ShinyFollowerColors" if shiny else "FollowerColors", DEX.index("PIKACHU") + 1)
        for source, x, y, steps in (
            ("ROUTE_1", 10, 32, [("down", 130, 0x00)]),  # Pallet, same slot
            ("ROUTE_8", 56, 8, [("right", 130, 0x04), ("left", 170, 0x13)]),  # Lavender, different slot
        ):
            g.restore(field)
            if shiny:
                g.put("wPartyMon1DVs", SHINY)
            warp(g, source, x, y)
            g.put("wNumberOfNoRandomBattleStepsLeft", 255)
            for direction, frames, destination in steps:
                g.gb.button(direction, frames)
                visible_on_destination = 0
                for _ in range(frames + 4):
                    g.tick()
                    # Read the palettes the PPU actually used for the follower's
                    # standing and walking tiles, including the in-between frames.
                    oam = bytes(g.mem[0xfe00:0xfea0])
                    slots = {flags & 7 for y_pos, x_pos, tile, flags in iter_unpack("4B", oam)
                             if 0 < y_pos < 160 and 0 < x_pos < 168 and 12 <= (tile & 0x7f) < 24}
                    index = g.mem[0xff6a]
                    for slot in slots:
                        assert g.obj_palette(slot) == expected, (source, direction, slot, shiny)
                    g.mem[0xff6a] = index
                    if slots and g.get("wCurMap") == destination:
                        visible_on_destination += 1
                assert g.get("wCurMap") == destination and visible_on_destination > 5, (
                    source, direction, shiny, g.get("wCurMap"), g.get("wXCoord"), g.get("wYCoord"),
                    g.get("wIsInBattle"), visible_on_destination)
    g.gb.stop(False)
    print("Ordinary and shiny starter colors on every visible frame across map connections", flush=True)


def followers_test(rom, cgb):
    g = Game(rom, cgb, None)
    state = g.state()
    g.gb.button_press("down")
    g.tick(35)
    g.gb.button_release("down")
    g.tick(25)
    walking = g.state()
    for starter in (False, True):
        g.restore(walking)
        if starter:
            g.put("wPartyMon1", SPECIES["PIKACHU"])
            g.put("wPartySpecies", SPECIES["PIKACHU"])
            g.put("wPartyMon1OT", g.get("wPlayerName", 11))
            g.put("wPartyMon1OTID", g.get("wPlayerID", 2))
        g.tick(28)
        visits = []
        for routine in ("TalkToPikachu", "PlayCry"):
            g.gb.hook_register(*SYMBOL[routine], lambda name: visits.append((name, g.gb.register_file.A)), routine)
        g.gb.button("up", 2)
        g.tick(14)
        g.tap("a", 210)
        if starter:
            assert any(name == "TalkToPikachu" for name, _ in visits)
        else:
            assert ("PlayCry", SPECIES["LAPRAS"]) in visits
            assert "TIDE" in g.text() and "hums a soft tune" in g.text()
        for routine in ("TalkToPikachu", "PlayCry"):
            g.gb.hook_deregister(*SYMBOL[routine])
    for dex, species in enumerate(DEX, 1):
        g.restore(state)
        g.put("wFollowerDex", dex)
        g.put("wFollowerSpecies", SPECIES[species])
        invoke(g, "GetFollowerReaction")
        assert g.gb.register_file.HL == addr("FollowerReactionPointers." + species), species
    checks = [("LAPRAS", "PALLET_TOWN", "water"), ("MAGNEMITE", "POWER_PLANT", "current"),
              ("GENGAR", "POKEMON_TOWER_5F", "ghost"), ("EEVEE", "PALLET_TOWN", "tired")]
    maps = dict(re.findall(r"map_const\s+(\w+),.*?; \$(\w+)", (ROOT / "constants/map_constants.asm").read_text()))
    for species, mapname, reaction in checks:
        g.restore(state)
        g.put("wCurMap", int(maps[mapname], 16))
        g.put("wFollowerSpecies", SPECIES[species])
        g.put("wFollowerDex", DEX.index(species) + 1)
        g.put("wFollowerPartySlot", 5)
        if reaction == "water":
            g.mem[addr("wTileMap") + 7 * 20 + 8] = 0x14
        if reaction == "tired":
            g.put("wPartyMon6HP", [0, 7])
        invoke(g, "GetFollowerReaction")
        assert g.gb.register_file.HL == addr("GetFollowerReaction." + reaction), reaction
    g.gb.stop(False)
    print("All 151 species reactions, selected party slot, low HP and three map reactions", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    follower_palette_crossings(args.rom)
    for color in (True, False):
        print("CGB" if color else "DMG", flush=True)
        boxes_test(args.rom, color)
        dex_test(args.rom, color)
        followers_test(args.rom, color)

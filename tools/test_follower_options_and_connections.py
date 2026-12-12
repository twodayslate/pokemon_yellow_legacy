"""Exercise follower choices and measure connected-map stalls on the emulated CPU."""
import argparse
import io
import json
from pathlib import Path
from struct import iter_unpack

from test_field_colors import MAPS, check_scene
from test_machines import invoke, warp, return_to_field
from test_shinies import Game, SPECIES, SYMBOL, addr


CROSSINGS = [
    ("ROUTE_1", 10, 32, "down", "PALLET_TOWN"),
    ("ROUTE_1", 10, 1, "up", "VIRIDIAN_CITY"),
    ("ROUTE_8", 56, 8, "right", "LAVENDER_TOWN"),
    ("LAVENDER_TOWN", 0, 8, "left", "ROUTE_8"),
]


def assert_hidden(g, preference=255):
    assert g.get("wPreferredFollowerSlot") == preference
    assert g.get("wFollowerSpecies") == g.get("wFollowerDex") == 0
    assert g.get("wFollowerPartySlot") == 255
    sprites = iter_unpack("4B", bytes(g.mem[0xfe00:0xfea0]))
    assert not any(0 < x < 168 and 0 < y < 160 and 12 <= (tile & 127) < 24
                   for y, x, tile, _ in sprites)


def select_follower(g, choice, slot=0, capture=None):
    g.party(slot)
    g.action("FOLLOW", 45)
    assert all(label in g.text() for label in ("THIS MON", "AUTO", "NONE", "CANCEL"))
    if capture:
        g.gb.screen.image.save(capture)
    g.action(choice, 150)


def fainted_follower(rom, cgb):
    g = Game(rom, cgb, None)
    original = g.state()
    # Both ordinary companions and the starter's special scripts must retain
    # the manual choice instead of borrowing another healthy party member.
    for species, starter in (("LAPRAS", False), ("PIKACHU", False), ("PIKACHU", True)):
        g.restore(original)
        g.put("wPartyMon6", SPECIES[species])
        g.put("wPartySpecies", [SPECIES["LAPRAS"]] * 5 + [SPECIES[species], 255])
        if starter:
            g.put("wPartyMon6OT", g.get("wPlayerName", 11))
            g.put("wPartyMon6OTID", g.get("wPlayerID", 2))
        select_follower(g, "THIS MON", 5)
        assert g.get("wFollowerPartySlot") == 5
        g.put("wPartyMon6HP", [0, 0])
        g.tick(40)
        assert_hidden(g, 6)
        assert not g.get("wd472") & 128
        warp(g, "VIRIDIAN_POKECENTER", 3, 3)
        assert_hidden(g, 6)
        g.tap("up")
        g.tap("a", 80)
        for _ in range(40):
            g.tap("a", 90)
            if "fighting fit" in g.text():
                break
        else:
            raise AssertionError(g.text())
        return_to_field(g)
        assert g.get("wPartyMon6HP", 2) != bytes(2)
        assert g.get("wPreferredFollowerSlot") == 6 and g.get("wFollowerPartySlot") == 5
        assert g.get("wFollowerSpecies") == SPECIES[species]
        assert bool(g.get("wd472") & 128) == starter

    # The manual choice must survive a normal Save and fresh boot while fainted.
    g.restore(original)
    select_follower(g, "THIS MON", 5)
    g.put("wPartyMon6HP", [0, 0])
    g.tick(40)
    g.start_item("SAVE")
    g.tap("a", 220)
    save = io.BytesIO()
    g.gb.stop(ram_file=save)
    g = Game(rom, cgb, None, save.getvalue())
    assert_hidden(g, 6)
    # Reordering follows the same fainted member without enabling AUTO.
    g.party(5)
    g.action("SWITCH", 45)
    g.choose(1)
    g.tap("a", 70)
    return_to_field(g)
    assert_hidden(g, 2)
    g.put("wPartyMon2HP", [0, 1])
    g.tick(40)
    assert g.get("wFollowerPartySlot") == 1 and g.get("wFollowerShiny") == 1

    select_follower(g, "AUTO")
    g.put("wPartyMon1HP", [0, 0])
    g.tick(40)
    assert g.get("wPreferredFollowerSlot") == 0 and g.get("wFollowerPartySlot") == 1
    g.put("wPartyMon2HP", [0, 0])
    g.tick(40)
    assert g.get("wFollowerPartySlot") == 2
    g.gb.stop(False)
    print(("CGB" if cgb else "DMG"), "manual fainting, starter Pikachu, healing, save/reload, reordering and AUTO fallback passed", flush=True)


def battle_fainted_follower(rom, cgb):
    g = Game(rom, cgb, None)
    try:
        select_follower(g, "THIS MON", 0)
        # Set up a vulnerable lead, then let an actual enemy attack knock it
        # out. Forced switching must not change the manually selected follower.
        g.put("wOptions", 0x81)
        g.put("wPartyMon1HP", [0, 1])
        g.put("wPartyMon1Moves", [150, 0, 0, 0])  # Splash
        g.put("wPartyMon1PP", [40, 0, 0, 0])
        g.put("wNumBagItems", 1)
        g.put("wBagItems", [0x33, 3, 255])  # Poke Doll ends the battle
        g.put("wCurEnemyLVL", 14)
        g.put("wCurOpponent", SPECIES["RATTATA"])
        g.until("FIGHT")
        for _ in range(80):
            if "Use next" in g.text():
                break
            g.tap("a", 60)
        else:
            raise AssertionError(g.text())
        assert g.get("wPartyMon1HP", 2) == bytes(2)
        assert g.get("wPreferredFollowerSlot") == 1
        g.tap("a", 100)
        assert "Bring out which" in g.text(), g.text()
        g.choose(1)
        g.tap("a", 130)
        g.until("FIGHT")
        assert g.get("wPlayerMonNumber") == 1
        g.tap("down")
        g.tap("a", 65)
        assert "DOLL" in g.text(), g.text()
        g.tap("a", 180)
        return_to_field(g)
        assert not g.get("wIsInBattle")
        assert_hidden(g, 1)
        print(("CGB" if cgb else "DMG"), "actual enemy knockout, forced switch and hidden manual follower passed", flush=True)
    finally:
        g.gb.stop(False)


def follower_options(rom, cgb, output):
    g = Game(rom, cgb, None)
    original = g.state()
    assert g.get("wPreferredFollowerSlot") == 0  # old saves retain AUTO
    select_follower(g, "NONE", 2, output / "follower-options.png" if cgb else None)
    assert_hidden(g)
    if cgb:
        g.gb.screen.image.save(output / "no-follower.png")
    hidden = g.state()

    # B and the CANCEL row both leave the saved choice untouched.
    for cancel_with_b in (True, False):
        g.restore(hidden)
        g.party(5)
        g.action("FOLLOW", 45)
        if cancel_with_b:
            g.tap("b", 65)
        else:
            g.action("CANCEL", 65)
        return_to_field(g)
        assert_hidden(g)

    # All four connection directions must keep the follower off, every frame.
    for source, x, y, direction, target in CROSSINGS:
        g.restore(hidden)
        warp(g, source, x, y)
        g.put("wNumberOfNoRandomBattleStepsLeft", 255)
        g.gb.button(direction, 130)
        for _ in range(134):
            g.tick()
            assert_hidden(g)
        assert g.get("wCurMap") == MAPS[target][0]
        if cgb:
            check_scene(g, target)

    # Reordering or removing party data must not turn the $ff sentinel into a slot.
    g.restore(hidden)
    g.party(1)
    g.action("SWITCH", 45)
    g.choose(4)
    g.tap("a", 70)
    return_to_field(g)
    assert_hidden(g)
    g.restore(hidden)
    g.put("wWhichPokemon", 2)
    g.put("wRemoveMonFromBox", 0)
    invoke(g, "_RemovePokemon")
    assert g.get("wPreferredFollowerSlot") == 255 and g.get("wPartyCount") == 5

    # No visible companion must not disable any compatible party member's HMs.
    g.restore(hidden)
    g.put("wObtainedBadges", 255)
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [0x2c, 1, 255])  # TM CASE
    g.put("wCaseCounts1", bytes([0, 1]) * 5)
    g.put("wPartySpecies", [SPECIES["MAGIKARP"]] * 5 + [SPECIES["MEW"], 255])
    for move in (15, 19, 57, 70, 148):
        assert invoke(g, "FindFieldHMUser", D=move) & 0x80
        assert g.get("wWhichPokemon") == 5 and g.get("wPreferredFollowerSlot") == 255

    # Confirm a normal save and a fresh emulator boot, with no save state.
    g.restore(hidden)
    g.start_item("SAVE")
    g.tap("a", 220)
    save = io.BytesIO()
    g.gb.stop(ram_file=save)
    g = Game(rom, cgb, None, save.getvalue())
    assert_hidden(g)
    select_follower(g, "THIS MON", 5)
    assert g.get("wPreferredFollowerSlot") == 6 and g.get("wFollowerPartySlot") == 5
    assert g.get("wFollowerShiny") == 1
    select_follower(g, "AUTO", 3)
    assert g.get("wPreferredFollowerSlot") == 0 and g.get("wFollowerPartySlot") == 0

    # The starter's special expressions and healing scripts must also respect NONE.
    g.restore(original)
    g.put("wPartyMon1", SPECIES["PIKACHU"])
    g.put("wPartySpecies", SPECIES["PIKACHU"])
    g.put("wPartyMon1OT", g.get("wPlayerName", 11))
    g.put("wPartyMon1OTID", g.get("wPlayerID", 2))
    g.tick(40)
    select_follower(g, "NONE")
    warp(g, "VIRIDIAN_POKECENTER", 3, 4)
    g.tap("up")
    g.tap("a", 80)
    for _ in range(40):
        g.tap("a", 90)
        if "fighting fit" in g.text():
            break
    return_to_field(g)
    assert_hidden(g)
    assert not g.get("wd472") & 128
    g.gb.stop(False)
    print(("CGB" if cgb else "DMG"), "NONE, AUTO, selected/shiny follower, cancel, swaps, removal, HMs, healing, save/reload", flush=True)


def measure_connections(rom, cgb):
    g = Game(rom, cgb, None)
    initial = g.state()
    results = []
    for source, x, y, direction, target in CROSSINGS:
        g.restore(initial)
        warp(g, source, x, y)
        g.put("wNumberOfNoRandomBattleStepsLeft", 255)
        events = []
        labels = ("CheckMapConnections.loadNewMap", "RefreshConnectedMapColors",
                  "LoadFieldColors", "InitMapSprites", "LoadTileBlockMap", "OverworldLoopLessDelay")
        for label in labels:
            g.gb.hook_register(*SYMBOL[label], lambda name: events.append((name, g.gb.frame_count)), label)
        g.gb.button(direction, 130)
        g.tick(134)
        for label in labels:
            g.gb.hook_deregister(*SYMBOL[label])
        start = next(frame for name, frame in events if name == labels[0])
        end = next(frame for name, frame in events if name == labels[-1] and frame >= start)
        assert end - start <= 3, (source, target, events)
        assert not any(name == "LoadFieldColors" for name, _ in events)
        assert g.get("wCurMap") == MAPS[target][0]
        if cgb:
            check_scene(g, target)
        results.append(dict(cgb=cgb, source=source, destination=target, frames=end - start))
    g.gb.stop(False)
    return results


def connection_fallbacks(rom):
    g = Game(rom, True, None)
    initial = g.state()
    for variable, value in (("hMapColorActive", 0), ("hMapColorPage", 0)):
        g.restore(initial)
        warp(g, "ROUTE_1", 10, 32)
        g.put("wNumberOfNoRandomBattleStepsLeft", 255)
        visits = []
        g.gb.hook_register(*SYMBOL["RefreshConnectedMapColors"], lambda _: g.put(variable, value), None)
        g.gb.hook_register(*SYMBOL["LoadFieldColors"], lambda _: visits.append(True), None)
        g.gb.button("down", 130)
        g.tick(134)
        g.gb.hook_deregister(*SYMBOL["RefreshConnectedMapColors"])
        g.gb.hook_deregister(*SYMBOL["LoadFieldColors"])
        assert visits, variable
        check_scene(g, "PALLET_TOWN")
    g.gb.stop(False)
    print("Inactive or changed attributes still trigger the full color rebuild", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    connection_fallbacks(args.rom)
    measurements = []
    for color in (True, False):
        battle_fainted_follower(args.rom, color)
        fainted_follower(args.rom, color)
        follower_options(args.rom, color, args.output)
        measurements.extend(measure_connections(args.rom, color))
    (args.output / "connections.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(measurements, flush=True)

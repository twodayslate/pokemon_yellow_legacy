"""Exercise TM gifts, purchases, bag migration, teaching and field HMs in PyBoy."""
import argparse
import io
import re
from pathlib import Path

from test_shinies import Game, ROOT, SPECIES, SYMBOL, addr, old_save

HM01, TM01, CASE = 0xC4, 0xC9, 0x2C
COUNTER, SOFTBOILED, ICE_BEAM = TM01 + 17, TM01 + 40, TM01 + 12


def legacy_bag(items):
    save = bytearray(old_save())
    offset = addr("sMainData") - 0x8000 + addr("wNumBagItems") - addr("wMainDataStart")
    bag = bytes([len(items), *(byte for pair in items for byte in pair), 255])
    save[offset:offset + len(bag)] = bag
    save[0x3523] = ~sum(save[0x2598:0x3523]) & 255
    return bytes(save)


def count(g, item):
    index = item - HM01
    for n, slots in enumerate((27, 12, 9, 5, 2), 1):
        if index < slots:
            address = addr(f"wCaseCounts{n}") + index * 2
            return int.from_bytes(bytes(g.mem[address:address + 2]), "big")
        index -= slots
    raise ValueError(item)


def warp(g, name, x, y):
    # Position a legacy save next to the NPC. Interactions use the regular game UI.
    maps = (ROOT / "constants/map_constants.asm").read_text()
    match = re.search(r"map_const\s+" + name + r",\s*(\d+),\s*\d+\s*;\s*\$(\w+)", maps)
    width, map_id = int(match[1]), int(match[2], 16)

    def place(_):
        view = addr("wOverworldMap") + 7 + width + (width + 6) * (y // 2) + x // 2
        for key, value in dict(wCurMap=map_id, wDestinationWarpID=255, wXCoord=x,
                wYCoord=y, wXBlockCoord=x % 2, wYBlockCoord=y % 2, wCurMapTileset=0,
                wCurrentTileBlockMapViewPointer=view.to_bytes(2, "little"), wWalkCounter=0,
                wd736=0, wPlayerMovingDirection=0, wSpritePlayerStateData1FacingDirection=4).items():
            g.put(key, value)

    g.gb.hook_register(*SYMBOL["LoadMapData"], place, None)
    g.put("hWarpDestinationMap", map_id)
    g.put("wd72d", g.get("wd72d") | 8)
    g.tick(210)
    g.gb.hook_deregister(*SYMBOL["LoadMapData"])


def return_to_field(g):
    seen = []
    g.gb.hook_register(*SYMBOL["OverworldLoopLessDelay"], lambda _: seen.append(True), None)
    for _ in range(35):
        g.tick(8)
        if seen:
            break
        g.tap("b", 75)
    g.gb.hook_deregister(*SYMBOL["OverworldLoopLessDelay"])
    assert seen, g.text()


def claim(g, item):
    if item == COUNTER:
        warp(g, "CELADON_MART_3F", 16, 6)
    else:
        warp(g, "CELADON_CITY", 22, 17)
    g.tap("up")
    g.tap("a", 100)
    g.until("received")
    g.tap("a", 120)
    return_to_field(g)
    assert count(g, item) == 1


def open_shop(g, extras):
    warp(g, "CELADON_MART_2F", 6, 4)
    g.tap("up")
    g.tap("a", 100)
    g.until("BUY")
    stock = g.get("wItemList", 13)
    assert stock[0] == 9 + len(extras)
    assert list(stock[10:stock[0] + 2]) == [*extras, 255]
    g.tap("a", 90)
    g.until("MEGPNCH")


def buy(g, item, index, cash, price, quantity=1):
    g.put("wPlayerMoney", bytes.fromhex(f"{cash:06d}"))
    old_count = count(g, item)
    for _ in range(16):
        pos = g.get("wCurrentMenuItem") + g.get("wListScrollOffset")
        if pos == index:
            break
        g.tap("down" if pos < index else "up", 15)
    else:
        raise AssertionError(g.text())
    g.tap("a", 50)
    assert g.get("wcf91") == item and g.get("wMaxItemQuantity") == (9 if price == 100000 else 99)
    for _ in range(quantity - 1):
        g.tap("up")
    assert g.get("hMoney", 3).hex() == f"{price * quantity:06d}"
    g.tap("a", 80)
    g.until("YES")
    g.tap("a", 160)
    total = price * quantity
    if cash >= total:
        assert g.get("wPlayerMoney", 3).hex() == f"{cash - total:06d}"
        assert count(g, item) == old_count + quantity
    else:
        assert count(g, item) == old_count and g.get("wPlayerMoney", 3).hex() == f"{cash:06d}"
    g.tap("a", 65)


def gifts_and_shop(rom):
    g = Game(rom, True, None, legacy_bag([(20, 3)]))
    initial = g.state()
    open_shop(g, [])
    g.restore(initial)
    g.put("wGameStage", 1)
    open_shop(g, [])
    for first, other in ((COUNTER, SOFTBOILED), (SOFTBOILED, COUNTER)):
        g.restore(initial)
        claim(g, first)
        once = g.state()
        open_shop(g, [first])
        buy(g, first, 9, 99999, 100000)
        g.restore(once)
        claim(g, other)
        both = g.state()
        open_shop(g, [COUNTER, SOFTBOILED])
        buy(g, first, 9 if first == COUNTER else 10, 250000, 100000)
        buy(g, first, 9 if first == COUNTER else 10, 150000, 100000)
        g.restore(both)
        g.put("wGameStage", 1)
        open_shop(g, [COUNTER, SOFTBOILED])
        buy(g, other, 9 if other == COUNTER else 10, 19600, 9800, 2)
    g.gb.stop(False)
    print("PASS both NPC gifts in either order, independent stock, repeated purchases, insufficient funds and both price tiers", flush=True)


def invoke(g, name, **registers):
    # Call the assembled routine on the emulated CPU; use only from disposable
    # states. The private ROM overlay supplies the call and a return checkpoint.
    bank, target = SYMBOL[name]
    start = 0x7FC0
    stub = bytes([0xF3, 0x31, 0xFE, 0xDF, 0xCD, target & 255, target >> 8, 0x18, 0xFE])
    g.mem[bank, start:start + len(stub)] = stub
    g.mem[0x2000] = bank
    g.put("hLoadedROMBank", bank)
    cpu = g.gb.register_file
    for reg, value in registers.items():
        setattr(cpu, reg, value)
    cpu.PC = start
    g.tick(3)
    assert cpu.PC == start + 7, (name, hex(cpu.PC))
    return cpu.F


def machines(rom):
    # Exercise duplicate stacks, quantities above 255 and both ends of the case.
    items = [(20, 3), *((HM01 + i, 1) for i in range(5)), (ICE_BEAM, 99),
             (ICE_BEAM, 99), (ICE_BEAM, 99), (TM01 + 49, 2)]
    g = Game(rom, True, None, legacy_bag(items))
    assert g.get("wNumBagItems", 6) == bytes([2, 20, 3, CASE, 1, 255])
    assert count(g, ICE_BEAM) == 297 and count(g, TM01 + 49) == 2
    field = g.state()
    for i, (move, badge) in enumerate([(15, 1), (19, 2), (57, 4), (70, 3), (148, 0)]):
        for compatible, owned, badges, slot in [
            (True, True, 1 << badge, 4), (True, False, 1 << badge, None),
            (True, True, 0, None), (False, True, 1 << badge, None),
        ]:
            g.restore(field)
            g.put("wEventFlags", bytes(addr("wGrassRate") - addr("wEventFlags")))
            g.put("wObtainedBadges", badges)
            g.put("wPreferredFollowerSlot", 5)
            species = SPECIES["MEW"] if compatible else SPECIES["MAGIKARP"]
            g.put("wPartySpecies", [species] * 6 + [255])
            if not owned:
                g.put("wCaseCounts1", bytes(10))
            result = invoke(g, "FindFieldHMUser", D=move)
            assert bool(result & 0x80) == (slot is not None), (i, compatible, owned, badges)
            if slot is not None:
                assert g.get("wWhichPokemon") == slot
        g.restore(field)
        g.put("wObtainedBadges", 255)
        g.put("wPreferredFollowerSlot", 5)
        g.put("wPartySpecies", [SPECIES["MAGIKARP"]] * 5 + [SPECIES["MEW"], 255])
        assert invoke(g, "FindFieldHMUser", D=move) & 0x80 and g.get("wWhichPokemon") == 5
    g.restore(field)
    g.put("wObtainedBadges", 255)
    g.party(0)
    assert "SURF" in g.text() and "STRENGTH" in g.text(), g.text()
    g.restore(field)
    g.start_item("ITEM")
    g.choose(1)
    g.tap("a", 45)
    assert "CUT" in g.text() and "FIELD USE" in g.text()
    for _ in range(5):
        g.tap("down")
    assert "ICE BEAM" in g.text() and g.get("wCaseCursor") == ICE_BEAM
    g.tap("a", 65)
    g.until("YES")
    g.tap("a", 100)
    assert "ABLE" in g.text()
    g.choose(0)
    g.tap("a", 100)
    for _ in range(12):
        if count(g, ICE_BEAM) == 296:
            break
        g.tap("a", 60)
    assert count(g, ICE_BEAM) == 296 and 58 in g.get("wPartyMon1Moves", 4), g.text()
    return_to_field(g)
    g.start_item("SAVE")
    g.tap("a", 220)
    save = io.BytesIO()
    g.gb.stop(ram_file=save)
    g = Game(rom, True, None, save.getvalue())
    assert count(g, ICE_BEAM) == 296 and 58 in g.get("wPartyMon1Moves", 4)
    assert g.get("wNumBagItems", 6) == bytes([2, 20, 3, CASE, 1, 255])
    g.start_item("ITEM")
    g.choose(1)
    g.tap("a", 45)
    for _ in range(5):
        g.tap("down")
    g.tap("a", 65)
    g.until("YES")
    g.tap("a", 100)
    assert "KNOWS" in g.text() and "ABLE" in g.text(), g.text()
    g.gb.stop(False)
    print("PASS old-save migration, five HM badges and ownership, party compatibility, follower priority and fallback, TM teaching, consumption and cold Continue", flush=True)


def transfers(rom):
    g = Game(rom, True, None, legacy_bag([(20, 3), (ICE_BEAM, 5)]))
    field = g.state()
    warp(g, "CELADON_MART_2F", 6, 4)
    g.tap("up")
    g.tap("a", 100)
    g.until("BUY")
    g.choose(1)
    g.tap("a", 90)
    g.until("TM CASE")
    g.choose(1)
    g.tap("a", 60)
    g.tap("a", 60)
    assert "MONEY" in g.text() and "ABCDEF" not in g.text(), g.text()
    g.tap("a", 75)
    g.until("YES")
    g.tap("a", 100)
    assert count(g, ICE_BEAM) == 4 and g.get("wPlayerMoney", 3).hex() == "005000"

    g.restore(field)
    warp(g, "REDS_HOUSE_2F", 0, 2)
    g.tap("up")
    g.tap("a", 80)
    g.until("DEPOSIT")
    g.choose(1)
    g.tap("a", 100)
    g.until("TM CASE")
    g.choose(1)
    g.tap("a", 70)
    g.tap("a", 60)
    g.until("many")
    g.tap("a", 70)
    g.tap("a", 70)
    assert count(g, ICE_BEAM) == 4
    assert g.get("wNumBoxItems", 6) == bytes([2, 20, 1, ICE_BEAM, 1, 255])
    return_to_field(g)
    g.tap("a", 80)
    g.until("WITHDRAW")
    g.choose(0)
    g.tap("a", 100)
    g.until("ICEBEAM")
    g.choose(1)
    g.tap("a", 80)
    g.until("many")
    g.tap("a", 70)
    g.tap("a", 70)
    assert count(g, ICE_BEAM) == 5
    assert g.get("wNumBoxItems", 4) == bytes([1, 20, 1, 255])
    g.gb.stop(False)
    print("PASS sale, PC deposit and withdrawal of individual copies", flush=True)


def field_controls(rom):
    g = Game(rom, True, None, legacy_bag([(HM01 + 2, 1), (HM01 + 4, 1)]))
    field = g.state()
    warp(g, "PALLET_TOWN", 5, 13)
    g.put("wPreferredFollowerSlot", 6)
    g.put("wObtainedBadges", 255)
    g.tap("down")
    g.tap("a", 120)
    g.until("YES")
    assert "Have PEARL" in g.text() and "use SURF" in g.text(), g.text()
    g.tap("a", 140)
    assert g.get("wWalkBikeSurfState") == 2 and 57 not in g.get("wPartyMon6Moves", 4)
    g.restore(field)
    g.start_item("ITEM")
    g.choose(0)
    g.tap("a", 70)
    g.tap("down")
    assert "FLASH" in g.text()
    g.put("wPartySpecies", [SPECIES["LAPRAS"]] * 5 + [SPECIES["MEW"], 255])
    g.put("wPartyMon6Species", SPECIES["MEW"])
    g.put("wPreferredFollowerSlot", 6)
    g.put("wObtainedBadges", 255)
    g.put("wMapPalOffset", 6)
    g.tap("select", 110)
    assert "lights the area" in g.text() and g.get("wMapPalOffset") == 0, g.text()
    assert g.get("wWhichPokemon") == 5 and 148 not in g.get("wPartyMon6Moves", 4)
    g.gb.stop(False)
    print("PASS contextual Surf and case Flash without teaching a battle move", flush=True)


def full_bag_gift(rom):
    g = Game(rom, True, None, legacy_bag([(20, 99)] * 59))
    warp(g, "CELADON_MART_3F", 16, 6)
    g.tap("up")
    g.tap("a", 100)
    g.until("full")
    return_to_field(g)
    open_shop(g, [])
    assert g.get("wNumBagItems") == 59
    g.gb.stop(False)
    print("PASS a failed gift in a full bag leaves the TM locked", flush=True)


def consumed_gift(rom):
    g = Game(rom, True, None, legacy_bag([(20, 3)]))
    claim(g, COUNTER)
    g.start_item("ITEM")
    g.choose(1)
    g.tap("a", 70)
    g.tap("select", 60)
    g.tap("a", 75)
    g.until("YES")
    g.tap("a", 100)
    return_to_field(g)
    assert count(g, COUNTER) == 0
    g.start_item("SAVE")
    g.tap("a", 220)
    save = io.BytesIO()
    g.gb.stop(ram_file=save)
    g = Game(rom, True, None, save.getvalue())
    assert count(g, COUNTER) == 0
    open_shop(g, [COUNTER])
    buy(g, COUNTER, 9, 100000, 100000)
    g.gb.stop(False)
    print("PASS discarded gift remains unlocked after cold Continue", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, default=ROOT / "pokeyellow_portable.gbc", nargs="?")
    args = parser.parse_args()
    machines(args.rom)
    gifts_and_shop(args.rom)
    transfers(args.rom)
    field_controls(args.rom)
    full_bag_gift(args.rom)
    consumed_gift(args.rom)

"""Exercise field shortcuts and PC transfers through the game UI on a legacy save."""
import argparse
from pathlib import Path

from test_field_features import box, boxed_save, cartridge_ram, open_ball
from test_machines import legacy_bag, return_to_field, warp
from test_shinies import Game, SYMBOL, addr, packed_name


def sram(g):
    # PyBoy's bank-indexed view also works inside a CPU checkpoint callback.
    return b"".join(bytes([*g.mem[i, 0xa000:0xbfff], g.mem[i, 0xbfff]]) for i in range(4))


def pick(g, index):
    if index >= 10 and g.get("wPCPickerIndex") < 10:
        g.tap("right", 25)
    for _ in range(20):
        current = g.get("wPCPickerIndex")
        if current == index:
            break
        g.tap("down" if current < index else "up", 25)
    assert g.get("wPCPickerIndex") == index, g.text()
    g.tap("a", 65)


def confirm(g, yes):
    g.until("YES")
    g.choose(0 if yes else 1)
    g.tap("a", 150)


def rename(g, index, name, yes=True):
    g.choose(5)
    g.tap("a", 55)
    pick(g, index)
    assert "BOX NAME" in g.text()
    for letter in name:  # test names use the first row of the real keyboard
        col = (g.get("wTopMenuItemX") - 1) // 2
        target = ord(letter) - ord("A")
        for _ in range(abs(target - col)):
            g.tap("right" if col < target else "left")
        g.tap("a", 24)
    g.tap("start" if name else "b", 65)
    if name:
        assert name in g.text(), g.text()
        confirm(g, yes)
    assert "WITHDRAW" in g.text(), g.text()


def move(g, source, slot=None, dest=None):
    g.choose(4)
    g.tap("a", 60)
    assert "MOVE FROM BOX" in g.text(), g.text()
    pick(g, source)
    if slot is None:
        return
    assert "MOVE WHICH" in g.text(), g.text()
    pick(g, slot)
    assert "MOVE TO BOX" in g.text(), g.text()
    if dest is not None:
        pick(g, dest)


def make_box(names):
    record = box(names)
    for i in range(len(names)):
        base = addr(f"wBoxMon{i + 1}") - addr("wBoxCount")
        # Distinct moves, experience, stat experience, DVs and PP for every slot.
        record[base + 8:base + 33] = bytes((i * 37 + n) % 256 for n in range(25))
        base = addr(f"wBoxMon{i + 1}OT") - addr("wBoxCount")
        record[base:base + 11] = packed_name("TRAINER" + chr(65 + i))
    return record


def members(record):
    offsets = [addr(k) - addr("wBoxCount") for k in ("wBoxMons", "wBoxMonOT", "wBoxMonNicks")]
    assert record[1 + record[0]] == 255
    return [tuple([record[i + 1]] + [bytes(record[base + i * size:base + (i + 1) * size])
                for base, size in zip(offsets, (33, 11, 11))]) for i in range(record[0])]


def check_boxes(save, expected, active):
    size = addr("wBoxDataEnd") - addr("wBoxCount")
    for i, wanted in enumerate(expected):
        offset = addr("sCurBoxData") - 0x8000 if i == active else 0x4000 + (i // 6) * 8192 + (i % 6) * size
        assert members(save[offset:offset + size]) == wanted, (active, i)
    for bank in (0x4000, 0x6000):
        end = bank + size * 6
        assert (sum(save[bank:end + 1]) & 255) == 255
        for i in range(6):
            start = bank + i * size
            assert ((sum(save[start:start + size]) + save[end + 1 + i]) & 255) == 255


def storage(rom, cgb):
    boxes = [make_box([]) for _ in range(12)]
    boxes[0] = make_box(["EEVEE"])
    boxes[1] = make_box(["LAPRAS", "KRABBY", "PIKACHU"])
    boxes[6] = make_box(["LAPRAS"] * 20)
    boxes[11] = make_box(["PIDGEY"] * 18)
    expected = [members(b) for b in boxes]
    g = Game(rom, cgb, None, boxed_save(0, boxes))
    g.pc()
    original = sram(g)
    assert "BOX 1" in g.text()
    rename(g, 0, "")
    rename(g, 0, "BAD", False)
    assert original == sram(g)
    rename(g, 0, "ABCDEFGHIH", True)
    assert "ABCDEFGHIH" in g.text(), g.text()
    rename(g, 11, "BID", True)
    pc_state = g.state()
    preview = []
    g.gb.hook_register(*SYMBOL["StartTransmission_Send9Rows"], lambda _: preview.append(g.text()), None)
    g.choose(6)
    g.tap("a", 160)
    assert preview and "ABCDEFGHIH" in preview[0], preview
    g.gb.hook_deregister(*SYMBOL["StartTransmission_Send9Rows"])
    g.restore(pc_state)
    after_names = sram(g)
    pointer = addr("sMainData") - 0x8000 + addr("wCurMapTextPtr") - addr("wMainDataStart")
    assert int.from_bytes(after_names[pointer:pointer + 2], "little") == addr("ViridianPokecenter_TextPointers")
    party = g.get("wPartyDataStart", addr("wPartyDataEnd") - addr("wPartyDataStart"))
    for source, slot, dest, message in [(3, None, None, "empty"), (1, 0, 1, "already"), (1, 0, 6, "full")]:
        move(g, source, slot, dest)
        assert message in g.text(), g.text()
        g.until("WITHDRAW")
    move(g, 1, 1)
    g.tap("b", 60)
    move(g, 1, 1, 11)
    confirm(g, False)
    assert sram(g) == after_names, g.text()
    interrupted = []
    def checkpoint(_):
        # The second call starts after the complete source and its checksums
        # have landed, with the destination still holding its old contents.
        interrupted.append(sram(g))
    g.gb.hook_register(*SYMBOL["StoreMoveImage"], checkpoint, None)
    move(g, 1, 1, 11)
    confirm(g, True)
    g.until("WITHDRAW")
    g.gb.hook_deregister(*SYMBOL["StoreMoveImage"])
    expected[11].append(expected[1].pop(1))
    check_boxes(sram(g), expected, 0)
    assert len(interrupted) == 2
    replay = Game(rom, cgb, None, interrupted[1])
    check_boxes(sram(replay), expected, 0)
    replay.gb.stop(False)
    for src, slot, dst in [(11, 18, 0), (0, 0, 1)]:
        move(g, src, slot, dst)
        confirm(g, True)
        g.until("WITHDRAW")
        expected[dst].append(expected[src].pop(slot))
        check_boxes(sram(g), expected, 0)
    assert g.get("wPartyDataStart", len(party)) == party
    assert g.get("wCurrentBoxNum") == 128
    # Switch the active box using the renamed box picker; cold-load and reopen.
    g.choose(3)
    g.tap("a", 80)
    confirm(g, True)
    assert "CHANGE BOX" in g.text() and "ABCDEFGHIH" in g.text(), g.text()
    pick(g, 11)
    g.until("WITHDRAW")
    assert "BID" in g.text(), g.text()
    saved = cartridge_ram(g)
    check_boxes(saved, expected, 11)
    g = Game(rom, cgb, None, saved)
    assert members(g.get("wBoxCount", len(boxes[0]))) == expected[11]
    g.pc()
    assert "BID" in g.text()
    g.gb.stop(False)
    g = Game(rom, cgb, None, after_names)
    before_gift = g.state()
    warp(g, "CELADON_MANSION_ROOF_HOUSE", 4, 4)
    g.tap("up")
    g.tap("a", 100)
    for _ in range(55):
        if "ABCDEFGHIH on PC!" in g.text():
            break
        g.tap("b" if "YES" in g.text() else "a", 35)
    assert "ABCDEFGHIH on PC!" in g.text(), g.text()
    g.restore(before_gift)
    open_ball(g)
    for _ in range(60):
        if "ABCDEFGHIH!" in g.text():
            break
        g.tap("b" if "YES" in g.text() else "a", 42)
    assert "ABCDEFGHIH!" in g.text(), g.text()
    g.gb.stop(False)

    # A legacy save that has never switched boxes can have stale SRAM in
    # all 11 inactive slots. The first direct move must initialize them.
    first = [make_box(["KRABBY"]), *[make_box(["LAPRAS"] * 20) for _ in range(11)]]
    g = Game(rom, cgb, None, boxed_save(0, first, initialized=False))
    g.pc()
    interrupted.clear()
    g.gb.hook_register(*SYMBOL["StoreMoveImage"], checkpoint, None)
    move(g, 0, 0, 11)
    confirm(g, True)
    g.until("WITHDRAW")
    g.gb.hook_deregister(*SYMBOL["StoreMoveImage"])
    assert len(interrupted) == 2
    after = [[] for _ in range(12)]
    after[11] = members(first[0])
    check_boxes(sram(g), after, 0)
    g.gb.stop(False)
    # The reset interrupted a write to the active box inside the main checksum.
    g = Game(rom, cgb, None, interrupted[1])
    check_boxes(sram(g), after, 0)
    g.gb.stop(False)


def tools(rom, cgb):
    items = [6, 5, 0x47, 0x49, 0x4c, 0x4d, 0x4e, 0x45, 0x14]
    g = Game(rom, cgb, None, legacy_bag([(item, 1) for item in items]))
    warp(g, "PALLET_TOWN", 10, 10)
    g.tap("select", 160)
    assert "REGISTER" in g.text()
    return_to_field(g)
    field = g.state()

    def actions(item):
        g.start_item("ITEM")
        for _ in range(len(items)):
            pos = g.get("wListScrollOffset") + g.get("wCurrentMenuItem")
            if items[pos] == item:
                break
            g.tap("down" if items.index(item) > pos else "up", 20)
        g.tap("a", 65)
    for item in items:
        g.restore(field)
        actions(item)
        assert ("REGISTER" in g.text()) == (item != 0x14), (item, g.text())
        if item == 0x14:
            continue
        g.choose(3)
        g.tap("a", 130)
        assert g.get("wRegisteredTool", 2) == bytes([item, item ^ 255])
        return_to_field(g)
        if item == 0x4c:
            warp(g, "PALLET_TOWN", 5, 13)
            g.tap("down")
            g.put("wTileInFrontOfPlayer", 0)  # stale tile from an earlier interaction
        # Check dispatch through Select, including ordinary restrictions on dry land.
        seen = []
        g.gb.hook_register(*SYMBOL["UseItem"], lambda _: seen.append(g.get("wcf91")), None)
        g.tap("select", 140)
        assert seen == [item], (item, g.text())
        g.gb.hook_deregister(*SYMBOL["UseItem"])
        if item == 0x4c:
            assert "ROD" in g.text() and g.get("wTileInFrontOfPlayer"), g.text()
        if item == 6:
            return_to_field(g)
            assert g.get("wWalkBikeSurfState") == 1
            g.tap("select", 140)
            return_to_field(g)
            assert g.get("wWalkBikeSurfState") == 0
        if item == 5:
            assert "PALLET" in g.text(), g.text()
            g.tap("b", 80)
            return_to_field(g)
    g.restore(field)
    actions(6)
    g.choose(3)
    g.tap("a", 100)
    return_to_field(g)
    actions(5)
    g.choose(3)
    g.tap("a", 100)
    return_to_field(g)
    g.start_item("SAVE")
    g.tap("a", 220)
    g = Game(rom, cgb, None, cartridge_ram(g))
    assert g.get("wRegisteredTool", 2) == bytes([5, 250])
    saved_field = g.state()
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [0x14, 1, 255])
    g.tap("select", 150)
    assert "registered" in g.text(), g.text()
    g.restore(saved_field)
    actions(5)
    assert "UNREGISTER" in g.text()
    g.choose(3)
    g.tap("a", 100)
    assert g.get("wRegisteredTool", 2) == bytes([0, 255])
    g.gb.stop(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    rom = parser.parse_args().rom
    for mode in (True, False):
        storage(rom, mode)
        print("PASS box names, full party, cross-bank transfers, checksums, interrupted move and cold reload", mode, flush=True)
        tools(rom, mode)
        print("PASS Select dispatch for all eight tools, overworld controls, replacement and saved registration", mode, flush=True)

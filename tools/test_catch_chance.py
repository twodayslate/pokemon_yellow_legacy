"""Compare every species' assembled catch thresholds and play both outcomes of issue #48."""
import argparse
import hashlib
from pathlib import Path

from test_field_colors import rom_bytes
from test_machines import invoke, warp
from test_shinies import Game, SYMBOL, SPECIES, DEX

POKE, GREAT, ULTRA, SAFARI = 4, 3, 2, 8
ROLLS = {POKE: 256, GREAT: 201, ULTRA: 151, SAFARI: 151}


def gen1(rate, ball, hp, maximum, status, old_legacy=False):
    n = ROLLS[ball]
    s = 25 if status & 0x27 else 12 if status else 0
    divisor = 4 if old_legacy else 8 if ball == GREAT else 12
    x = min(255, maximum * 255 // divisor // max(1, hp // 4))
    return s * 256 + min(rate + 1, n - s) * (x + 1), x


def crystal(rate, ball, hp, maximum, status):
    if ball in (GREAT, SAFARI):
        rate += rate // 2
    elif ball == ULTRA:
        rate *= 2
    denominator, penalty = 3 * maximum, 2 * hp
    if denominator > 255:
        denominator = (denominator // 4) & 255
        penalty = max(1, (penalty // 4) & 255)
    if not denominator:
        return None  # Retail divides by zero for this max HP.
    threshold = max(1, (min(rate, 255) * ((denominator - penalty) & 255) // denominator) & 255)
    if status & 0x27:
        threshold += 10
    return (min(255, threshold) + 1) * ROLLS[ball]


def set_encounter(g, species, ball, hp, maximum, status, rate, crystal_rate):
    g.put("wEnemyMonSpecies2", species)
    g.put("wEnemyMonHP", hp.to_bytes(2, "big"))
    g.put("wEnemyMonMaxHP", maximum.to_bytes(2, "big"))
    g.put("wEnemyMonStatus", status)
    g.put("wEnemyMonActualCatchRate", rate)
    g.put("wSafariCrystalCatchRate", crystal_rate)
    g.put("wBattleType", 2 if ball == SAFARI else 0)
    g.put("wcf91", ball)


def check(g, species, ball, hp, maximum, status, rate, crystal_rate):
    set_encounter(g, species, ball, hp, maximum, status, rate, crystal_rate)
    invoke(g, "WildCatchThreshold")
    cpu = g.gb.register_file
    odds, x = gen1(rate, ball, hp, maximum, status)
    legacy, _ = gen1(rate, ball, hp, maximum, status, old_legacy=True)
    c = crystal(crystal_rate, ball, hp, maximum, status)
    expected = min(odds, legacy) if c is None else min(odds, legacy, c)
    assert (cpu.HL + 1, cpu.B + 1, cpu.C) == (expected, ROLLS[ball], x), (
        species, ball, hp, maximum, status, rate, crystal_rate, cpu.HL + 1, expected)
    return expected


def verify_species_tables(g, yellow, crystal_rom):
    # Verified retail English images. Offsets point to their Pokédex-order tables.
    def rates(path, digest, start, stride, catch_offset):
        data = path.read_bytes()
        assert hashlib.sha1(data).hexdigest() == digest, path
        rows = [start + stride * i for i in range(151)]
        assert [data[row] for row in rows] == list(range(1, 152))
        return [data[row + catch_offset] for row in rows]
    y = rates(yellow, "cc7d03262ebfaf2f06772c1a480c7d9d5f4a38e1", 0x383de, 28, 8)
    c = rates(crystal_rom, "f4cd194bdee0d04ca4eac29e09b8e4e9d818c133", 0x51424, 32, 9)
    ours = [rom_bytes(g, "BaseStats", i * 28 + 8, 1)[0] for i in range(151)]
    assert y == ours
    assert [(n, a, b) for n, a, b in zip(DEX, y, c) if a != b] == [
        ("DRAGONAIR", 27, 45), ("DRAGONITE", 9, 45)]
    print("All 151 retail species rates verified", flush=True)


def thresholds(g):
    count = 0
    for dex, name in enumerate(DEX, 1):
        rate = rom_bytes(g, "BaseStats", (dex - 1) * 28 + 8, 1)[0]
        crystal_rate = 45 if name in ("DRAGONAIR", "DRAGONITE") else rate
        for ball in ROLLS:
            for hp, maximum in ((20, 20), (57, 114), (1, 150)):
                for status in (0, 7, 8, 16, 32, 64):
                    check(g, SPECIES[name], ball, hp, maximum, status, rate, crystal_rate)
                    count += 1
    for maximum in (1, 2, 3, 7, 85, 86, 255, 256, 341, 342, 343, 511, 682, 683, 684, 703):
        for hp in {1, max(1, maximum // 2), maximum}:
            for ball in ROLLS:
                for rate in (0, 3, 127, 254, 255):
                    check(g, SPECIES["CHANSEY"], ball, hp, maximum, 0, rate, rate)
                    count += 1
    print(f"{count} assembled thresholds agree with the minimum across all 151 species and edge cases", flush=True)


def roll_boundaries(g):
    pending = []
    def random_byte(_):
        cpu = g.gb.register_file
        cpu.A = pending.pop(0)
        cpu.PC = g.mem[cpu.SP] | g.mem[cpu.SP + 1] << 8
        cpu.SP += 2

    g.gb.hook_register(*SYMBOL["Random"], random_byte, None)
    try:
        for ball, n in ROLLS.items():
            count = check(g, SPECIES["MEWTWO"], ball, 20, 20, 0, 3, 3)
            high, low = divmod(count - 1, 256)
            for rank in {0, count - 1, count, n * 256 - 1}:
                outer, inner = divmod(rank, 256)
                pending[:] = ([255] if n < 256 else []) + [outer]
                if outer == high:
                    pending.append(inner)
                flags = invoke(g, "TryWildCatch")
                assert bool(flags & 0x10) == (rank < count), (ball, rank, high, low)
                assert not pending
    finally:
        g.gb.hook_deregister(*SYMBOL["Random"])


def safari(g):
    warp(g, "SAFARI_ZONE_CENTER", 14, 15)
    g.put("wSafariSteps", [1, 250])
    g.put("wNumSafariBalls", 30)
    g.put("wOptions", 1)
    g.put("wCurEnemyLVL", 10)
    g.put("wCurOpponent", SPECIES["DRAGONAIR"])
    g.until("BAIT")
    assert g.get("wBattleType") == 2
    def rates():
        return g.get("wEnemyMonActualCatchRate"), g.get("wSafariCrystalCatchRate")
    assert rates() == (27, 45)
    menu = g.state()
    for button, expected in (("right", (13, 22)), ("down", (54, 90))):
        g.restore(menu)
        g.put("wEnemyMonSpeed", [0, 0])
        if button == "down":
            # Expire the anger on this turn, through the game's normal path.
            g.gb.hook_register(*SYMBOL["PrintSafariZoneBattleText"],
                               lambda _: g.put("wSafariEscapeFactor", 1), None)
        g.tap(button)
        g.gb.button("a", 2)
        changed = False
        for frame in range(1200):
            g.tick()
            changed |= rates() == expected
            if changed and (button == "right" or rates() == (27, 45)):
                break
            if frame % 30 == 29:
                g.gb.button("a", 2)
        else:
            raise AssertionError((button, rates(), g.text()))
        if button == "down":
            g.gb.hook_deregister(*SYMBOL["PrintSafariZoneBattleText"])
    print("Safari encounter, bait, rock and anger expiry passed", flush=True)


def field_throw(g):
    g.put("wOptions", 1)
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [POKE, 4, 255])
    g.put("wPokedexOwned", bytes([255]) * 19)
    g.put("wCurEnemyLVL", 5)
    g.put("wCurOpponent", SPECIES["PIDGEY"])
    g.until("FIGHT")
    assert g.get("wEnemyMonActualCatchRate") == 255
    g.put("wEnemyMonMaxHP", [0, 20])
    g.put("wEnemyMonHP", [0, 20])
    g.put("wEnemyMonStatus", 0)
    g.tap("down")
    g.tap("a", 70)
    assert "BALL" in g.text()
    bag = g.state()
    bank, roll = SYMBOL["TryWildCatch.roll"]

    def random_byte(_):
        cpu = g.gb.register_file
        ret = g.mem[cpu.SP] | g.mem[cpu.SP + 1] << 8
        if g.get("hLoadedROMBank") == bank and roll <= ret < SYMBOL["WildCatchThreshold"][1]:
            cpu.A = pending.pop(0)
            cpu.SP += 2
            cpu.PC = ret

    g.gb.hook_register(*SYMBOL["Random"], random_byte, None)
    for hp, success in ((20, False), (20, True), (1, False), (1, True)):
        cutoff = min(gen1(255, POKE, hp, 20, 0)[0], crystal(255, POKE, hp, 20, 0)) // 256
        assert cutoff == (86 if hp == 20 else 247)
        pending = [cutoff - 1, 255] if success else [cutoff]
        g.restore(bag)
        g.put("wEnemyMonHP", [0, hp])
        g.gb.button("a", 3)
        for frame in range(1300):
            g.tick()
            text = g.text().lower()
            if success and "caught!" in text:
                break
            if not success and not pending and "fight" in text:
                break
            if frame % 30 == 29:
                g.gb.button("a", 2)
        else:
            raise AssertionError((hp, cutoff, success, g.text()))
        assert not pending
    g.gb.hook_deregister(*SYMBOL["Random"])
    print("In-game regular ball caught and missed at both HP cutoffs", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--references", nargs=2, type=Path, metavar=("YELLOW", "CRYSTAL"))
    args = parser.parse_args()
    for cgb in (True, False):
        g = Game(args.rom, cgb, None)
        try:
            start = g.state()
            if cgb:
                if args.references:
                    verify_species_tables(g, *args.references)
                thresholds(g)
                roll_boundaries(g)
                g.restore(start)
                safari(g)
                g.restore(start)
            field_throw(g)
        finally:
            g.gb.stop(False)

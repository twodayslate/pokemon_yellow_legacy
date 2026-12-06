"""Regression checks for trainer AI, badge boosts, field scripts, PC lists and EXP All."""
import argparse
from pathlib import Path

from test_machines import invoke, warp
from test_shinies import Game, ROOT, SPECIES, SYMBOL


def battle_rules(g, field):
    def scores(moves, types, dvs):
        g.restore(field)
        g.put("wEnemyMonMoves", bytes(moves))
        g.put("wEnemyMonDVs", bytes(dvs))
        g.put("wBattleMonType", bytes(types))
        g.put("wBuffer", bytes([10] * 4))
        g.put("wTrainerClass", 1)
        g.put("wAIMoveSpamAvoider", 0)
        invoke(g, "AIMoveChoiceModification3")
        return list(g.get("wBuffer", 4))

    # Tackle, ThunderShock and Water Gun against Water. Lower is preferred.
    assert scores([33, 84, 55, 0], [21, 21], [0, 0]) == [10, 9, 11, 10]
    for dvs in ([0, 0], [55, 0], [255, 255]):
        # Three Normal attacks and Defense Curl against Geodude.
        assert scores([1, 33, 34, 111], [5, 4], dvs) == [10] * 4
        # An actual Water Gun in slot four makes the resisted attacks less useful.
        assert scores([1, 33, 34, 55], [5, 4], dvs) == [11, 11, 11, 9]

    for species, boosted in (("PIKACHU", 100), ("PIDGEY", 90)):
        for badges, link in ((0, 0), (1, 0), (4, 0), (16, 0), (64, 0), (85, 4)):
            g.restore(field)
            g.put("wBattleMonSpecies", SPECIES[species])
            g.put("wObtainedBadges", badges)
            g.put("wLinkState", link)
            for stat in ("Attack", "Defense", "Speed", "Special"):
                g.put("wBattleMon" + stat, bytes([0, 80]))
            invoke(g, "ApplyBadgeStatBoosts")
            for bit, stat in enumerate(("Attack", "Defense", "Speed", "Special")):
                expected = boosted if badges & (1 << (2 * bit)) and not link else 80
                assert int.from_bytes(g.get("wBattleMon" + stat, 2), "big") == expected


def experience(g, field, *, shared, mixed=False, capped=False):
    g.restore(field)
    g.put("wOptions", 0x81)
    g.put("wPartyCount", 5)
    g.put("wPartySpecies", bytes([SPECIES["LAPRAS"]] * 5 + [255]))
    g.put("wDifficulty", int(capped))
    g.put("wObtainedBadges", 0)
    g.put("wGameStage", 0)
    # Lapras has Slow growth. The zero-badge Hard Mode cap is 2160 EXP.
    initial = [2135, 2160, 2150, 1663, 1663] if capped else [33750] * 5
    if mixed:
        initial[3] = 37237  # MIST will level up on the traded Pokémon's shared award.
    for n, exp in enumerate(initial, 1):
        level = (12 if exp == 2160 else 11) if capped else 30
        g.put(f"wPartyMon{n}Level", level)
        g.put(f"wPartyMon{n}Exp", exp.to_bytes(3, "big"))
        g.put(f"wPartyMon{n}OTID", g.get("wPlayerID", 2))
    if mixed:
        g.put("wPartyMon4OTID", bytes(b ^ 255 for b in g.get("wPlayerID", 2)))
        g.put("wPartyMon5HP", bytes(2))
    g.put("wNumBagItems", int(shared))
    g.put("wBagItems", [0x4b, 1, 255] if shared else [255])
    g.put("wCurOpponent", 200 + 22)  # Bird Keeper, third team leads with Pidgeotto
    g.put("wTrainerNo", 3)
    g.until("FIGHT")
    assert g.get("wEnemyMonSpecies") == SPECIES["PIDGEOTTO"]
    assert g.get("wEnemyMonBaseExp") == 113
    g.put("wEnemyMonLevel", 33)
    g.put("wEnemyMonHP", [0, 1])
    g.put("wEnemyMonSpeed", [0, 1])
    g.put("wEnemyMonMoves", [150, 0, 0, 0])  # Splash while testing the EXP dialogue.
    g.put("wBattleMonAttack", [2, 0])
    g.tap("a", 30)
    g.tap("a", 15)

    if capped:
        expected, direct, total = [25, 0, 10, 76, 76], 25, 162
    elif mixed:
        expected, direct, total = [472, 76, 76, 114, 0], 396, 342
    elif shared:
        expected, direct, total = [472, 76, 76, 76, 76], 396, 380
    else:
        expected, direct, total = [798, 0, 0, 0, 0], 798, 0
    individual_seen = shared_seen = mist_leveled = False
    finished = []
    hook = SYMBOL["HandleEnemyMonFainted.skipReplacingBattleMon"]
    g.gb.hook_register(*hook, finished.append, True)
    for frame in range(2500):
        g.tick()
        message = " ".join(g.text().split())
        if not shared:
            assert "EXP ALL shared" not in message
        individual_seen |= f"TIDE gained {direct} EXP Points!" in message
        shared_seen |= f"EXP ALL shared {total} EXP Points!" in message
        mist_leveled |= "MIST grew" in message
        if finished:
            break
        if frame % 16 == 0:
            g.gb.button("a", 2)
    g.gb.hook_deregister(*hook)
    assert finished and individual_seen and shared_seen == shared, (message, direct, total)
    if mixed:
        assert mist_leveled and g.get("wPartyMon4Level") == 31
    gains = [int.from_bytes(g.get(f"wPartyMon{n}Exp", 3), "big") - before
             for n, before in enumerate(initial, 1)]
    assert gains == expected, gains


def lists(g, field):
    for count in (0, 1, 2, 3, 6, 20, 50):
        for offset in (0, max(0, count - 2), count, 255):
            for row in (0, 1, 2):
                g.restore(field)
                g.put("wListCount", count)
                g.put("wListScrollOffset", offset)
                g.put("wCurrentMenuItem", row)
                invoke(g, "ClampListMenuPosition")
                top = min(offset, max(0, count - 2))
                assert g.get("wListScrollOffset") == top
                assert g.get("wCurrentMenuItem") == min(count, row + offset) - top
    g.restore(field)
    g.pc()
    g.choose(1)  # DEPOSIT
    g.tap("a", 75)
    for _ in range(5):
        g.tap("down")
    assert g.get("wListScrollOffset") == 3 and "PEARL" in g.text()
    g.tap("a", 60)
    g.tap("a", 120)
    g.until("WITHDRAW")
    assert g.get("wPartyCount") == 5 and g.get("wBoxCount") == 1
    g.choose(0)  # WITHDRAW
    g.tap("a", 75)
    assert "PEARL" in g.text() and "CANCEL" in g.text()


def field_scripts(g, field):
    g.restore(field)
    warp(g, "CERULEAN_BADGE_HOUSE", 5, 4)
    g.tap("up")
    g.tap("a", 65)
    g.until("BOULDER")
    menu = g.state()
    for index, stat in ((2, "DEFENSE"), (4, "SPEED")):
        g.restore(menu)
        for _ in range(index):
            g.tap("down")
        g.tap("a", 14)
        for _ in range(120):
            g.tick()
            if stat in g.text():
                break
        assert stat in g.text(), g.text()

    g.restore(field)
    warp(g, "SS_ANNE_BOW", 11, 3)
    g.put("wPlayerMoney", bytes.fromhex("012300"))
    g.put("wAmountMoneyWon", bytes.fromhex("340704"))
    for first_visit in (True, False):
        g.tap("up")
        g.tap("a", 35)
        rewarded = False
        for _ in range(20):
            rewarded |= "500" in g.text()
            if not g.text().strip():
                break
            g.tap("a", 30)
        assert not g.text().strip() and rewarded == first_visit
        assert g.get("wPlayerMoney", 3) == bytes.fromhex("012800")

    for rematch in (0, 1):
        g.restore(field)
        g.put("wGameStage", rematch)
        warp(g, "HALL_OF_FAME", 5, 6)
        positions = []
        hook = SYMBOL["HallOfFameResetEventsAndSaveScript"]
        g.gb.hook_register(*hook, lambda _: positions.append(
            (g.get("wPlayerMovingDirection"), g.get("wXCoord"), g.get("wYCoord"))), None)
        for _ in range(100):
            g.tap("a", 16)
            if positions:
                break
        g.gb.hook_deregister(*hook)
        assert positions and positions[0] == (0, 5, 2), positions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?", default=ROOT / "pokeyellow_portable.gbc")
    game = Game(parser.parse_args().rom, True, None)
    try:
        field = game.state()
        battle_rules(game, field)
        lists(game, field)
        field_scripts(game, field)
        for settings in ({"shared": True}, {"shared": True, "mixed": True},
                         {"shared": True, "capped": True}, {"shared": False}):
            experience(game, field, **settings)
        print("Passed AI, badge boosts, PC lists, S.S. Anne, Hall of Fame and EXP messages.")
    finally:
        game.gb.stop(False)

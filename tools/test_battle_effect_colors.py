"""Check capture colors through the success text and exercise every move animation in PyBoy."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_field_colors import MAPS, hardware_colors, remap, rom_bytes
from test_shinies import Game, SPECIES, SYMBOL

BALL_COLORS = bytes.fromhex("ff7f ff7f bc14 630c")
BATTLE_PAL = {52: 2, 54: 6, 55: 1, 71: 5, 75: 5, 78: 4, 84: 4, 92: 7}
SHELL_TILES = {0x33, 0x43, 0x37, 0x38, 0x47, 0x48}


def wild_battle(g):
    g.put("wOptions", 1)
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [4, 40, 255])  # regular Poké Balls
    g.put("wPokedexOwned", bytes([255]) * 19)
    g.put("wCurEnemyLVL", 5)
    g.put("wCurOpponent", SPECIES["BULBASAUR"])
    g.until("FIGHT")


def catch(g, cgb, item):
    g.put("wBagItems", [item, 40, 255])
    toss_anim = {4: 193, 3: 197, 2: 198, 1: 198}[item]
    g.put("wEnemyMonHP", [0, 1])
    g.put("wEnemyMonStatus", 5)
    g.put("wEnemyMonActualCatchRate", 255)
    g.tap("down")
    g.tap("a", 70)
    assert "BALL" in g.text()
    g.gb.button("a", 2)
    phases = set()
    toss_colors = set()
    shimmer = BALL_COLORS[:2] + BALL_COLORS[4:6] + BALL_COLORS[2:4] + BALL_COLORS[6:]
    for frame in range(1400):
        g.tick()
        anim = g.get("wAnimationID")
        text = g.text()
        caught = "caught!" in text
        oam = bytes(g.mem[0xfe00:0xfea0])
        shell = [(x, y, attr & 7) for y, x, tile, attr in iter_unpack("4B", oam)
                 if 0 < x < 168 and 0 < y < 160 and tile in SHELL_TILES]
        if shell and anim in (toss_anim, 194):
            phases.add(anim)
            if cgb:
                for slot in {slot for _, _, slot in shell}:
                    color = hardware_colors(g, 0xff6a, slot)
                    if anim == toss_anim:
                        toss_colors.add(color)
                    else:
                        assert color == BALL_COLORS, (item, anim, slot)
        if caught:
            g.tick(12)
            assert len(shell) == 4
            if cgb:
                left, top = min(x for x, _, _ in shell) - 8, min(y for _, y, _ in shell) - 16
                pixels = set(g.gb.screen.image.convert("RGB").crop((left, top, left + 16, top + 16)).getdata())
                assert pixels == {(224, 40, 40), (248, 248, 248), (24, 24, 24)}, pixels
                assert toss_colors == ({BALL_COLORS, shimmer} if item in (1, 2) else {BALL_COLORS}), (item, toss_colors)
            assert phases == {toss_anim, 194}, phases
            return
        if frame % 32 == 31:
            g.gb.button("a", 2)
    raise AssertionError(g.text())


def ghost_reveal(g):
    frames, shades = [], []
    tower = MAPS["POKEMON_TOWER_6F"][0]
    hooks = {
        "InitBattleCommon": lambda _: g.put("wCurMap", tower),
        "FlashSprite8TimesWithPalette.loop": lambda _: frames.append(g.gb.frame_count),
    }
    for name, callback in hooks.items():
        g.gb.hook_register(*SYMBOL[name], callback, None)
    try:
        g.put("wOptions", 1)
        g.put("wNumBagItems", 1)
        g.put("wBagItems", [0x48, 1, 255])  # Silph Scope
        g.put("wCurEnemyLVL", 35)
        g.put("wCurOpponent", SPECIES["MAROWAK"])
        for frame in range(2500):
            if frame % 32 == 0:
                g.gb.button("a", 3)
            g.tick()
            if frames and g.gb.frame_count == frames[-1] + 4:
                slot = g.mem[0xfe03] & 7
                enemy_colors = hardware_colors(g, 0xff68, 3)
                shade = g.mem[0xff49]
                assert hardware_colors(g, 0xff6a, slot) == remap(enemy_colors, shade)
                shades.append(shade)
            if len(shades) == 8 and "FIGHT" in g.text():
                break
        assert shades == [0x64, 0xe4] * 4 and "FIGHT" in g.text()
    finally:
        for name in hooks:
            g.gb.hook_deregister(*SYMBOL[name])
    print("Ghost Marowak used the enemy colors through all eight reveal phases", flush=True)


def bite(g, battle, cgb, turn, enabled=True):
    g.restore(battle)
    g.put("wOptions", 1 if enabled else 0x81)
    # One battler uses Bite, the other uses Splash. The normal battle menu,
    # move accuracy check and damage calculation all run.
    player, enemy = (44, 150) if turn == 0 else (150, 44)
    for name, move in (("wPartyMon1Moves", player), ("wBattleMonMoves", player),
                       ("wEnemyMonMoves", enemy)):
        g.put(name, [move, 0, 0, 0])
    g.put("wBattleMonSpeed", [0, 80])
    health = "wEnemyMonHP" if turn == 0 else "wBattleMonHP"
    before = int.from_bytes(g.get(health, 2), "big")
    cx, cy = (136, 41) if turn == 0 else (44, 81)
    gaps, impacts, sounds = [], [], []

    def pose(_):
        sprites = [(y, x, tile, flags) for y, x, tile, flags in
                   iter_unpack("4B", g.get("wShadowOAM", 160)) if y]
        assert g.get("hWhoseTurn") == turn
        jaws = [(y, x) for y, x, tile, flags in sprites if tile == 0x31 and flags & 0x40]
        assert len(jaws) == 2 and {x for _, x in jaws} == {cx - 8, cx}
        gaps.append(jaws[0][0] - cy)
        hits = [(x, y) for y, x, tile, _ in sprites if tile == 0x35]
        if hits:
            impacts.append((g.get("wSubAnimCounter"), *hits[0]))
        lo = 0 if turn == 0 else 40
        assert all(lo <= y - 16 and y - 16 + 8 <= lo + 56 for y, _, _, _ in sprites)
        if cgb:
            slots = {flags & 7 for _, _, _, flags in sprites}
            assert slots == {4}
            assert hardware_colors(g, 0xff6a, 4) == rom_bytes(g, "BattleEffectPalettes", 0, 8)

    def sound(_):
        if g.get("wAnimationID") == 44 and g.gb.register_file.A == 43:
            sounds.append(g.get("wSubAnimCounter"))

    g.gb.hook_register(*SYMBOL["AnimationBiteJaws.advance"], pose, None)
    g.gb.hook_register(*SYMBOL["GetMoveSound"], sound, None)
    try:
        g.tap("a", 35)
        assert ("BITE" if turn == 0 else "SPLASH") in g.text()
        g.gb.button("a", 2)
        for frame in range(1400):
            g.tick()
            if int.from_bytes(g.get(health, 2), "big") < before:
                break
            if frame % 24 == 23:
                g.gb.button("a", 2)
        else:
            raise AssertionError(("Bite never damaged the target", turn, g.text()))
    finally:
        g.gb.hook_deregister(*SYMBOL["AnimationBiteJaws.advance"])
        g.gb.hook_deregister(*SYMBOL["GetMoveSound"])
    if enabled:
        assert len(gaps) == 37 and gaps.count(0) == 2 and max(gaps) == 23, gaps
        assert sounds == [9, 26], sounds
        assert [frame for frame, _, _ in impacts] == [*range(9, 16), *range(26, 33)]
        first, second = impacts[0], impacts[-1]
        expected_x = (cx + 4, cx - 12) if turn == 0 else (cx - 12, cx + 4)
        assert (first[1], second[1]) == expected_x
    else:
        assert not gaps and not impacts and not sounds


def moves(g, battle):
    g.restore(battle)
    g.put("wEnemyMonStatus", 5)
    g.tap("a", 65)
    assert "TACKLE" in g.text()
    move_menu = g.state()
    completed = []
    def dispatch(_):
        # Let the menu and battle loop call MoveAnimation normally. Substitute
        # the script and its inputs here to cover either turn deterministically.
        g.put("hWhoseTurn", turn)
        g.put("wAnimationID", move)
        g.put("wPlayerMoveType", kind)
        g.put("wEnemyMoveType", kind)
    g.gb.hook_register(*SYMBOL["MoveAnimation"], dispatch, None)
    g.gb.hook_register(*SYMBOL["MoveAnimation.animationFinished"], lambda _: completed.append(True), None)
    colors = set()
    def loaded(_):
        colors.add(g.gb.register_file.C)
    def full(_):
        raise AssertionError(("no free effect palette", g.get("wAnimationID")))
    g.gb.hook_register(*SYMBOL["LoadBattleEffectColor"], loaded, None)
    # The only fall-through from the slot search is the full-cache case.
    slot_bank, load = SYMBOL["SetBattleEffectTileColor.load"]
    assert g.mem[slot_bank, load-2] == 0x18
    g.gb.hook_register(slot_bank, load-2, full, None)
    # The UI selected a real wild battle. Only the call dispatch and move
    # inputs are supplied here, so the animation engine can run every script.
    for turn in (0, 1):
        for move in range(1, 166):
            g.restore(move_menu)
            kind = rom_bytes(g, "Moves", (move - 1) * 6 + 3, 1)[0]
            completed.clear()
            colors.clear()
            g.gb.button("a", 2)
            for frame in range(160):
                g.gb.tick(10, False)
                if completed:
                    break
                if frame % 5 == 4:
                    g.gb.button("a", 2)
            else:
                raise AssertionError((turn, move, g.text()))
            if move in BATTLE_PAL:
                assert BATTLE_PAL[move] in colors, (turn, move, colors)
        print("All 165 moves passed on", "enemy turn" if turn else "player turn", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    for cgb in (True, False):
        game = Game(args.rom, cgb, None)
        try:
            field = game.state()
            wild_battle(game)
            battle = game.state()
            for turn in (0, 1):
                bite(game, battle, cgb, turn)
                bite(game, battle, cgb, turn, enabled=False)
            print("CGB" if cgb else "DMG", "Bite on both turns and with battle animations off", flush=True)
            for item in (4, 3, 2, 1):
                game.restore(battle)
                catch(game, cgb, item)
            print("CGB" if cgb else "DMG", "four ball types through landing, shakes and catch text", flush=True)
            if cgb:
                game.restore(field)
                ghost_reveal(game)
                moves(game, battle)
        finally:
            game.gb.stop(False)

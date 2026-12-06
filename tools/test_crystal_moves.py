"""Play both sides of the three Crystal move animations through the battle menu."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_battle_effect_colors import wild_battle
from test_field_colors import hardware_colors, rom_bytes
from test_shinies import Game, SYMBOL

SURF, BONEMERANG, TRI_ATTACK, SPLASH = 57, 155, 161, 150


def check_move(g, battle, move, turn, cgb, enabled):
    g.restore(battle)
    g.put("wOptions", 1 if enabled else 0x81)
    player, enemy = (move, SPLASH) if turn == 0 else (SPLASH, move)
    for party, attack in (("wPartyMon1", player), ("wBattleMon", player), ("wEnemyMon", enemy)):
        g.put(party + "Moves", [attack, 0, 0, 0])
        g.put(party + "PP", [20, 0, 0, 0])
    # Give the target enough HP for both Bonemerang hits and use X Accuracy.
    target = "wEnemyMon" if turn == 0 else "wBattleMon"
    g.put(target + "HP", [3, 0])
    g.put(target + "MaxHP", [3, 0])
    g.put("wPlayerBattleStatus2" if turn == 0 else "wEnemyBattleStatus2", 1)
    frames, damage, snapshots, shades = [], [], [], []
    colors = {SURF: {4: 1}, BONEMERANG: {4: 0}, TRI_ATTACK: {4: 10, 5: 1, 6: 11}}[move]

    def start(_):
        if g.get("wAnimationID") == move:
            snapshots.append((g.mem[0xff40], g.mem[0xff42], g.mem[0xff47], g.get("wTileMap", 360)))

    def end(_):
        if g.get("wAnimationID") == move:
            assert (g.mem[0xff40], g.mem[0xff42], g.mem[0xff47], g.get("wTileMap", 360)) == snapshots[-1]

    def frame(_):
        sprites = [s for s in iter_unpack("4B", g.get("wShadowOAM", 160)) if s[0]]
        assert g.get("hWhoseTurn") == turn
        assert len(sprites) <= 40 and all(y <= 104 for y, x, t, a in sprites)
        if cgb and not frames:
            for slot, index in colors.items():
                assert hardware_colors(g, 0xff6a, slot) == rom_bytes(g, "BattleEffectPalettes", index * 8, 8)
        shades.append(g.mem[0xff47])
        frames.append((g.get("wSubAnimCounter"), sprites))

    sample = "CrystalSurf.rippleFrame" if move == SURF else "PresentCrystalTargetFrame.present"
    hooks = {"MoveAnimation": start, "MoveAnimation.animationFinished": end, sample: frame}
    for name, callback in hooks.items():
        g.gb.hook_register(*SYMBOL[name], callback, None)
    try:
        g.tap("a", 35)
        g.gb.button("a", 2)
        hp = 768
        for n in range(1800):
            g.tick()
            value = int.from_bytes(g.get(target + "HP", 2), "big")
            if value != hp:
                assert 0 < value < hp
                damage.append(hp - value)
                hp = value
            if len(damage) == (2 if move == BONEMERANG else 1):
                break
            if n % 24 == 23:
                g.gb.button("a", 2)
        else:
            raise AssertionError((move, turn, damage, g.text()))
    finally:
        for name in hooks:
            g.gb.hook_deregister(*SYMBOL[name])
    assert len(snapshots) == len(damage)
    if not enabled:
        assert not frames
        return
    if move == BONEMERANG:
        assert [i for i, _ in frames] == list(range(51)) * 2
        first = frames[:51]
        # A 180-degree flight reversal must flip the art inside each tile too.
        flags = [a & 0x60 for _, _, _, a in first[0][1]]
        assert flags == ([0, 0, 0x60, 0x60] if turn == 0 else [0x60, 0x60, 0, 0])
        xs = [min(x for _, x, tile, _ in pose if tile < 0x33) for _, pose in first]
        assert xs[0] == xs[-1] and abs(xs[25] - xs[0]) >= 90
        assert (xs[25] > xs[0]) == (turn == 0)
        assert [i for i, s in first if len(s) == 13] == list(range(24, 31))
    elif move == TRI_ATTACK:
        assert [i for i, _ in frames] == list(range(107))
        normal = snapshots[0][2]
        assert shades == [normal ^ 255 if 90 <= i < 95 or 100 <= i < 105 else normal for i in range(107)]
        for i, slot in [(0, 4), (37, 5), (90, 6)]:
            assert next(n for n, s in frames if any(a & 7 == slot for _, _, _, a in s)) == i
        for _, sprites in frames:
            assert all(16 + 40 * turn <= y <= 64 + 40 * turn for y, x, t, a in sprites)
            assert all(x >= 100 if turn == 0 else x <= 68 for y, x, t, a in sprites)
    else:
        assert [i for i, _ in frames] == [i for i in range(184) for _ in range(2)]
        lowest = [min((y for y, _, _, _ in s), default=112) for _, s in frames]
        assert lowest[0] > 85 and min(lowest) <= 8 and lowest[-1] > 85


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    for cgb in (True, False):
        game = Game(args.rom, cgb, None)
        try:
            wild_battle(game)
            battle = game.state()
            for move in (BONEMERANG, TRI_ATTACK, SURF):
                for turn in (0, 1):
                    for enabled in (True, False):
                        check_move(game, battle, move, turn, cgb, enabled)
                print("CGB" if cgb else "DMG", move, "passed both turns with animations on and off", flush=True)
        finally:
            game.gb.stop(False)

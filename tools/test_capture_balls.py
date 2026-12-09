"""Play capture outcomes and validate ball art, palettes and the success-only stars."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_field_colors import hardware_colors
from test_machines import warp
from test_shinies import Game, SPECIES, SYMBOL

SHELL_TILES = {0x33, 0x43, 0x37, 0x38, 0x47, 0x48, 0x78, 0x79}
ACCENT_TILES = set(range(0x70, 0x78))
KINDS = {4: 0, 3: 1, 2: 2, 1: 3, 8: 4}
BODY = {4: (28, 5, 5), 3: (5, 12, 28), 2: (31, 25, 3),
        1: (18, 6, 24), 8: (11, 21, 7)}
SHADE = (21, 23, 25)
HIGHLIGHT = {4: (31, 14, 12), 3: (13, 22, 31), 2: (31, 29, 14),
             1: (27, 16, 31), 8: (21, 28, 12)}
ACCENT = {4: (19, 3, 5), 3: (29, 6, 7), 2: (21, 15, 1), 1: (31, 13, 23), 8: (19, 13, 5)}


def palette(*colors):
    return b"".join((r | g << 5 | b << 10).to_bytes(2, "little") for r, g, b in colors)


def sprites(g):
    return list(iter_unpack("4B", g.get("wShadowOAM", 160)))


def ball_patterns(g):
    return b"".join(bytes(g.mem[0, 0x8000 + tile*16:0x8010 + tile*16])
                    for tile in sorted(SHELL_TILES | ACCENT_TILES))


def catch(g, cgb, item, safari=False):
    """Use the normal ball menu and capture calculation, with an easy test target."""
    g.put("wEnemyMonHP", [0, 1])
    g.put("wEnemyMonStatus", 5)
    g.put("wEnemyMonActualCatchRate", 255)
    if safari:
        assert item == 8 and g.get("wBattleType") == 2
        g.put("wSafariCrystalCatchRate", 255)
        before = g.get("wNumSafariBalls")
    else:
        g.put("wBagItems", [item, 40, 255])
        g.tap("down")
        g.tap("a", 70)
        assert "BALL" in g.text()
    starts, stars, poses, loads = [], [], set(), []
    patterns = []
    shell_at_success = []
    expected_body = palette((31, 31, 31), (31, 31, 31), BODY[item], (3, 3, 3))
    expected_accent = palette((31, 31, 31), SHADE, HIGHLIGHT[item], ACCENT[item])

    def drawn(_):
        if g.get("wAnimationID") not in (193, 194, 196, 197, 198):
            return
        shell = [s for s in sprites(g) if s[2] in SHELL_TILES and s[0]]
        if not shell:
            return
        overlays = [s for s in sprites(g) if s[2] in ACCENT_TILES and s[0]]
        assert len(shell) == len(overlays) == 4
        if not patterns:
            patterns.append(ball_patterns(g))
        assert g.get("wCaptureBallKind") == KINDS[item]
        poses.add(tuple((s[2], s[3] & 0x60) for s in shell))
        if cgb:
            for group, colors in ((shell, expected_body), (overlays, expected_accent)):
                for slot in {s[3] & 7 for s in group}:
                    assert hardware_colors(g, 0xff6a, slot) == colors, (item, slot)

    def success(_):
        assert g.get("wPokeBallAnimData") == 0x43
        starts.append(g.gb.frame_count)
        shell_at_success.append(g.get("wShadowOAM", 32))

    def star_frame(_):
        frame = g.get("wCaptureStarsFrame")
        pieces = [s for s in sprites(g) if s[0] and s[2] in (0x7e, 0x7f)]
        assert len(pieces) == (3 if frame < 24 else 0), (item, frame, pieces)
        assert g.get("wShadowOAM", 32) == shell_at_success[0]
        if pieces:
            assert {s[3] for s in pieces} == ({7} if cgb else {0})
            if cgb:
                assert hardware_colors(g, 0xff6a, 7) == palette(
                    (31, 31, 31), (31, 25, 3), (25, 14, 0), (3, 3, 3))
            assert len({(s[0], s[1]) for s in pieces}) == 3
        stars.append((frame, pieces))

    hooks = {"DrawFrameBlock.afterDrawingTiles": drawn,
             "CaptureSuccessStars": success, "CaptureSuccessStars.wait": star_frame,
             "LoadCaptureBallTiles": lambda _: loads.append(True)}
    for name, callback in hooks.items():
        g.gb.hook_register(*SYMBOL[name], callback, None)
    try:
        g.gb.button("a", 2)
        for frame in range(1600):
            g.tick()
            if patterns:
                assert ball_patterns(g) == patterns[0], "ball art overwritten between stages"
            if "caught!" in g.text():
                break
            if frame % 32 == 31 and (not starts or g.get("wCaptureStarsFrame") == 30):
                g.gb.button("a", 2)
        else:
            raise AssertionError((item, g.text()))
        assert len(starts) == 1 and [f for f, _ in stars] == list(range(30)), stars
        assert len(loads) == 1
        assert len(poses) == 3, (item, poses)
        assert stars[0][1][0][0] > stars[23][1][0][0]
        assert stars[0][1][1][1] > stars[23][1][1][1]
        assert stars[0][1][2][1] < stars[23][1][2][1]
        assert not any(y for y, _, tile, _ in sprites(g) if tile in (0x7e, 0x7f))
        # The settled shell and accent remain intact during the catch message.
        g.tick(12)
        assert g.get("wShadowOAM", 32) == shell_at_success[0]
        if cgb:
            oam = sprites(g)[:8]
            left, top = oam[0][1] - 8, oam[0][0] - 16
            pixels = set(g.gb.screen.image.convert("RGB").crop((left, top, left+16, top+16)).get_flattened_data())
            expected = {(248, 248, 248), (24, 24, 24)}
            expected.update(tuple(n * 8 for n in color)
                            for color in (BODY[item], SHADE, HIGHLIGHT[item], ACCENT[item]))
            assert pixels == expected, (item, pixels, expected)
        if safari:
            assert g.get("wNumSafariBalls") == before - 1
    finally:
        for name in hooks:
            g.gb.hook_deregister(*SYMBOL[name])


def failure(g, outcome, trainer=False):
    """Inject only the outcome byte at dispatch; let all animation scripts run."""
    g.put("wBagItems", [3, 40, 255])
    g.tap("down")
    g.tap("a", 70)
    if trainer:
        g.put("wIsInBattle", 2)
    starts, finished, animations, loads, patterns = [], [], set(), [], []
    def dispatch(_):
        g.put("wPokeBallAnimData", outcome)
    def drawn(_):
        animations.add(g.get("wAnimationID"))
        if not patterns and any(s[0] and s[2] in SHELL_TILES for s in sprites(g)):
            patterns.append(ball_patterns(g))
    hooks = {"TossBallAnimation": dispatch,
             "CaptureSuccessStars": lambda _: starts.append(True),
             "MoveAnimation.animationFinished": lambda _: finished.append(True),
             "DrawFrameBlock.afterDrawingTiles": drawn,
             "LoadCaptureBallTiles": lambda _: loads.append(True)}
    for name, callback in hooks.items():
        g.gb.hook_register(*SYMBOL[name], callback, None)
    try:
        g.gb.button("a", 2)
        for frame in range(1200):
            g.tick()
            if patterns:
                assert ball_patterns(g) == patterns[0], "ball art overwritten before breakout/block"
            assert not any(y for y, _, tile, _ in sprites(g) if tile in (0x7e, 0x7f))
            if finished:
                break
            if frame % 32 == 31:
                g.gb.button("a", 2)
        else:
            raise AssertionError((outcome, trainer, g.text()))
        assert not starts
        assert len(loads) == 1
        assert (196 in animations) if trainer else (197 in animations)
        if outcome >= 0x61 and not trainer:
            assert 194 in animations and 195 in animations
        if outcome in (0x10, 0x20):
            assert 194 not in animations
    finally:
        for name in hooks:
            g.gb.hook_deregister(*SYMBOL[name])


if __name__ == "__main__":
    from test_battle_effect_colors import wild_battle
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    for cgb in (True, False):
        game = Game(args.rom, cgb, None)
        try:
            field = game.state()
            wild_battle(game)
            battle = game.state()
            for item in KINDS:
                for options in (1, 0x81):
                    game.restore(battle)
                    game.put("wOptions", options)
                    catch(game, cgb, item)
            for outcome in (0x10, 0x20, 0x61, 0x62, 0x63):
                game.restore(battle)
                failure(game, outcome)
            game.restore(battle)
            failure(game, 0x43, trainer=True)
            game.restore(field)
            warp(game, "SAFARI_ZONE_CENTER", 14, 15)
            game.put("wSafariSteps", [1, 250])
            game.put("wNumSafariBalls", 30)
            game.put("wCurEnemyLVL", 5)
            game.put("wCurOpponent", SPECIES["BULBASAUR"])
            game.until("BAIT")
            catch(game, cgb, 8, safari=True)
            print(("CGB" if cgb else "DMG"),
                  "five designs; animations on/off; three-star success; 0–3-shake failures; trainer block; Safari capture passed",
                  flush=True)
        finally:
            game.gb.stop(False)

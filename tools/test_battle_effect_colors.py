"""Check capture colors through the success text and exercise every move animation in PyBoy."""
import argparse
from pathlib import Path
from struct import iter_unpack

from test_field_colors import hardware_colors, rom_bytes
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


def catch(g, cgb):
    g.put("wEnemyMonHP", [0, 1])
    g.put("wEnemyMonStatus", 5)
    g.put("wEnemyMonActualCatchRate", 255)
    g.tap("down")
    g.tap("a", 70)
    assert "BALL" in g.text()
    g.gb.button("a", 2)
    phases = set()
    for frame in range(1400):
        g.tick()
        anim = g.get("wAnimationID")
        text = g.text()
        caught = "caught!" in text
        oam = bytes(g.mem[0xfe00:0xfea0])
        shell = [(x, y, attr & 7) for y, x, tile, attr in iter_unpack("4B", oam)
                 if 0 < x < 168 and 0 < y < 160 and tile in SHELL_TILES]
        if shell and anim in (193, 194):
            phases.add(anim)
            if cgb:
                for slot in {slot for _, _, slot in shell}:
                    assert hardware_colors(g, 0xff6a, slot) == BALL_COLORS, (anim, slot)
        if caught:
            g.tick(12)
            assert len(shell) == 4
            if cgb:
                left, top = min(x for x, _, _ in shell) - 8, min(y for _, y, _ in shell) - 16
                pixels = set(g.gb.screen.image.convert("RGB").crop((left, top, left + 16, top + 16)).getdata())
                assert pixels == {(224, 40, 40), (248, 248, 248), (24, 24, 24)}, pixels
            assert phases == {193, 194}, phases
            return
        if frame % 32 == 31:
            g.gb.button("a", 2)
    raise AssertionError(g.text())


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
            wild_battle(game)
            battle = game.state()
            catch(game, cgb)
            print("CGB" if cgb else "DMG", "successful Poké Ball throw, shake and catch passed", flush=True)
            if cgb:
                moves(game, battle)
        finally:
            game.gb.stop(False)

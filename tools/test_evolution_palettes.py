"""Check individual colors through item/battle evolutions and cancellation."""
import argparse
import json
from pathlib import Path

from test_field_colors import hardware_colors, remap, rom_bytes
from test_machines import return_to_field
from test_portrait_consistency import assert_image, expected_image, palette
from test_shinies import Game, SPECIES, SYMBOL, DEX, SHINY, ORDINARY, addr


CASES = (
    ("caterpie", "CATERPIE", "METAPOD", 6, False, False, False),
    ("shiny-caterpie", "CATERPIE", "METAPOD", 6, True, False, False),
    ("metapod", "METAPOD", "BUTTERFREE", 9, False, False, False),
    ("shiny-metapod", "METAPOD", "BUTTERFREE", 9, True, False, False),
    ("cancel-shiny-caterpie", "CATERPIE", "METAPOD", 6, True, True, False),
    ("battle-caterpie", "CATERPIE", "METAPOD", 6, False, False, True),
    ("battle-shiny-caterpie", "CATERPIE", "METAPOD", 6, True, False, True),
)


def expected_palette(species, shiny):
    base = addr("ShinyBattlePalettes")
    return base + 8 * (DEX.index(species) - (0 if shiny else 151))


def run(rom, cgb, case, output):
    name, old, new, level, shiny, cancel, battle = case
    name = ("cgb-" if cgb else "dmg-") + name
    g = Game(rom, cgb, None)
    hooks = []
    try:
        # Prepare only a disposable party/encounter. Subsequent evolution work
        # uses real experience awards or Rare Candy, menus and evolution code.
        dvs = SHINY if shiny else ORDINARY
        slot = 1 if battle else 6
        mon = f"wPartyMon{slot}"
        g.put(mon, SPECIES[old])
        g.mem[addr("wPartySpecies") + slot - 1] = SPECIES[old]
        g.put(mon + "Level", level)
        exp = (level + 1) ** 3 - 1 if battle else level ** 3
        g.put(mon + "Exp", exp.to_bytes(3, "big"))
        g.put(mon + "DVs", dvs)
        g.put(mon + "Moves", [33, 81, 0, 0])
        g.put(mon + "PP", [35, 40, 0, 0])
        if battle:
            g.put(mon + "Attack", [0, 150])
        g.put("wNumBagItems", 1)
        g.put("wBagItems", [0x28, 5, 255])
        g.tick(70)
        if battle:
            g.put("wCurEnemyLVL", 2)
            g.put("wCurOpponent", SPECIES["MAGIKARP"])
            g.until("FIGHT")
        else:
            g.start_item("ITEM")
            g.tap("a", 65)
            g.action("USE", 65)
            g.choose(slot - 1)

        phases = []
        checked = []
        canceled = False
        pictures, ready = [], []

        def phase(_):
            phases.append((g.gb.frame_count, g.gb.register_file.C,
                           g.get("wWholeScreenPaletteMonSpecies")))

        def cry(_):
            if len(phases) == 1 and len(pictures) == 2:
                ready.append(g.gb.frame_count)

        for label, callback in (("EvolutionSetWholeScreenPalette", phase),
                                ("Evolution_LoadPic", lambda _: pictures.append(True)),
                                ("PlayCry", cry)):
            g.gb.hook_register(*SYMBOL[label], callback, None)
            hooks.append(label)
        g.gb.button("a", 3)
        for frame in range(2400):
            if not phases and frame % 40 == 0:
                g.gb.button("a", 3)
            if cancel and len(phases) == 2 and frame % 16 == 0:
                g.gb.button("b", 3)
                canceled = True
            g.tick()
            if not phases:
                continue
            delay = 75 if len(phases) == 1 else 35
            if len(checked) < len(phases) and g.gb.frame_count - phases[-1][0] >= delay:
                index = len(phases) - 1
                # The old picture is displayed after both sprites finish
                # loading. Wait for its real cry and three VBlank transfers.
                if index == 0 and (not ready or g.gb.frame_count < ready[0] + 6):
                    continue
                _, mode, species = phases[-1]
                assert species == SPECIES[old if index < 2 or cancel else new]
                if cgb:
                    # The middle phase intentionally shows black silhouettes.
                    if index == 1:
                        expected = addr("GBCBasePalettes") + 30 * 8  # PAL_BLACK
                    else:
                        expected = expected_palette(old if index == 0 or cancel else new, shiny)
                    assert g.palette(0) == expected, (name, index, mode, hex(g.palette(0)), hex(expected))
                    colors = rom_bytes(g, "GBCBasePalettes", expected - addr("GBCBasePalettes"), 8)
                    assert hardware_colors(g, 0xff68, 0) == remap(colors, g.mem[0xff47])
                    if index != 1:
                        species_name = old if index == 0 or cancel else new
                        dex_index = DEX.index(species_name)
                        _, rgb = palette(g, dex_index, shiny)
                        portrait = g.gb.screen.image.convert("RGB").crop((56, 16, 112, 72))
                        path = output / f"{name}-phase-{index}.png"
                        assert_image(portrait, expected_image(dex_index, rgb, flipped=True),
                                     path, (name, index, "evolution portrait pixels"))
                g.gb.screen.image.save(output / f"{name}-phase-{index}.png")
                checked.append(dict(phase=index, species=species, mode=mode))
            if len(checked) == 3:
                break
        assert len(checked) == 3 and (not cancel or canceled), (name, phases, checked, g.text())
        for label in hooks:
            g.gb.hook_deregister(*SYMBOL[label])
        hooks.clear()
        g.tick(100)
        g.gb.screen.image.save(output / f"{name}-result.png")
        return_to_field(g)
        assert g.get(mon) == SPECIES[old if cancel else new], g.text()
        assert g.get(mon + "DVs", 2) == dvs
        g.party(slot - 1)
        g.action("STATS", 180)
        if cgb:
            assert g.palette(1) == expected_palette(old if cancel else new, shiny)
        print("PASS", name, "old species, silhouette, result, DVs and Stats", flush=True)
        return dict(case=name, phases=checked)
    finally:
        for label in hooks:
            g.gb.hook_deregister(*SYMBOL[label])
        g.gb.stop(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--case", choices=[case[0] for case in CASES])
    parser.add_argument("--cgb-only", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    # Old and new ROMs need their own matching symbols; portable overlays use
    # the native game's symbols, since they do not move its code or WRAM.
    symbols = args.rom.with_suffix(".sym")
    if symbols.exists():
        SYMBOL.clear()
        for line in symbols.read_text().splitlines():
            fields = line.split()
            if len(fields) == 2 and ":" in fields[0]:
                SYMBOL[fields[1]] = tuple(int(n, 16) for n in fields[0].split(":"))
    results = []
    for cgb in ((True,) if args.cgb_only else (True, False)):
        for case in CASES:
            if args.case is None or args.case == case[0]:
                results.append(run(args.rom, cgb, case, args.output))
    (args.output / "results.json").write_text(json.dumps(results, indent=2) + "\n")

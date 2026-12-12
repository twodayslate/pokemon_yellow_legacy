# Follower choices and connected-map performance

Open **POKéMON**, select any party member, then choose **FOLLOW**:

- **THIS MON** chooses that party member without changing your battle lead.
  If it faints, it stays selected but stops following until healed; another party member does not replace it.
- **AUTO** follows the first healthy party member.
- **NONE** hides the follower, including starter Pikachu.
- **CANCEL** or **B** leaves the choice unchanged.

The next normal game save keeps the choice. Existing saves retain their previous selection. No save conversion is necessary. Party HMs still find a compatible Pokémon when following is disabled.

![Follower choices in the party menu](screenshots/Follower_Options.png)
![Walking without a follower](screenshots/No_Follower.png)

## Boundary pauses

Previously, every connected-map crossing rebuilt the color attributes for all 2,048 tiles in both scrolling background maps. That work took about 12 emulated frames. Connections now refresh the palettes and reuse the attributes when their tile-color lookup page is unchanged. An inactive color map or a changed page still triggers the full rebuild. Doors, menus and battles keep their existing full scene restoration.

Measured from `CheckMapConnections.loadNewMap` to the next `OverworldLoopLessDelay`, using directional input and emulated CPU hooks in PyBoy 2.9.0:

| Crossing | CGB before | CGB after | DMG before / after |
| --- | ---: | ---: | ---: |
| Route 1 → Pallet Town | 13 frames | 2 frames | 1 / 1 |
| Route 1 → Viridian City | 14 frames | 2 frames | 2 / 2 |
| Route 8 → Lavender Town | 14 frames | 2 frames | 2 / 2 |
| Lavender Town → Route 8 | 14 frames | 2 frames | 2 / 2 |

This removes about 0.2 seconds from the tested CGB boundary pauses. These are emulated game frames, independent of host execution speed; physical Chromatic timing has not been measured for this release.

## Validation

The follower regression passes on the native and portable ROMs in CGB and DMG modes. It exercises all menu choices, both cancel paths, party swapping and removal, all five party HMs, healing, every visible frame across four boundary directions, and a normal Save followed by a fresh boot from SRAM. Selected shiny and automatic followers still work. Separate fallback checks confirm that inactive or changed color attributes receive a full rebuild.

The manual-follower fainting regression first failed on the previous release because the first healthy party member appeared instead. On the fixed native and portable builds, both CGB and DMG runs confirm that ordinary companions, Pikachu and the original starter remain selected and invisible at zero HP, including after a map change. Pokémon Center healing restores the same companion. A normal Save and fresh boot preserve the fainted selection; party reordering keeps it attached to the same Pokémon, including its shiny colors. AUTO still skips fainted party members. These tests use disposable saves and emulated game input; fainting is staged by setting the selected member's HP to zero.

The existing color audit passes on 227 maps across 25 tilesets, entry and exit in all 11 towns, healing effects, menu fades and all 151 Pokédex palettes. The shiny and field-feature suites also pass, including all 151 selected shiny follower palettes and ordinary/shiny Pikachu colors on each visible boundary frame.

Build with RGBDS 0.6.1, then run with PyBoy 2.9.0 and Pillow installed:

```sh
make yellow_portable
python3 tools/test_follower_options_and_connections.py pokeyellow_portable.gbc /tmp/follower-check
python3 tools/test_field_colors.py pokeyellow_portable.gbc
python3 tools/test_field_features.py pokeyellow_portable.gbc
python3 tools/test_machines.py pokeyellow_portable.gbc
python3 tools/test_shinies.py pokeyellow_portable.gbc
```

Tests use disposable saves. No physical cartridge was written or power-cycled for this change.

The SameBoy v1.0.3 suite also passes on both the portable and dedicated red-cart builds. Native SRAM saving, title/field Options saves, interrupted flash erase/payload/metadata/completion writes, corrupt-newest recovery, intentional deletion, generation wrap, PC box changes and transfers, trades, Hall of Fame, and save-preserving reinstall all pass on the simulated cartridge bus. This does not establish physical battery retention.

The [evolution color revision](evolution-colors.md) retains this behavior and adds an actual battle knockout and forced-switch regression.

## Current release hashes

| Artifact | SHA-256 |
| --- | --- |
| Native SRAM `pokeyellow.gbc` | `a0a2ee09d6f4eb2ca8150a6e71ca681ccfe5a2f3770246f4d5fdfed9c3af2fb1` |
| Portable `pokeyellow_portable.gbc` | `2e8bfe2880873432220bba694e771c6b460b440cf673a124f2bc71b8599266ee` |
| Dedicated red-cart build | `771f284c4fb6faf9cba08546a510cb7be09b90bfd6c704fafaba0530496f51b8` |
| BPS patch | `043d4f04f2294e4daadb4eb777439322ed8f1016af8004e3b9343da605b89caf` |

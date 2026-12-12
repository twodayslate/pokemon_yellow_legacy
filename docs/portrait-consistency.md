# Consistent Pokémon portraits

Evolution, Stats and several movies still loaded Yellow front artwork while using the palettes imported for Red Full Color's Gold/Silver portraits. This placed colors in the wrong parts of the drawing: ordinary Caterpie had 161 pink pixels instead of the matching portrait's 17. The Hall of Fame also used enlarged original back artwork with the imported palettes.

All **151 species** now use the existing Red Full Color portraits through these paths. Battles and the Pokédex already used that artwork. The shared front loader now agrees with them, and the Hall of Fame uses the battle back loader without its old non-battle exception. Walking and party icons retain their existing unique sprites.

## Before and after

[Open all 151 species in one full-resolution image](screenshots/All_Pokemon_Portrait_Fixes.png?raw=1) · [Download the searchable, self-contained viewer](screenshots/All_Pokemon_Portrait_Fixes.html?raw=1) · [Per-species audit results](portrait-audit-species.json)

Each card in the full chart shows front portraits above and Hall of Fame back portraits below, with **before on the left and after on the right**. All 151 front and all 151 Hall of Fame back portraits changed. Front panels are crops of actual Stats screenshots; back panels decode the tiles written to VRAM by the real Hall of Fame back loader on the emulated CPU. They are not full Hall of Fame scene screenshots. Colors use the ROM's raw 15-bit CGB values without display correction. The searchable viewer includes the full Stats screenshots.

![Six actual Stats screens before and after](screenshots/Pokemon_Portrait_Fixes_Examples.png)

The before ROM is native SHA-256 `dfe6d9bd5f28c1c532b9c27f1cd2b92718d873403d3e3b3208b80236c205ff4b`. The after captures use the native release listed below. Each ROM was booted separately with disposable SRAM and matching symbols. Save states were never shared across builds. The fixture keeps the nickname PEARL and test stats while changing the sixth party member's species and DVs; these are not personal Pokémon.

## Loader audit

| Screen/path | Result |
| --- | --- |
| Stats, including party and boxed Pokémon | Shared front loader uses imported artwork |
| Evolution, including cancellation | Same imported front, preserving individual shiny palettes |
| Trade portrait | Same imported front |
| Hall of Fame induction | Imported front and native-resolution imported back |
| League PC archive | Same imported front |
| Printer stats preview | Same imported front; printed output remains monochrome |
| Oak's introductory Pikachu | Same imported front |
| Credits | Same imported front; intentional silhouette palette retained |
| Battle, Pokédex and classic title rotation | Existing imported loaders retained |
| Ghost and museum fossils | Separate legacy special-picture loaders retained |

The ROM0 trampoline was appended in unused space so existing boot/save hooks stay at their original addresses. No save layout, DVs, shiny odds, species palette data or existing portrait assets changed. The shared loader remains responsible for alignment and horizontal flipping; imported pictures supply their own native dimensions.

## Verification

- All 151 ordinary and all 151 shiny Stats screens on the native ROM in PyBoy CGB mode: exact rendered portrait pixels, palette pointers, hardware color RAM and loaded 2bpp tiles match the imported assets and palettes.
- All 151 ordinary Stats portraits on the portable ROM in DMG mode: exact loaded artwork and flipping verified.
- For all 151 species, back tiles match the imported assets in both battle and non-battle contexts, on CGB and DMG. The contexts produce identical tiles.
- Native Hall of Fame, League PC, trade and printer-preview routines each pass for Caterpie, Pikachu and Mew; the credits caller passes too. These are emulated CPU/render checks, not a physical link trade or printer test.
- Portable evolution checks pass for ordinary/shiny Caterpie → Metapod, Metapod → Butterfree, canceled shiny evolution, and ordinary/shiny evolution following an actual battle experience award, in CGB and DMG modes. Colored phases now assert actual portrait pixels as well as palette RAM and unchanged DVs. The new Caterpie image assertion fails on the previous ROM, reproducing the original bug.
- Existing shiny, catching/save/cold-Continue, Leaf battle/Hall-of-Fame, and Ghost Marowak reveal regressions pass on the portable build.
- Both cartridge outputs pass the full SameBoy v1.0.3 save simulation: normal saving, cold restore, interrupted writes, corrupt newest record, deletion, PC transfers, the post-trade save call, Hall of Fame and a journal-preserving simulated reinstall. Both pass offline installer checks. No physical cartridge was written and no personal save was modified.

```sh
make RGBDS=/path/to/rgbds-0.6.1/ yellow_portable
python3 tools/test_portrait_consistency.py pokeyellow.gbc /tmp/portraits-cgb
python3 tools/test_portrait_consistency.py pokeyellow_portable.gbc /tmp/portraits-dmg --dmg
python3 tools/test_portrait_consistency.py pokeyellow_portable.gbc /tmp/portrait-scenes --scenes-only
python3 tools/test_evolution_palettes.py pokeyellow_portable.gbc /tmp/evolution
```

To regenerate the comparison, preserve the previous native ROM and its `.sym` file together, then run:

```sh
python3 tools/test_portrait_consistency.py /path/to/before.gbc /tmp/portrait-comparison/before --baseline
python3 tools/test_portrait_consistency.py pokeyellow.gbc /tmp/portrait-comparison/after --compare /tmp/portrait-comparison/before
```

The scripts need PyBoy 2.9 and Pillow. [Cartridge build and save simulation commands](../tools/cartridge_save/PORTABLE.md#build-and-test)

## Release hashes

| Artifact | SHA-256 |
| --- | --- |
| Native SRAM | `a0a2ee09d6f4eb2ca8150a6e71ca681ccfe5a2f3770246f4d5fdfed9c3af2fb1` |
| Portable | `2e8bfe2880873432220bba694e771c6b460b440cf673a124f2bc71b8599266ee` |
| Dedicated red-cart | `771f284c4fb6faf9cba08546a510cb7be09b90bfd6c704fafaba0530496f51b8` |
| BPS patch | `043d4f04f2294e4daadb4eb777439322ed8f1016af8004e3b9343da605b89caf` |

Applying the BPS to the unchanged Yellow Legacy v1.0.10 input reproduces the portable ROM byte for byte. The original input SHA-256 remains `ef8908fe2650f671160c89cebf4e361aa79a81ddca63e23eb9cd3132adb5c893`.

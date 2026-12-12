# Evolution colors and fainted followers

Evolution previously chose a palette by species alone. A shiny Caterpie therefore turned ordinary green for the evolution scene, and its shiny Metapod result appeared green too. The scene now uses the evolving individual's DVs for both species. Canceling evolution restores that same individual's original palette. The black silhouettes in the middle of the animation remain intentional.

The initial palette-only check missed a separate artwork mismatch: ordinary Caterpie and other Pokémon still used Yellow drawings during evolution and on Stats with palettes intended for the imported Red Full Color portraits. The [all-species portrait fix](portrait-consistency.md) now corrects the shared loader and verifies actual portrait pixels, including ordinary and shiny evolution. It does not change DVs or shiny odds. The historical image below illustrates the earlier shiny-palette fix.

![Actual emulator frames before and after the shiny evolution fix](screenshots/Shiny_Evolution_Before_After.png)

A manually selected follower stays selected when it faints and remains invisible until healed. AUTO alone chooses another healthy party member. The previous source release already included this fix, but the last recorded physical cartridge installation used an earlier ROM. This release retains it and adds a regression for an actual enemy knockout followed by a forced battle switch.

## Verification

Tests use disposable saves and the built ROM in PyBoy 2.9.0. Native and portable builds pass the ordinary/shiny Caterpie → Metapod and Metapod → Butterfree item-evolution checks, plus canceled shiny Caterpie evolution, in both CGB and DMG modes. The portable build also passes ordinary and shiny Caterpie evolution after a real battle and experience award in both modes. The checks inspect the old-species palette, the black silhouette phase, the result, unchanged DVs, and the subsequent Stats screen. CGB checks compare both palette pointers and actual hardware color RAM. The new shiny Caterpie regression fails on the previous ROM at the first colored phase.

The follower suite passes on both builds in CGB and DMG modes. It covers an actual enemy attack knocking out the selected lead, forced switching, returning to the field with no follower, and the existing manual-selection, starter Pikachu, healing, reordering, AUTO and save/reload cases. The shiny suite also passes, including item evolution of shiny Eevee, all 151 shiny follower palettes, catching a shiny, and in-game Save followed by a fresh Continue.

```sh
make RGBDS=/path/to/rgbds-0.6.1/ yellow_portable
python3 tools/test_evolution_palettes.py pokeyellow_portable.gbc /tmp/evolution-check
python3 tools/test_follower_options_and_connections.py pokeyellow_portable.gbc /tmp/follower-check
python3 tools/test_shinies.py pokeyellow_portable.gbc
```

These are emulator checks. No physical cartridge was written, and no personal save was modified.

## Release hashes

| Artifact | SHA-256 |
| --- | --- |
| Native SRAM | `a0a2ee09d6f4eb2ca8150a6e71ca681ccfe5a2f3770246f4d5fdfed9c3af2fb1` |
| Portable | `2e8bfe2880873432220bba694e771c6b460b440cf673a124f2bc71b8599266ee` |
| Dedicated red-cart | `771f284c4fb6faf9cba08546a510cb7be09b90bfd6c704fafaba0530496f51b8` |
| BPS patch | `043d4f04f2294e4daadb4eb777439322ed8f1016af8004e3b9343da605b89caf` |

Applying the BPS to Yellow Legacy v1.0.10 reproduces the portable ROM byte for byte. Both cartridge outputs pass the installer's offline checks.

The full SameBoy v1.0.3 save suite passes for both outputs, including interrupted writes, corrupt-newest recovery, deletion, PC transfers, the post-trade save call, Hall of Fame, and save-preserving simulated reinstall. [Save test results](../tools/cartridge_save/TEST_RESULTS.md)

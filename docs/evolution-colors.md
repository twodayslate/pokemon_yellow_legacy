# Evolution colors and fainted followers

Evolution previously chose a palette by species alone. A shiny Caterpie therefore turned ordinary green for the evolution scene, and its shiny Metapod result appeared green too. The scene now uses the evolving individual's DVs for both species. Canceling evolution restores that same individual's original palette. The black silhouettes in the middle of the animation remain intentional.

Ordinary Caterpie uses the expected green/pink palette values, and its ordinary Metapod result remains green. A follow-up [ordinary Caterpie artwork comparison](normal-caterpie-comparison.md) found a separate issue missed in the palette-only check: evolution and Stats still use Yellow's original drawing with the palette intended for the imported Red Full Color drawing, putting too much pink on its face and body. The shiny fix does not correct that artwork mismatch. It applies to other shiny evolutions through the shared animation, without changing DVs or shiny odds. Trading and Hall of Fame portraits retain their existing species-palette behavior.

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
| Native SRAM | `dfe6d9bd5f28c1c532b9c27f1cd2b92718d873403d3e3b3208b80236c205ff4b` |
| Portable | `5185a611a23046c35afe13a0f43a4012c5a2e5acf8b23fcbb85a75a0ff091809` |
| Dedicated red-cart | `b9c49bf251278eac3bebfcd481630d53f414ffcce77354d754780325c60ac68f` |
| BPS patch | `9f07fab6a4ad810f0180408663d142134ad8eb9cb3edba343d50c293c3315258` |

Applying the BPS to Yellow Legacy v1.0.10 reproduces the portable ROM byte for byte. Both cartridge outputs pass the installer's offline checks.

The full SameBoy v1.0.3 save suite passes for both outputs, including interrupted writes, corrupt-newest recovery, deletion, PC transfers, the post-trade save call, Hall of Fame, and save-preserving simulated reinstall. [Save test results](../tools/cartridge_save/TEST_RESULTS.md)

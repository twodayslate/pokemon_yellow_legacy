# Color audit

The December 5, 2026 build fixes a visible roof color change during doorway fades. In Cerulean City, the Pokémon Center roof turned green just before the screen went dark. The game had already selected the indoor destination while the outdoor tiles were still on screen. Fades now use the palette of the scene being displayed.

At full blackout, NPCs and the player also left silhouettes because different palettes had different darkest shades. The field renderer now gives every background and sprite palette the same black or white at the corresponding fade endpoint.

The north side of the Route 6 gate now uses Saffron’s yellow roof. The Vermilion side retains its red roof. Celadon Department Store now uses blue beyond the rooftop railing and yellow for the first-floor benches. These map-specific assignments match the Full Color reference for the corresponding tiles.

![Emulator screenshots comparing the previous and fixed ROMs](screenshots/Field_Color_Audit.png)

## Pikachu at the Pokémon Center

In Viridian City, the starter Pikachu turned green for 68 frames while jumping onto the counter. The trainer turned yellow at the same time. The healing script swaps their sprite records to animate the jump. The renderer now identifies the follower by the tiles it draws, so both characters keep their colors throughout the swap.

![Same frame in the Viridian Pokémon Center before and after the fix](screenshots/Pikachu_Healing_Colors.png)

PyBoy checked the colors of both sprites on every visible frame, from speaking to the nurse until control returned. An ordinary lead Pikachu in Viridian and a shiny Pikachu selected from party slot six in Saffron both recovered full HP and kept their walking colors.

## Coverage

| Check | Result |
| --- | --- |
| Map backgrounds | PyBoy loaded one view on each of the 227 named maps with nonzero dimensions, covering all 25 tilesets. Visible tile attributes and all eight hardware background palettes matched the selected map. |
| Doorways | Directional input took the player into a building and back outside in each of the 11 towns. Both intermediate roof fade steps retained the town’s colors. All eight background and eight sprite palettes reached black. |
| Menus | The transition from the field to the party reached white across all background and sprite palettes. The Start menu window, the underlying Viridian City map and the map after closing the menu matched their tile color assignments. |
| Pokémon | All 151 Pokédex DATA screens used their species palettes. The shiny suite checked all 151 shiny follower palettes, ordinary and shiny party icons, stats screens, and selected battle encounters on CGB. The field and shiny suites also passed in monochrome Game Boy mode. |
| Titles | All 16 rotating portraits on each classic title matched the corresponding Red or Blue Full Color reference. The sampled Yellow title frame matched the previous release pixel for pixel. |

The map sweep checks the renderer against the authored palettes. Scripted scenes and animations were sampled through the doorway, menu and battle tests. All checks used emulation, with physical Chromatic verification pending.

## Reproduce

Build with RGBDS 0.6.1 and run these commands from the repository root with PyBoy installed. The tests use a disposable save fixture.

```sh
make yellow_portable
python3 tools/test_field_colors.py pokeyellow_portable.gbc
python3 tools/test_field_features.py pokeyellow_portable.gbc
python3 tools/test_shinies.py pokeyellow_portable.gbc
```

The classic-title comparison additionally requires the built Red and Blue Full Color ROMs and their matching symbol files in the reference checkout.

```sh
python3 tools/compare_title_portraits.py pokeyellow_portable.gbc pokeyellow.sym /path/to/full-color-checkout
```

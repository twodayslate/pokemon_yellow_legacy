# Ordinary Caterpie: artwork and color placement

Before the [all-species portrait fix](portrait-consistency.md), ordinary Caterpie shown during evolution had an artwork/palette mismatch. It loaded Yellow's original front drawing through `Evolution_LoadPic` → `LoadFlippedFrontSpriteByMonIndex` → `LoadMonFrontSprite`. The palette is the one imported for Red Full Color's Gold/Silver drawing. The Yellow drawing uses the palette's pink slot extensively for its face and body, which makes it look too pink.

Stats used that same legacy front-picture loader. Battles and the Pokédex already used the separate imported Red portrait loader and have the matching artwork.

![Ordinary Caterpie in evolution, battle, Red Full Color and Crystal](screenshots/Normal_Caterpie_Comparison.png)

The first two panels are actual crops from the previous portable ROM in PyBoy CGB mode. The reference panels are previews rendered from the pinned source artwork and normal palettes; they are not screenshots from those games. All four use the same raw 15-bit Game Boy Color conversion, without display color correction. None is shiny.

## Reference checks

- Our imported battle front is pixel-for-pixel identical to [Red Full Color's Gold/Silver Caterpie front](https://github.com/dannye/pokered-gbc/blob/c1a3b6c5a7591472241036d0cf09c3817f841f93/gfx/pokemon/gsfront/caterpie.png). Its `GEN_2_GRAPHICS` build option is enabled.
- [Crystal's first Caterpie animation frame](https://github.com/pret/pokecrystal/blob/96e5274b540c3b7f82be6622c18b6c419ea81f72/gfx/pokemon/caterpie/front.png) is also pixel-for-pixel identical after the same GBC color conversion. Later animated frames differ.
- The normal palette is the same in all three: white, green `(12,22,6)`, pink `(31,9,15)`, and black, expressed in 5-bit RGB.
- The actual ordinary evolution frame matches Yellow's original drawing, including its horizontal flip. It has **161 pink pixels**. Our actual ordinary battle front has **17 pink pixels** and matches the imported Red drawing, including its colors.
- Battle DVs were `BB AA`, which are non-shiny. The evolution test also used those ordinary DVs.

The fix now uses the already-matching imported front artwork on evolution and Stats screens for all 151 species. Changing the shared species palette would also alter the battle/Pokédex sprite, whose color placement already matches the references.

This comparison used portable SHA-256 `5185a611a23046c35afe13a0f43a4012c5a2e5acf8b23fcbb85a75a0ff091809`. It does not change the ROM, any save, or a physical cartridge.

# Capture success effect review

**Choice C is now implemented, together with distinct GBC ball designs. [See the finished artwork, recordings and test results](capture-balls.md).**

The three earlier proposed finishes below run in an isolated preview build of commit `02a05b8`. They are actual PyBoy 2.9.0 emulator captures with a magnified crop above the complete native screen. This page preserves the original selection review.

![Current finish and three proposed GBC effects](screenshots/Capture_Success_Options/Capture_Success_Options.gif)

| Choice | Finish after the final shake | Larger preview |
| --- | --- | --- |
| A | Brief red/white shimmer on the closed ball | [A](screenshots/Capture_Success_Options/Option_1.gif) |
| B | One yellow sparkle above the ball | [B](screenshots/Capture_Success_Options/Option_2.gif) |
| C | Three yellow stars rising away from the ball | [C](screenshots/Capture_Success_Options/Option_3.gif) |

The candidates each use a short existing chime; GIFs contain no audio. B and C are original effects drawn with native 8×8 sprite tiles. They are not ports of a retail game's success animation. The display code runs only after a successful capture in this review build, using a disposable save. The preview harness selects each effect immediately before it runs; no storage-selection or effect-selection menu is added to the game.

## What the reference versions do

Yellow's successful toss ends with its third shake and the catch confirmation. Crystal's ordinary successful throw has a bounce, three wobbles and a closed-ball finish. Its extra Master Ball sparkles occur while absorbing the Pokémon, before the wobbles. FireRed's capture callback waits before playing the caught music; it does not emit an ordinary success starburst. A post-catch sparkle would therefore be an addition to those versions' ordinary finish.

![Our current finish beside the unmodified Crystal ROM](screenshots/Capture_Success_Options/Yellow_vs_Crystal_Capture.gif)

The Crystal clip is from the matching English retail rebuild, SHA-1 `f4cd194bdee0d04ca4eac29e09b8e4e9d818c133`, source commit `96e5274b540c3b7f82be6622c18b6c419ea81f72`. The capture was triggered through the Pack with a disposable scene, a sleeping 1 HP Rattata, and a Poké Ball. The comparison aligns the last wobble and success branch. It does not change the reference ROM's animation or palettes.

Sources: [Yellow capture sequence](https://github.com/pret/pokeyellow/blob/master/engine/battle/animations.asm#L2731), [Crystal ball animation](https://github.com/pret/pokecrystal/blob/96e5274b540c3b7f82be6622c18b6c419ea81f72/data/moves/animations.asm#L304), [FireRed capture callback and ball tables](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/pokeball.c).

## Ball designs

Before the ball-art update, our Poké Ball, Great Ball, Ultra Ball and Master Ball used a shared closed-shell design and the same red/white colors after landing. Their throw arcs varied; Ultra and Master Balls exchanged the red and white shades on alternate flight frames. The screenshots below document that earlier behavior.

![Our actual settled sprites and FireRed's source artwork](screenshots/Capture_Success_Options/Ball_Artwork_Comparison.png)

The upper row contains the 16×16 settled shell cropped from four separate emulator captures. The lower row contains FireRed's original closed-ball artwork with its original indexed palettes, enlarged without interpolation. The FireRed row is source artwork, not footage of a GBC port. Its blue Great Ball, black/yellow Ultra Ball and purple Master Ball would need their own art and palettes in our game.

[Watch our four current throws](screenshots/Capture_Success_Options/Our_Four_Ball_Throws.gif). FireRed artwork: [Poké](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/poke.png), [Great](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/great.png), [Ultra](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/ultra.png), [Master](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/master.png).

At the time of this selection review, the portable ROM and Downloads copy had SHA-256 `3007de979209fea6b358aae59970be225414a74d62c8100c7a9fd7f0c43b5b28`. [Current release hashes](capture-balls.md#validation). No physical cartridge or user save was written for this review.

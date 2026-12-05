PrepareOAMData::
; Determine OAM data for currently visible
; sprites and write it to wShadowOAM.
; Yellow code has been changed to use registers more efficiently
; as well as tweaking the code to show gbc palettes

	ld a, [wUpdateSpritesEnabled]
	dec a
	jr z, .updateEnabled

	cp -1
	ret nz
	ld [wUpdateSpritesEnabled], a
	jp HideSprites

.updateEnabled
	xor a
	ldh [hOAMBufferOffset], a

.spriteLoop
	ldh [hSpriteOffset2], a

	ld e, a
	ld d, HIGH(wSpriteStateData1)

	ld a, [de] ; [x#SPRITESTATEDATA1_PICTUREID]
	and a
	jp z, .nextSprite

	inc e
	inc e
	ld a, [de] ; [x#SPRITESTATEDATA1_IMAGEINDEX]
	ld [wSavedSpriteImageIndex], a
	cp $ff ; off-screen (don't draw)
	jr nz, .visible

	call GetSpriteScreenXY
	jp .nextSprite

.visible
	cp $a0 ; is the sprite unchanging like an item ball or boulder?
	jr c, .usefacing

; unchanging
	ld a, $0
	jr .next

.usefacing
	and $f

.next
; read the entry from the table
	ld c, a
	ld b, 0
	ld hl, SpriteFacingAndAnimationTable
	add hl, bc
	add hl, bc
	ld a, [hli]
	ld h, [hl]
	ld l, a
; get sprite priority
	push de
	inc d
	ld a, e
	add $5
	ld e, a
	ld a, [de] ; [x#SPRITESTATEDATA2_GRASSPRIORITY]
	and $80
	ld b, a
	ldh a, [hFieldOBJColorsActive]
	and a
	jr z, .legacyPriority
	; Scripted Pikachu movements swap the player and follower records.
	; Image indices $10-$1f still draw the reserved follower tile sheet.
	ld a, [wSavedSpriteImageIndex]
	and $f0
	cp $10
	jr nz, .pictureColor
	ld a, [wFollowerPaletteSlot]
	and a
	jr nz, .combineColor
	ld a, 6
	jr .combineColor
.pictureColor
	ldh a, [hSpriteOffset2]
	ld e, a
	ld d, HIGH(wSpriteStateData1)
	ld a, [de]
	push hl
	ld e, a
	ld d, 0
	ld hl, FieldSpritePalettes
	add hl, de
	ld a, [hl]
	pop hl
.combineColor
	or b
	jr .cachePriority
.legacyPriority
	ld a, b
.cachePriority
	ldh [hSpritePriority], a
	pop de


	call GetSpriteScreenXY

	ldh a, [hOAMBufferOffset]
	add [hl]
	cp $a0
	jr z, .hidden
	jr nc, .asm_4a41
.hidden
	call Func_4a7b
	ld [wSavedSpriteImageIndex], a
	ldh a, [hOAMBufferOffset]

	ld e, a
	ld d, HIGH(wShadowOAM)

.tileLoop
	ld a, [hli]
	ld c, a
.loop
	ldh a, [hSpriteScreenY]   ; temp for sprite Y position
	add $10                  ; Y=16 is top of screen (Y=0 is invisible)
	add [hl]                 ; add Y offset from table
	ld [de], a               ; write new sprite OAM Y position
	inc hl
	inc e
	ldh a, [hSpriteScreenX]   ; temp for sprite X position
	add $8                   ; X=8 is left of screen (X=0 is invisible)
	add [hl]                 ; add X offset from table
	ld [de], a
	inc hl
	inc e
	ld a, [wSavedSpriteImageIndex]
	add [hl]
	cp $80
	jr c, .asm_4a1c
	ld b, a
	ldh a, [hPikachuSpriteVRAMOffset]
	add b
.asm_4a1c
	ld [de], a ; tile id
	inc hl
	inc e
	ld a, [hl]
	bit 1, a ; is the tile allowed to set the sprite priority bit?
	jr z, .skipPriority
	ldh a, [hSpritePriority]
	or [hl]
.skipPriority
	and $f0
	ld b, a
	ldh a, [hFieldOBJColorsActive]
	and a
	ld a, b
	jr z, .normalPalette
	ldh a, [hSpritePriority]
	and 7
	or b
	jr .spriteusesOBP0
.normalPalette
	bit OAM_OBP_NUM, a
	jr z, .spriteusesOBP0
	or OAM_HIGH_PALS
.spriteusesOBP0
	ld [de], a
	inc hl
	inc e
	dec c
	jr nz, .loop

	ld a, e
	ldh [hOAMBufferOffset], a
.nextSprite
	ldh a, [hSpriteOffset2]
	add $10
	cp LOW($100)
	jp nz, .spriteLoop

	; Clear unused OAM.
.asm_4a41
	ld a, [wd736]
	bit 6, a ; jumping down ledge or fishing animation?
	ld c, $a0
	jr z, .clear

; Don't clear the last 4 entries because they are used for the shadow in the
; jumping down ledge animation and the rod in the fishing animation.
	ld c, $90

.clear
	ldh a, [hOAMBufferOffset]
	cp c
	ret nc
	ld l, a
	ld h, HIGH(wShadowOAM)
	ld a, c
	ld de, $4 ; entry size
	ld b, $a0
.clearLoop
	ld [hl], b
	add hl, de
	cp l
	jr nz, .clearLoop
	ret

GetSpriteScreenXY:
	inc e
	inc e
	ld a, [de] ; [x#SPRITESTATEDATA1_YPIXELS]
	ldh [hSpriteScreenY], a
	inc e
	inc e
	ld a, [de] ; [x#SPRITESTATEDATA1_XPIXELS]
	ldh [hSpriteScreenX], a
	ld a, 4
	add e
	ld e, a
	ldh a, [hSpriteScreenY]
	add 4
	and $f0
	ld [de], a ; [x#SPRITESTATEDATA1_YADJUSTED]
	inc e
	ldh a, [hSpriteScreenX]
	and $f0
	ld [de], a  ; [x#SPRITESTATEDATA1_XADJUSTED]
	ret

Func_4a7b:
	push bc
	ld a, [wSavedSpriteImageIndex]
	swap a                   ; high nybble determines sprite used (0 is always player sprite, next are some npcs)
	and $f

	; Sprites $a and $b have one face (and therefore 4 tiles instead of 12).
	; As a result, sprite $b's tile offset is less than normal.
	cp $b
	jr nz, .notFourTileSprite
	ld a, $a * 12 + 4 ; $7c
	jr .done

.notFourTileSprite
	; a *= 12
	add a
	add a
	ld c, a
	add a
	add c
.done
	pop bc
	ret

INCLUDE "engine/gfx/oam_dma.asm"

_IsTilePassable::
	ld hl, wTilesetCollisionPtr ; pointer to list of passable tiles
	ld a, [hli]
	ld h, [hl]
	ld l, a ; hl now points to passable tiles
.loop
	ld a, [hli]
	cp $ff
	jr z, .tileNotPassable
	cp c
	jr nz, .loop
	xor a
	ret
.tileNotPassable
	scf
	ret

INCLUDE "data/tilesets/collision_tile_ids.asm"

; Allocate one of the CGB's eight OBJ palettes to the follower. Include
; hidden NPCs so revealing a scripted sprite cannot change its colors.
SelectFollowerPaletteSlot::
	ld b, 1 ; slot zero is used by the player and field effects
	ld c, 14
	ld de, wSprite01StateData1PictureID
.scan
	ld a, [de]
	and a
	jr z, .next
	ld hl, FieldSpritePalettes
	add l
	ld l, a
	jr nc, .picture
	inc h
.picture
	ld a, [hl]
	ld hl, .masks
	add l
	ld l, a
	jr nc, .mask
	inc h
.mask
	ld a, [hl]
	or b
	ld b, a
.next
	ld a, e
	add $10
	ld e, a
	dec c
	jr nz, .scan
	ld c, 8
.find
	dec c
	rlc b
	jr nc, .use
	ld a, c
	and a
	jr nz, .find
.use
	ld hl, wFollowerPaletteSlot
	ld a, c
	cp [hl]
	ret z
	; On a visible map connection OAM can immediately use the new slot.
	; Give it the follower's colors before publishing its number.
	ldh a, [hFieldOBJColorsActive]
	and a
	jr z, .setSlot
	push bc
	farcall PrimeFollowerPalette
	pop bc
.setSlot
	ld a, c
	ld hl, wFollowerPaletteSlot
	ld [hl], a
	ldh a, [rOBP0]
	cpl
	ld [wLastOBP0], a
	ret
.masks
	db 1, 2, 4, 8, 16, 32, 64, 128

FieldSpritePalettes:
	table_width 1, FieldSpritePalettes
	db 3 ; NONE
	db 0 ; RED
	db 1 ; BLUE
	db 5 ; OAK
	db 2 ; YOUNGSTER
	db 3 ; MONSTER
	db 0 ; COOLTRAINER_F
	db 1 ; COOLTRAINER_M
	db 7 ; LITTLE_GIRL
	db 3 ; BIRD
	db 3 ; MIDDLE_AGED_MAN
	db 3 ; GAMBLER
	db 3 ; SUPER_NERD
	db 0 ; GIRL
	db 3 ; HIKER
	db 0 ; BEAUTY
	db 5 ; GENTLEMAN
	db 7 ; DAISY
	db 1 ; BIKER
	db 1 ; SAILOR
	db 5 ; COOK
	db 3 ; BIKE_SHOP_CLERK
	db 3 ; MR_FUJI
	db 3 ; GIOVANNI
	db 0 ; ROCKET
	db 4 ; CHANNELER
	db 3 ; WAITER
	db 3 ; SILPH_WORKER_F
	db 3 ; MIDDLE_AGED_WOMAN
	db 3 ; BRUNETTE_GIRL
	db 0 ; LANCE
	db 3 ; UNUSED_RED_1
	db 5 ; SCIENTIST
	db 3 ; ROCKER
	db 1 ; SWIMMER
	db 2 ; SAFARI_ZONE_WORKER
	db 3 ; GYM_GUIDE
	db 3 ; GRAMPS
	db 3 ; CLERK
	db 3 ; FISHING_GURU
	db 5 ; GRANNY
	db 0 ; NURSE
	db 3 ; LINK_RECEPTIONIST
	db 5 ; SILPH_PRESIDENT
	db 3 ; SILPH_WORKER_M
	db 5 ; WARDEN
	db 3 ; CAPTAIN
	db 1 ; FISHER
	db 4 ; KOGA
	db 1 ; GUARD
	db 3 ; UNUSED_RED_2
	db 7 ; MOM
	db 5 ; BALDING_GUY
	db 3 ; LITTLE_BOY
	db 3 ; UNUSED_RED_3
	db 3 ; GAMEBOY_KID
	db 7 ; FAIRY
	db 4 ; AGATHA
	db 3 ; BRUNO
	db 3 ; LORELEI
	db 5 ; SEEL
	db 6 ; PIKACHU
	db 1 ; OFFICER_JENNY
	db 6 ; SANDSHREW
	db 2 ; ODDISH
	db 2 ; BULBASAUR
	db 7 ; JIGGLYPUFF
	db 7 ; CLEFAIRY
	db 7 ; CHANSEY
	db 0 ; JESSIE
	db 1 ; JAMES
	db 3 ; BROCK
	db 3 ; MISTY
	db 2 ; SURGE
	db 2 ; ERIKA
	db 4 ; SABRINA
	db 3 ; BLAINE
	db 4 ; JANINE
	db 1 ; ARTICUNO
	db 0 ; MOLTRES
	db 6 ; ZAPDOS
	db 3 ; MRMIME
	db 4 ; MEWTWO
	db 7 ; MEW
	db 1 ; KRIS
	db 3 ; KABUTO
	db 1 ; LAPRAS
	db 1 ; POLIWRATH
	db 6 ; MEOWTH
	db 3 ; CUBONE
	db 6 ; PSYDUCK
	db 4 ; NIDORANM
	db 4 ; NIDORINO
	db 4 ; NIDORANF
	db 5 ; MACHOP
	db 5 ; MACHOKE
	db 3 ; PIDGEY
	db 3 ; PIDGEOT
	db 3 ; SPEAROW
	db 3 ; FEAROW
	db 5 ; SEEL2
	db 3 ; KANGASKHAN
	db 7 ; SLOWPOKE
	db 3 ; DODUO
	db 1 ; VAPOREON
	db 0 ; POKE_BALL
	db 3 ; FOSSIL
	db 5 ; BOULDER
	db 5 ; PAPER
	db 3 ; POKEDEX
	db 5 ; CLIPBOARD
	db 5 ; SNORLAX
	db 3 ; UNUSED_OLD_AMBER
	db 3 ; OLD_AMBER
	db 3 ; UNUSED_GAMBLER_ASLEEP_1
	db 3 ; UNUSED_GAMBLER_ASLEEP_2
	db 3 ; GAMBLER_ASLEEP
	db 6 ; JOLTEON
	db 0 ; FLAREON
	db 7 ; WIGGLYTUFF
	assert_table_length NUM_SPRITES + 1

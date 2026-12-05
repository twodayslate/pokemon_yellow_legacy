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
	jr z, .combineColor ; player art always uses slot zero, even during a swap
	cp $10
	ld a, FIELD_FOLLOWER_SLOT
	jr z, .combineColor
	ldh a, [hSpriteOffset2]
	add LOW(wSpritePlayerStateData2FieldSlot)
	ld e, a
	ld d, HIGH(wSpriteStateData2)
	ld a, [de]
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

BuildFieldSpritePalettes::
	; Keep the player's red and the follower's species palette in fixed slots.
	; Claim the clothing colors used on this map before placing its Pokémon and
	; props in the remaining slots. Include hidden objects for later scripts.
	ld hl, wSprite01StateData2FieldPaletteID
	ld de, SPRITESTATEDATA2_LENGTH
	xor a
	ld [hl], a
	add hl, de
	dec a
	ld b, FIELD_FOLLOWER_SLOT - 1
.clear
	ld [hl], a
	add hl, de
	dec b
	jr nz, .clear
	ld [hl], FIELD_MON_YELLOW
	ld de, wSprite01StateData1PictureID
	ld c, 1
.scan
	ld a, [de]
	and a
	jr z, .cache
	ld hl, FieldSpritePalettes
	add l
	ld l, a
	jr nc, .lookup
	inc h
.lookup
	ld a, [hl]
	cp FIELD_VARY
	call z, .clothing
	cp FIELD_MON_RED
	jr nc, .cache
	ld b, a
	swap a
	add LOW(wSprite01StateData2FieldPaletteID)
	ld l, a
	ld h, HIGH(wSpriteStateData2)
	ld [hl], b
	ld a, b
.cache
	ld b, a
	ld a, e
	add LOW(wSpritePlayerStateData2FieldSlot)
	ld l, a
	ld h, HIGH(wSpriteStateData2)
	ld [hl], b
	ld a, e
	add $10
	ld e, a
	inc c
	ld a, c
	cp NUM_SPRITESTATEDATA_STRUCTS - 1
	jr nz, .scan

	ld de, wSprite01StateData2FieldSlot
	ld b, NUM_SPRITESTATEDATA_STRUCTS - 2
.assign
	ld a, [de]
	cp FIELD_MON_RED
	jr c, .next
	ld c, a
	ld hl, wSprite07StateData2FieldPaletteID
	ld a, FIELD_FOLLOWER_SLOT - 1
.find
	; Search from the top. Earlier allocations fill every free slot we pass,
	; so the first empty entry is safe to take when no match preceded it.
	push af
	ld a, [hl]
	cp c
	jr z, .found
	cp $ff
	jr z, .occupy
	ld a, l
	sub SPRITESTATEDATA2_LENGTH
	ld l, a
	pop af
	dec a
	jr nz, .find
	; Slot zero is the player. The map budget test covers all shipped maps.
	jr .store
.occupy
	ld [hl], c
.found
	pop af
.store
	ld [de], a
.next
	ld a, e
	add SPRITESTATEDATA2_LENGTH
	ld e, a
	dec b
	jr nz, .assign
	ld a, FIELD_FOLLOWER_SLOT
	ld [wFollowerPaletteSlot], a
	ldh a, [rOBP0]
	cpl
	ld [wLastOBP0], a
	ret

.clothing
	; Red Full Color uses the object's map index modulo four, except at Bill's.
	ld a, [wCurMap]
	cp BILLS_HOUSE
	ld a, FIELD_CLOTHES_BROWN
	ret z
	; These returning NPCs have different indices in Yellow's object lists.
	ld a, [wCurMap]
	cp OAKS_LAB
	jr nz, .forest
	ld a, c
	cp OAKSLAB_GIRL
	ld a, FIELD_CLOTHES_BLUE
	ret z
.forest
	ld a, [wCurMap]
	cp VIRIDIAN_FOREST
	jr nz, .viridian
	ld a, c
	cp VIRIDIANFOREST_YOUNGSTER6
	ld a, FIELD_CLOTHES_RED
	ret z
.viridian
	ld a, [wCurMap]
	cp VIRIDIAN_CITY
	jr nz, .byIndex
	ld a, c
	cp VIRIDIANCITY_OLD_MAN2
	ld a, FIELD_CLOTHES_BROWN
	ret z
.byIndex
	ld a, c
	and 3
	ret

FieldSpritePalettes:
	table_width 1, FieldSpritePalettes
	db FIELD_MON_BROWN ; NONE
	db FIELD_CLOTHES_RED ; RED
	db FIELD_CLOTHES_BLUE ; BLUE
	db FIELD_CLOTHES_BROWN ; OAK
	db FIELD_VARY ; YOUNGSTER
	db FIELD_MON_BROWN ; MONSTER
	db FIELD_VARY ; COOLTRAINER_F
	db FIELD_VARY ; COOLTRAINER_M
	db FIELD_VARY ; LITTLE_GIRL
	db FIELD_MON_BROWN ; BIRD
	db FIELD_VARY ; MIDDLE_AGED_MAN
	db FIELD_VARY ; GAMBLER
	db FIELD_VARY ; SUPER_NERD
	db FIELD_VARY ; GIRL
	db FIELD_VARY ; HIKER
	db FIELD_VARY ; BEAUTY
	db FIELD_CLOTHES_BLUE ; GENTLEMAN
	db FIELD_CLOTHES_BLUE ; DAISY
	db FIELD_VARY ; BIKER
	db FIELD_VARY ; SAILOR
	db FIELD_VARY ; COOK
	db FIELD_VARY ; BIKE_SHOP_CLERK
	db FIELD_CLOTHES_GREEN ; MR_FUJI
	db FIELD_CLOTHES_BLUE ; GIOVANNI
	db FIELD_CLOTHES_BROWN ; ROCKET
	db FIELD_VARY ; CHANNELER
	db FIELD_VARY ; WAITER
	db FIELD_VARY ; SILPH_WORKER_F
	db FIELD_VARY ; MIDDLE_AGED_WOMAN
	db FIELD_VARY ; BRUNETTE_GIRL
	db FIELD_CLOTHES_RED ; LANCE
	db FIELD_CLOTHES_RED ; UNUSED_RED_1
	db FIELD_CLOTHES_BROWN ; SCIENTIST
	db FIELD_VARY ; ROCKER
	db FIELD_VARY ; SWIMMER
	db FIELD_VARY ; SAFARI_ZONE_WORKER
	db FIELD_VARY ; GYM_GUIDE
	db FIELD_VARY ; GRAMPS
	db FIELD_VARY ; CLERK
	db FIELD_VARY ; FISHING_GURU
	db FIELD_VARY ; GRANNY
	db FIELD_CLOTHES_RED ; NURSE
	db FIELD_CLOTHES_GREEN ; LINK_RECEPTIONIST
	db FIELD_CLOTHES_PURPLE ; SILPH_PRESIDENT
	db FIELD_VARY ; SILPH_WORKER_M
	db FIELD_VARY ; WARDEN
	db FIELD_VARY ; CAPTAIN
	db FIELD_VARY ; FISHER
	db FIELD_VARY ; KOGA
	db FIELD_CLOTHES_BLUE ; GUARD
	db FIELD_CLOTHES_RED ; UNUSED_RED_2
	db FIELD_CLOTHES_RED ; MOM
	db FIELD_VARY ; BALDING_GUY
	db FIELD_VARY ; LITTLE_BOY
	db FIELD_CLOTHES_RED ; UNUSED_RED_3
	db FIELD_VARY ; GAMEBOY_KID
	db FIELD_MON_PINK ; FAIRY
	db FIELD_CLOTHES_BLUE ; AGATHA
	db FIELD_CLOTHES_BROWN ; BRUNO
	db FIELD_CLOTHES_RED ; LORELEI
	db FIELD_MON_GREY ; SEEL
	db FIELD_MON_YELLOW ; PIKACHU
	db FIELD_CLOTHES_BLUE ; OFFICER_JENNY
	db FIELD_MON_YELLOW ; SANDSHREW
	db FIELD_MON_GREEN ; ODDISH
	db FIELD_MON_GREEN ; BULBASAUR
	db FIELD_MON_PINK ; JIGGLYPUFF
	db FIELD_MON_PINK ; CLEFAIRY
	db FIELD_MON_PINK ; CHANSEY
	db FIELD_CLOTHES_RED ; JESSIE
	db FIELD_CLOTHES_BLUE ; JAMES
	db FIELD_VARY ; BROCK
	db FIELD_VARY ; MISTY
	db FIELD_VARY ; SURGE
	db FIELD_VARY ; ERIKA
	db FIELD_VARY ; SABRINA
	db FIELD_VARY ; BLAINE
	db FIELD_CLOTHES_PURPLE ; JANINE
	db FIELD_MON_BLUE ; ARTICUNO
	db FIELD_MON_RED ; MOLTRES
	db FIELD_MON_YELLOW ; ZAPDOS
	db FIELD_MON_BROWN ; MRMIME
	db FIELD_MON_PURPLE ; MEWTWO
	db FIELD_MON_PINK ; MEW
	db FIELD_CLOTHES_BLUE ; KRIS
	db FIELD_MON_BROWN ; KABUTO
	db FIELD_MON_BLUE ; LAPRAS
	db FIELD_MON_BLUE ; POLIWRATH
	db FIELD_MON_YELLOW ; MEOWTH
	db FIELD_MON_BROWN ; CUBONE
	db FIELD_MON_YELLOW ; PSYDUCK
	db FIELD_MON_PURPLE ; NIDORANM
	db FIELD_MON_PURPLE ; NIDORINO
	db FIELD_MON_PURPLE ; NIDORANF
	db FIELD_MON_GREY ; MACHOP
	db FIELD_MON_GREY ; MACHOKE
	db FIELD_MON_BROWN ; PIDGEY
	db FIELD_MON_BROWN ; PIDGEOT
	db FIELD_MON_BROWN ; SPEAROW
	db FIELD_MON_BROWN ; FEAROW
	db FIELD_MON_GREY ; SEEL2
	db FIELD_MON_BROWN ; KANGASKHAN
	db FIELD_MON_PINK ; SLOWPOKE
	db FIELD_MON_BROWN ; DODUO
	db FIELD_MON_BLUE ; VAPOREON
	db FIELD_CLOTHES_RED ; POKE_BALL
	db FIELD_MON_BROWN ; FOSSIL
	db FIELD_MON_GREY ; BOULDER
	db FIELD_MON_GREY ; PAPER
	db FIELD_MON_BROWN ; POKEDEX
	db FIELD_MON_GREY ; CLIPBOARD
	db FIELD_MON_GREY ; SNORLAX
	db FIELD_MON_BROWN ; UNUSED_OLD_AMBER
	db FIELD_MON_BROWN ; OLD_AMBER
	db FIELD_CLOTHES_BROWN ; UNUSED_GAMBLER_ASLEEP_1
	db FIELD_CLOTHES_BROWN ; UNUSED_GAMBLER_ASLEEP_2
	db FIELD_CLOTHES_BROWN ; GAMBLER_ASLEEP
	db FIELD_MON_YELLOW ; JOLTEON
	db FIELD_MON_RED ; FLAREON
	db FIELD_MON_PINK ; WIGGLYTUFF
	assert_table_length NUM_SPRITES + 1

PrintFollowerReaction::
	call GetFollowerReaction
	jp PrintText

GetFollowerReaction::
	ld a, [wFollowerPartySlot]
	ld hl, wPartyMon1HP
	ld bc, wPartyMon2 - wPartyMon1
	call AddNTimes
	ld d, [hl]
	inc hl
	ld e, [hl]
	ld bc, wPartyMon1MaxHP - wPartyMon1HP - 1
	add hl, bc
	ld a, [hli]
	ld l, [hl]
	ld h, a
	srl h
	rr l
	srl h
	rr l
	; Max HP / 4 >= current HP?
	ld a, l
	sub e
	ld a, h
	sbc d
	ld hl, .tired
	ret nc
	ld a, [wCurMap]
	cp POWER_PLANT
	jr nz, .tower
	ld a, [wFollowerSpecies]
	cp MAGNEMITE
	jr z, .magnet
	cp MAGNETON
	jr z, .magnet
	cp ELECTABUZZ
	jr z, .magnet
	jr .species
.magnet
	ld hl, .current
	ret
.tower
	cp POKEMON_TOWER_1F
	jr c, .shore
	cp POKEMON_TOWER_7F + 1
	jr nc, .shore
	ld a, [wFollowerSpecies]
	cp GASTLY
	jr z, .haunt
	cp HAUNTER
	jr z, .haunt
	cp GENGAR
	jr nz, .species
.haunt
	ld hl, .ghost
	ret
.shore
	ld a, [wFollowerSpecies]
	cp LAPRAS
	jr nz, .species
	ld a, [wCurMapTileset]
	cp OVERWORLD
	jr z, .nearWater
	cp CAVERN
	jr z, .nearWater
	cp SHIP_PORT
	jr nz, .species
.nearWater
	ld hl, .water
	lda_coord 8, 7
	call .isWater
	ret z
	lda_coord 8, 11
	call .isWater
	ret z
	lda_coord 6, 9
	call .isWater
	ret z
	lda_coord 10, 9
	call .isWater
	ret z
.species
	ld a, [wFollowerDex]
	dec a
	ld e, a
	ld d, 0
	ld hl, FollowerReactionPointers
	add hl, de
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ret
.isWater
	cp $14
	ret z
	ld b, a
	ld a, [wCurMapTileset]
	cp SHIP_PORT
	jr nz, .shoreTile
	or 1
	ret
.shoreTile
	ld a, b
	cp $48
	ret z
	cp $32
	ret

MACRO follower_line
	ASSERT STRLEN(\1) <= 18
	text_ram wcd6d
	text_start
	line \1
	done
ENDM

.tired   follower_line "needs a breather."
.current follower_line "hums with power."
.ghost   follower_line "greets a shadow."
.water   follower_line "sings to the tide."

INCLUDE "data/pokemon/follower_reactions.asm"

; A = normal palette, wd11e = dex number, HL = this individual's DVs.
; DE returns the 16-bit PAL_SET index, relative to the hardware's palette table.
GetIndividualPalette:
	ld e, a
	ld d, 0
	ld a, [wd11e]
	dec a
	cp NUM_POKEMON
	ret nc ; a trainer, ghost or placeholder
	call IsShinyDVs
	ret nz
	ld a, [wd11e]
	dec a
	ld e, a
	ldh a, [hGBC]
	and a
	ld hl, (ShinyBattlePalettes - GBCBasePalettes) / 8
	jr nz, .haveBase
	ld hl, (ShinyBattlePalettes - SuperPalettes) / 8
.haveBase
	add hl, de
	ld d, h
	ld e, l
	ret

PrintShinyPCLevel::
	ld hl, wLoadedMonDVs
	call IsShinyDVs
	ld h, d
	ld l, e
	jr nz, .level
	push hl
	ld bc, 1 - SCREEN_WIDTH ; last possible nickname tile on the row above
	add hl, bc
	ld b, NAME_LENGTH - 1
.findEnd
	ld a, [hld]
	cp " "
	jr nz, .mark
	dec b
	jr nz, .findEnd
	dec hl
.mark
	inc hl
	inc hl
	ld [hl], "★"
	pop hl
.level
	jp PrintLevel

PlayEnemyShinyEntrance:
	ld hl, wEnemyMonDVs
	call IsShinyDVs
	ret nz
	hlcoord 12, 2
	jr PlayShinyEntrance

PlayPlayerShinyEntrance:
	ld hl, wBattleMonDVs
	call IsShinyDVs
	ret nz
	hlcoord 1, 7

PlayShinyEntrance:
	push hl
	ld a, SFX_TINK
	call PlaySoundWaitForCurrent
	pop hl
	call .spark
	ld de, 3 - 2 * SCREEN_WIDTH
	add hl, de
	call .spark
	ld de, 3 + 2 * SCREEN_WIDTH
	add hl, de
.spark
	ld a, [hl]
	push af
	ld [hl], "★"
	push hl
	ld c, 6
	call DelayFrames
	pop hl
	pop af
	ld [hl], a
	ret

; Crystal's move art uses the existing $31 OBJ tile area. Only slots 4..6
; belong to these effects. The portraits, HUD and text keep their palettes.
PlayCrystalMove::
	ld a, [wAnimationID]
	cp SURF
	jp z, CrystalSurf
	cp TRI_ATTACK
	jp z, CrystalTriAttack

CrystalBonemerang:
	ld de, CrystalBoneTiles
	ld c, (CrystalBoneTilesEnd - CrystalBoneTiles) / 16
	call LoadCrystalMoveTiles
	ld c, 0 ; gray
	ld e, 4
	call LoadCrystalMovePalette
	ld c, BONEMERANG
	farcall CrystalMoveSound
.frame
	call BeginCrystalMoveFrame
	ld a, [wSubAnimCounter]
	add a
	ld c, a
	ld b, 0
	ld hl, .flight
	add hl, bc
	ld b, [hl]
	inc hl
	ld c, [hl]
	ld a, [wSubAnimCounter]
	bit 1, a
	ld hl, .bone
	jr z, .throw
	ld hl, .spinning
.throw
	call DrawCrystalMovePose
	ld a, [wSubAnimCounter]
	sub 24
	jr c, .present
	cp 7
	jr nc, .present
	and a
	jr nz, .impact
	push de
	ld c, POUND
	farcall CrystalMoveSound
	pop de
.impact
	lb bc, 134, 35
	ld hl, .hit
	call DrawCrystalMovePose
.present
	call PresentCrystalTargetFrame
	ld a, [wSubAnimCounter]
	cp (.flightEnd - .flight) / 2
	jr c, .frame
	jp ClearSprites

; A closed ellipse from the thrower's hand to the defender and back.
; Tilt the long axis to fit Yellow's two portraits and the 96-pixel field.
.flight
	FOR step, 51
		DEF phase = step * 1.0 / 50
		db 88 - (46 * COS(phase) / 256)
		db 53 + ((23 * COS(phase) - 7 * SIN(phase)) / 256)
	ENDR
.flightEnd

; X/Y pixel offsets, sheet-relative tile and OBJ attributes.
MACRO crystal_tile
	db \2, \1, $31 + \3, \4
ENDM

.bone
	db 4
	crystal_tile -8, -8, 0, 4
	crystal_tile  0, -8, 1, 4
	crystal_tile -8,  0, 1, 4 | OAM_HFLIP | OAM_VFLIP
	crystal_tile  0,  0, 0, 4 | OAM_HFLIP | OAM_VFLIP
.spinning
	db 4
	crystal_tile  0, -8, 0, 4 | OAM_HFLIP
	crystal_tile -8, -8, 1, 4 | OAM_HFLIP
	crystal_tile  0,  0, 1, 4 | OAM_VFLIP
	crystal_tile -8,  0, 0, 4 | OAM_VFLIP
.hit
	db 9
	crystal_tile -12,-12, 2, 4
	crystal_tile  -4,-12, 3, 4
	crystal_tile   4,-12, 2, 4 | OAM_HFLIP
	crystal_tile -12, -4, 4, 4
	crystal_tile  -4, -4, 5, 4
	crystal_tile   4, -4, 4, 4 | OAM_HFLIP | OAM_VFLIP
	crystal_tile -12,  4, 2, 4 | OAM_VFLIP
	crystal_tile  -4,  4, 3, 4 | OAM_HFLIP | OAM_VFLIP
	crystal_tile   4,  4, 2, 4 | OAM_HFLIP | OAM_VFLIP

CrystalTriAttack:
	ldh a, [rBGP]
	ld [wBaseCoordY], a ; saved background mapping for lightning
	ld de, CrystalTriAttackTiles
	ld c, (CrystalTriAttackTilesEnd - CrystalTriAttackTiles) / 16
	call LoadCrystalMoveTiles
	ld c, CRYSTAL_FIRE_COLOR
	ld e, 4
	call LoadCrystalMovePalette
	ld c, 1 ; Crystal uses blue for the ice crystals
	ld e, 5
	call LoadCrystalMovePalette
	ld c, CRYSTAL_THUNDER_COLOR
	ld e, 6
	call LoadCrystalMovePalette
.frame
	call BeginCrystalMoveFrame
	ld a, [wSubAnimCounter]
	and a
	jr nz, .fire
	ld c, EMBER
	farcall CrystalMoveSound
	ld de, wShadowOAM
.fire
	; Four pairs start five frames apart. Each pair orbits the defender
	; for forty frames while its embers grow into flames.
	FOR launch, 0, 20, 5
		ld a, [wSubAnimCounter]
		sub launch
		cp 40
		call c, .flamePair
	ENDR
	ld hl, .iceCenters
	ld b, 6
.ice
	ld a, [wSubAnimCounter]
	sub [hl]
	inc hl
	ld c, [hl]
	inc hl
	push bc
	ld b, c
	ld c, [hl]
	inc hl
	push hl
	cp .iceStagesEnd - .iceStages
	call c, .iceShard
	pop hl
	pop bc
	dec b
	jr nz, .ice
	ld a, [wSubAnimCounter]
	sub 90
	jr c, .present
	jr nz, .bolt
	ld c, THUNDER
	push de
	farcall CrystalMoveSound
	pop de
	xor a
.bolt
	call .flash
	; Build the bolt from the top down, two tiles per row.
	srl a
	inc a
	cp 8
	jr c, .rowCount
	ld a, 7
.rowCount
	add a
	ld hl, .lightning
	lb bc, 144, 16
	call DrawCrystalMoveTiles
.present
	call PresentCrystalTargetFrame
	ld a, [wSubAnimCounter]
	cp 107
	jp c, .frame
	jp ClearSprites

; Invert the battle background for two five-frame pulses as the bolt
; descends. The OBJ bolt keeps its yellow palette throughout.
.flash
	push af
	and a
	jr z, .invert
	cp 10
	jr z, .invert
	cp 5
	jr z, .restorePalette
	cp 15
	jr nz, .flashDone
.restorePalette
	ld a, [wBaseCoordY]
	jr .setPalette
.invert
	ld a, [wBaseCoordY]
	cpl
.setPalette
	ldh [rBGP], a
	call UpdateGBCPal_BGP
.flashDone
	pop af
	ret

.flamePair
	add a
	add a ; four-byte record: signed position and pose pointer
	ld c, a
	ld b, 0
	ld hl, .flameOrbit
	add hl, bc
	ld b, [hl]
	inc hl
	ld c, [hl]
	inc hl
	ld a, [hli]
	ld h, [hl]
	ld l, a
	push bc
	push hl
	ld a, 136
	add b
	ld b, a
	ld a, 43
	add c
	ld c, a
	call DrawCrystalMovePose
	pop hl
	pop bc
	ld a, 136
	sub b
	ld b, a
	ld a, 43
	sub c
	ld c, a
	jp DrawCrystalMovePose

.flameOrbit
	FOR age, 40
		DEF phase = age * 1.0 / 64
		db (16 * COS(phase)) / 256, (16 * SIN(phase)) / 256
		IF age < 5
			dw .spark1
		ELIF age < 10
			dw .spark2
		ELIF age / 5 % 2 == 0
			dw .flame1
		ELSE
			dw .flame2
		ENDC
	ENDR
.spark1
	db 1
	crystal_tile -4,-4, 5, 4
.spark2
	db 1
	crystal_tile -4,-4, 4, 4
.flame1
	db 4
	crystal_tile -8,-8, 2, 4
	crystal_tile  0,-8, 2, 4 | OAM_HFLIP
	crystal_tile -8, 0, 3, 4
	crystal_tile  0, 0, 3, 4 | OAM_HFLIP
.flame2
	db 4
	crystal_tile -8,-8, 0, 4
	crystal_tile  0,-8, 0, 4 | OAM_HFLIP
	crystal_tile -8, 0, 1, 4
	crystal_tile  0, 0, 1, 4 | OAM_HFLIP

.iceCenters
	; First frame, X, Y.
	db 37,128,29, 44,144,57, 51,120,43
	db 58,152,43, 65,144,29, 72,128,57
.iceShard
	and a
	jr nz, .icePose
	push bc
	push de
	ld c, ICE_BEAM
	farcall CrystalMoveSound
	pop de
	pop bc
	xor a
.icePose
	ld hl, .iceStages
	push bc
	ld c, a
	ld b, 0
	add hl, bc
	ld a, [hl]
	pop bc
	and a ; blink between large ice shapes
	ret z
	ld hl, .smallIce
	cp 1
	jr z, .drawIce
	ld hl, .mediumIce
	cp 2
	jr z, .drawIce
	ld hl, .largeIce
.drawIce
	jp DrawCrystalMovePose
.iceStages
	db 1,1,1,1, 2,2,2,2, 3,3,0,0, 3,3,0,0, 3,3,0,0, 3,3,0,0, 3,3,3,3
.iceStagesEnd
.smallIce
	db 1
	crystal_tile -4,-4, 9, 5
.mediumIce
	db 1
	crystal_tile -4,-4, 8, 5
.largeIce
	db 2
	crystal_tile -4,-8, 6, 5
	crystal_tile -4, 0, 7, 5
.lightning
	crystal_tile  8, 0, 20, 6 | OAM_HFLIP
	crystal_tile  0, 0, 21, 6 | OAM_HFLIP
	crystal_tile  8, 8, 16, 6 | OAM_HFLIP
	crystal_tile  0, 8, 17, 6 | OAM_HFLIP
	crystal_tile  8,16, 14, 6 | OAM_HFLIP
	crystal_tile  0,16, 15, 6 | OAM_HFLIP
	crystal_tile  8,24, 10, 6 | OAM_HFLIP
	crystal_tile  0,24, 11, 6 | OAM_HFLIP
	crystal_tile  8,32, 12, 6 | OAM_HFLIP
	crystal_tile  0,32, 13, 6 | OAM_HFLIP
	crystal_tile  0,40, 12, 6 | OAM_HFLIP
	crystal_tile -8,40, 13, 6 | OAM_HFLIP
	crystal_tile  0,48, 18, 6 | OAM_HFLIP
	crystal_tile -8,48, 19, 6 | OAM_HFLIP

LoadCrystalMoveTiles:
	ld b, BANK(CrystalBoneTiles)
	ld hl, vSprites tile $31
	call CopyVideoData
	xor a
	ld [wSubAnimCounter], a
	ret

LoadCrystalMovePalette:
	ldh a, [hGBC]
	and a
	ret z
	farjp LoadBattleEffectColor

BeginCrystalMoveFrame:
	call ClearSprites
	ld de, wShadowOAM
	ret

; BC = anchor X/Y, DE = next OAM entry, HL = pose with tile count.
DrawCrystalMovePose:
	ld a, [hli]
DrawCrystalMoveTiles:
	ld [wNumFBTiles], a
.loop
	ld a, [hli]
	add c
	ld [de], a
	inc e
	ld a, [hli]
	add b
	ld [de], a
	inc e
	ld a, [hli]
	ld [de], a
	inc e
	ld a, [hli]
	ld [de], a
	inc e
	ld a, [wNumFBTiles]
	dec a
	ld [wNumFBTiles], a
	jr nz, .loop
	ret

PresentCrystalTargetFrame:
	ldh a, [hWhoseTurn]
	and a
	jr z, .present
	; Mirror the flight path between the two battlers. Target-bound
	; elemental effects stay upright on the player's lower portrait.
	ld b, OAM_HFLIP
	ld a, [wAnimationID]
	cp BONEMERANG
	jr nz, .mirror
	ld b, OAM_HFLIP | OAM_VFLIP
.mirror
	ld hl, wShadowOAM
.loop
	ld a, l
	cp e
	jr z, .present
	bit 6, b
	ld a, 120
	jr z, .elements
	sub [hl]
	jr .setY
.elements
	ld a, 40
	add [hl]
.setY
	ld [hli], a
	ld a, 168
	sub [hl]
	ld [hli], a
	inc hl
	ld a, [hl]
	xor b
	ld [hli], a
	jr .loop
.present
	call DelayFrame
	ld hl, wSubAnimCounter
	inc [hl]
	ret

; Surf is an absolute-screen effect on both turns. The crest rises from
; the bottom, swells a few times, holds at high water, then recedes.
CrystalSurf:
	ld de, CrystalSurfTiles
	ld c, (CrystalSurfTilesEnd - CrystalSurfTiles) / 16
	call LoadCrystalMoveTiles
	ld c, 1 ; blue
	ld e, 4
	call LoadCrystalMovePalette
	ldh a, [rLCDC]
	push af
	; Use the visible window tilemap as the BG. SCY can then refract the
	; battle picture without copying or recoloring either VRAM tilemap.
	bit 5, a
	jr z, .backgroundReady
	res 5, a
	res 3, a
	bit 6, a
	jr z, .backgroundReady
	set 3, a
.backgroundReady
	ldh [rLCDC], a
.frame
	ld a, [wSubAnimCounter]
	cp 128
	jr nc, .draw
	and 31
	jr nz, .draw
	ld c, SURF
	farcall CrystalMoveSound
.draw
	call BeginCrystalMoveFrame
	ld a, [wSubAnimCounter]
	ld c, a
	ld b, 0
	ld hl, .waterHeight
	add hl, bc
	ld c, [hl] ; height expressed in hardware OBJ coordinates
	ld a, c
	sub 16
	jr nc, .aboveBottom
	xor a
.aboveBottom
	ld [wBaseCoordY], a ; first LCD line affected by refraction
	ld a, [wSubAnimCounter]
	cp 87
	jr c, .drift
	ld a, 87 ; lateral motion stops at high water
.drift
	and 7
	ld b, a
	ld hl, .crest
	call DrawCrystalMovePose
	; The text window begins at pixel 96. Clip the bottom edge when
	; the swell initially dips, before it climbs the field.
	ld hl, wShadowOAM
.clip
	ld a, [hl]
	cp 105
	jr c, .keep
	ld [hl], 0
.keep
	inc l
	inc l
	inc l
	inc l
	ld a, l
	cp e
	jr nz, .clip
	call .rippleFrame
	call .rippleFrame
	ld hl, wSubAnimCounter
	inc [hl]
	ld a, [hl]
	cp .waterHeightEnd - .waterHeight
	jr c, .frame
	call ClearSprites
	call DelayFrame
	pop af
	ldh [rLCDC], a
	ret

; Only scroll scanlines below the crest and above the message box.
; Work from the actual LY so interruptions cannot strand a wait for
; a missed scanline. VBlank continues servicing sound, input and OAM.
.rippleFrame
	call DelayFrame
	ld a, [wSubAnimCounter]
	ld c, a
	ld a, [wBaseCoordY]
	ld b, a
.line
	ldh a, [rLY]
	cp 144
	jr nc, .line
	cp 95
	jr nc, .finish
	cp b
	jr c, .line
	ld e, a
	add c
	and 31
	ld l, a
	ld h, HIGH(.refraction)
	ld d, [hl]
.hblank
	ldh a, [rSTAT]
	and 3
	jr nz, .hblank
	ld a, d
	ldh [rSCY], a
.waitNext
	ldh a, [rLY]
	cp e
	jr z, .waitNext
	jr .line
.finish
	xor a
	ldh [rSCY], a
	ret

.waterHeight
	FOR step, 97
		db 104 - step + (16 * SIN(step * 1.0 / 32) / 256)
	ENDR
	REPT 34
		db 8
	ENDR
	FOR step, 1, 54
		db 8 + step * 2
	ENDR
.waterHeightEnd

.crest
	db 22
	FOR part, 2
		crystal_tile part * 80,       8 - 8 * part, 1, 4
		crystal_tile part * 80 + 8,     - 8 * part, 2, 4
		FOR col, 2, 10
			crystal_tile part * 80 + col * 8, -8 * part, 3 * (1 - col % 2), 4
		ENDR
	ENDR
	crystal_tile 160, -8, 1, 4
	crystal_tile 168,-16, 2, 4

; One page makes the scanline lookup independent of a carry.
	ALIGN 8
.refraction
	FOR row, 32
		db 2 * SIN(row * 1.0 / 32) / 256
	ENDR

CrystalBoneTiles:
	INCBIN "gfx/battle/bonemerang.2bpp"
CrystalBoneTilesEnd:
CrystalTriAttackTiles:
	INCBIN "gfx/battle/tri_attack.2bpp"
CrystalTriAttackTilesEnd:
CrystalSurfTiles:
	INCBIN "gfx/battle/surf_wave.2bpp"
CrystalSurfTilesEnd:

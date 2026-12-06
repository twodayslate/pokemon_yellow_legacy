; Crystal's Bite. The jaw tile is reflected into four upper and two lower
; pieces. Each snap gets one sound and a seven-frame impact on the target.
AnimationBiteJaws:
	ld a, BITE_TILESET
	ld [wWhichBattleAnimTileset], a
	call LoadMoveAnimationTiles
	ld a, FRAMEBLOCKMODE_02 ; append the pieces without delaying between them
	ld [wFBMode], a
	xor a
	ld [wSubAnimCounter], a
.frame
	call ClearSprites
	ld a, HIGH(wShadowOAM)
	ld [wFBDestAddr], a
	ld a, LOW(wShadowOAM)
	ld [wFBDestAddr + 1], a
	ld a, [wSubAnimCounter]
	ld e, a
	ld d, 0
	ld hl, .jawDistance
	add hl, de
	ld a, [hl]
	push af
	and a
	jr z, .lower ; the two halves meet edge-on
	cpl
	inc a
	ld e, a
	ld bc, .upperJaw
	call .drawBlock
.lower
	pop af
	ld e, a
	ld d, 0
	ld bc, .lowerJaw
	call .drawBlock

	ld a, [wSubAnimCounter]
	sub 9
	jr c, .advance
	cp 7
	lb de, 8, -4 ; first impact
	jr c, .impact
	sub 17
	jr c, .advance
	cp 7
	jr nc, .advance
	lb de, -8, 12 ; second impact
.impact
	and a
	jr nz, .positionImpact
	push de
	ld a, BITE - 1
	call GetMoveSound
	call PlaySound
	pop de
.positionImpact
	ldh a, [hWhoseTurn]
	and a
	jr z, .drawImpact
	; Crystal mirrors the impact around the defender on the opposite side.
	xor a
	sub d
	ld d, a
	ld a, 8
	sub e
	ld e, a
.drawImpact
	ld bc, .hit
	call .drawBlock
.advance
	call DelayFrame
	ld hl, wSubAnimCounter
	inc [hl]
	ld a, [hl]
	cp .jawDistanceEnd - .jawDistance
	jr c, .frame
	jp ClearSprites

; BC = frame block, D/E = signed X/Y offsets from the defender.
.drawBlock
	ldh a, [hWhoseTurn]
	and a
	lb hl, 136, 41 ; opponent, above the player HUD
	jr z, .center
	lb hl, 44, 81 ; player, above the text box
.center
	ld a, h
	add d
	ld [wBaseCoordX], a
	ld a, l
	add e
	ld [wBaseCoordY], a
	jp DrawFrameBlock

; Crystal's frame timing. Limit the widest gap to fit Yellow's 56-pixel portraits.
.jawDistance
	db 23, 23, 22, 19, 16, 13, 9, 4, 4, 4, 4, 4, 4, 0
	db  4,  9, 13, 16, 19, 22, 23, 23, 23, 22, 19, 16, 13, 9
	db  4,  4,  4,  4,  4,  4,  0,  4,  4
.jawDistanceEnd

.upperJaw
	db 4
	dbsprite -2, 0, 0,  0, 0, OAM_HFLIP
	dbsprite -1, 0, 0, -2, 0, OAM_HFLIP
	dbsprite  0, 0, 0, -2, 0, 0
	dbsprite  1, 0, 0,  0, 0, 0
.lowerJaw
	db 2
	dbsprite -1, 0, 0, 0, 0, OAM_HFLIP | OAM_VFLIP
	dbsprite  0, 0, 0, 0, 0, OAM_VFLIP
.hit
	db 9
	dbsprite -2, -2, 4, 4, 1, 0
	dbsprite -1, -2, 4, 4, 2, 0
	dbsprite  0, -2, 4, 4, 1, OAM_HFLIP
	dbsprite -2, -1, 4, 4, 3, 0
	dbsprite -1, -1, 4, 4, 4, 0
	dbsprite  0, -1, 4, 4, 3, OAM_HFLIP | OAM_VFLIP
	dbsprite -2,  0, 4, 4, 1, OAM_VFLIP
	dbsprite -1,  0, 4, 4, 2, OAM_HFLIP | OAM_VFLIP
	dbsprite  0,  0, 4, 4, 1, OAM_HFLIP | OAM_VFLIP

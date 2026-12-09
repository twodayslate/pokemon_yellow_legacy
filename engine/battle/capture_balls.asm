; Only capture subanimations call this loader. The ordinary effect sheet is
; restored before every other subanimation, including trades and Egg Bomb.
LoadCaptureBallTiles:
	ld a, [wcf91]
	cp GREAT_BALL
	jr z, .great
	cp ULTRA_BALL
	jr z, .ultra
	cp MASTER_BALL
	jr z, .master
	cp SAFARI_BALL
	jr z, .safari
	xor a ; Poké Ball, including unknown/scripted ball items
	jr .kind
.great
	ld a, 1
	jr .kind
.ultra
	ld a, 2
	jr .kind
.master
	ld a, 3
	jr .kind
.safari
	ld a, 4
.kind
	ld [wCaptureBallKind], a
	add a
	ld e, a
	ld d, 0
	ld hl, .tiles
	add hl, de
	ld a, [hli]
	ld d, [hl]
	ld e, a
	; Eight shell tiles: upright left half, tilted pose, upright right half.
	ld hl, vSprites tile $33
	ld c, 1
	call .copy
	ld hl, vSprites tile $43
	ld c, 1
	call .copy
	ld hl, vSprites tile $37
	ld c, 2
	call .copy
	ld hl, vSprites tile $47
	ld c, 2
	call .copy
	ld hl, vSprites tile $78
	ld c, 2
	call .copy
	ld hl, vSprites tile $70
	ld c, 8
	call .copy
	ld a, 1
	ld [wCaptureBallTilesLoaded], a
	ret
.copy
	; CopyVideoData preserves DE but advances its VBlank source pointer.
	push bc
	push de
	ld b, BANK(LoadCaptureBallTiles)
	call CopyVideoData
	pop de
	pop bc
	ld a, c
	swap a ; all requests are below sixteen tiles
	add e
	ld e, a
	ret nc
	inc d
	ret
.tiles
	dw .poke, .greatTiles, .ultraTiles, .masterTiles, .safariTiles
.poke
	INCBIN "gfx/battle/capture_poke.2bpp"
.greatTiles
	INCBIN "gfx/battle/capture_great.2bpp"
.ultraTiles
	INCBIN "gfx/battle/capture_ultra.2bpp"
.masterTiles
	INCBIN "gfx/battle/capture_master.2bpp"
.safariTiles
	INCBIN "gfx/battle/capture_safari.2bpp"

CaptureSuccessStars:
	; This runs after the final successful shake, before the caught fanfare.
	ld hl, vSprites tile $7e
	ld de, .sparkTiles
	lb bc, BANK(CaptureSuccessStars), 2
	call CopyVideoData
	ldh a, [hGBC]
	and a
	jr z, .ready
	ld c, CAPTURE_STAR_COLOR
	ld e, 7 ; shells need only slots 4 and 5
	farcall LoadBattleEffectColor
.ready
	ld a, [wShadowOAM]
	ld [wBaseCoordY], a
	ld a, [wShadowOAM + 1]
	ld [wBaseCoordX], a
	ld a, SFX_TINK
	call PlaySound
	xor a
	ld [wCaptureStarsFrame], a
.frame
	call .clearStars
	ld hl, wShadowOAM + 32 ; preserve all eight shell/accent pieces
	ld a, [wCaptureStarsFrame]
	cp 24
	jr nc, .wait
	srl a
	ld b, a
	ld a, -9
	sub b
	ld e, a
	ld d, 8
	call .star
	ld a, [wCaptureStarsFrame]
	srl a
	ld b, a
	ld a, -3
	sub b
	ld d, a
	ld a, -1
	sub b
	ld e, a
	call .star
	ld a, [wCaptureStarsFrame]
	srl a
	ld b, a
	ld a, 19
	add b
	ld d, a
	ld a, -1
	sub b
	ld e, a
	call .star
.wait
	call DelayFrame
	ld hl, wCaptureStarsFrame
	inc [hl]
	ld a, [hl]
	cp 30
	jr c, .frame
.clearStars
	ld hl, wShadowOAM + 32
	ld bc, 12
	xor a
	jp FillMemory
.star
	; HL advances through three free OAM entries; D/E are signed offsets.
	ld a, [wBaseCoordY]
	add e
	ld [hli], a
	ld a, [wBaseCoordX]
	add d
	ld [hli], a
	ld a, [wCaptureStarsFrame]
	and 6
	ld a, $7e
	jr nz, .tile
	inc a
.tile
	ld [hli], a
	ldh a, [hGBC]
	and a
	jr z, .attributes
	ld a, 7
.attributes
	ld [hli], a
	ret
.sparkTiles
	db $10,$00, $10,$00, $38,$00, $ee,$10, $38,$00, $10,$00, $10,$00, $00,$00
	db $00,$00, $00,$00, $10,$00, $28,$10, $10,$00, $00,$00, $00,$00, $00,$00

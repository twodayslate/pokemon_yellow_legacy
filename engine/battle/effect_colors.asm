; Each Gen I subanimation uses at most two distinct tile colors. Keep the
; bottom four OBJ palettes for the HP bars and battlers. Slots 4..7 survive
; ordinary OBP0 changes, including the text displayed over a settled ball.
ResetBattleEffectColors:
	ldh a, [hGBC]
	and a
	ret z
	ld a, [wIsInBattle]
	and a
	ret z
	; The droplet and spiral effects reuse the engine's tileset byte as scratch.
	ld a, [wWhichBattleAnimTileset]
	ld [wBattleEffectTileset], a
	ld hl, wBattleEffectColors
	ld a, $ff
	REPT 4
		ld [hli], a
	ENDR
	ret

; Input A is the VRAM tile. Keep the legacy attributes for battler pictures,
; trade scenes and monochrome hardware. Preserve the frame decoder registers.
SetBattleEffectTileColor:
	sub $31
	ret c
	cp 79
	ret nc
	push hl
	push de
	push bc
	ld e, a
	ld d, 0
	ldh a, [hGBC]
	and a
	jp z, .done
	ld a, [wIsInBattle]
	and a
	jp z, .done
	call IsCaptureBallAnimation
	jr nc, .ordinaryEffect
	; Shells retain their own colors during throws, shakes and catch text.
	; The second layer supplies red/pink/camouflage accents without exceeding
	; the hardware's three visible colors per sprite.
	ld a, [wCaptureBallKind]
	add a
	add CAPTURE_BALL_COLOR
	ld c, a
	ld a, e
	cp $70 - $31
	jr c, .shell
	cp $78 - $31
	jr nc, .shell
	inc c
	jp .color
.shell
	cp $78 - $31
	jr z, .color
	cp $79 - $31
	jr z, .color
	cp $33 - $31
	jr z, .color
	cp $43 - $31
	jr z, .color
	cp $37 - $31
	jr z, .color
	cp $38 - $31
	jr z, .color
	cp $47 - $31
	jr z, .color
	cp $48 - $31
	jr z, .color
.ordinaryEffect
	ld a, [wBattleEffectTileset]
	cp BITE_TILESET
	ld c, 0 ; Crystal uses the gray OBJ palette for jaws and impacts
	jp z, .color
	cp 2
	jp nc, .done
	ld hl, BattleEffectTileColors0
	and a
	jr z, .sheet
	ld hl, BattleEffectTileColors1
.sheet
	add hl, de
	ld c, [hl]
.type
	ld a, [wAnimationID]
	cp TOXIC
	jr nz, .mist
	ld c, 7
	jr .color
.mist
	cp MIST
	jr nz, .checkType
	ld c, 6
	jr .color
.checkType
	ld a, c
	cp 8 ; tile shares its color with the move
	jr nz, .color
	ld a, [wAnimationID]
	ld c, 5
	cp ABSORB
	jr z, .color
	ld c, 4
	cp STUN_SPORE
	jr z, .color
	cp SOLARBEAM
	jr z, .color
	cp TRI_ATTACK
	jr z, .color
	ldh a, [hWhoseTurn]
	and a
	ld a, [wPlayerMoveType]
	jr z, .gotType
	ld a, [wEnemyMoveType]
.gotType
	ld c, 0
	cp NUM_TYPES
	jr nc, .color
	ld e, a
	ld hl, BattleEffectTypeColors
	add hl, de
	ld c, [hl]
.color
	ld hl, wBattleEffectColors
	ld e, 4
.find
	ld a, [hl]
	cp c
	jr z, .found
	inc a ; $ff = free
	jr z, .load
	inc hl
	inc e
	bit 3, e
	jr z, .find
	jr .done
.load
	ld [hl], c
	push de
	farcall LoadBattleEffectColor
	pop de
.found
	ld a, e
	ld [wdef5], a
.done
	pop bc
	pop de
	pop hl
	ret

BattleEffectTypeColors:
	db 0, 0, 0, 7, 3, 3, 0, 5, 7
	ds FIRE - (@ - BattleEffectTypeColors), 0
	db 2, 1, 5, 4, 7, 6, 1
	ASSERT @ - BattleEffectTypeColors == NUM_TYPES

; Red Full Color's tile assignments. The two 79-tile sheets are identical
; across these games. Values 0..7 name colors and 8 follows the move type.
BattleEffectTileColors0:
	db 4, 4, 2, 6, 1, 1, 2, 2, 2, 2
	db 3, 3, 8, 8, 0, 0, 4, 4, 2, 6
	db 1, 1, 2, 2, 2, 2, 3, 3, 0, 0
	db 0, 0, 0, 0, 8, 0, 0, 0, 0, 0
	db 1, 1, 0, 0, 0, 0, 0, 0, 0, 0
	db 0, 0, 0, 0, 8, 1, 1, 1, 0, 0
	db 0, 0, 0, 0, 1, 1, 1, 8, 0, 8
	db 8, 0, 2, 8, 2, 4, 4, 3, 2
	ASSERT @ - BattleEffectTileColors0 == 79
BattleEffectTileColors1:
	db 0, 1, 0, 4, 8, 8, 5, 8, 0, 0
	db 7, 7, 4, 4, 4, 4, 0, 1, 0, 4
	db 8, 8, 5, 5, 0, 0, 7, 7, 4, 4
	db 4, 4, 0, 0, 0, 0, 0, 0, 0, 0
	db 0, 0, 0, 0, 0, 0, 8, 8, 0, 0
	db 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
	db 0, 5, 8, 8, 2, 2, 2, 0, 0, 0
	db 0, 0, 0, 0, 4, 4, 4, 8, 8
	ASSERT @ - BattleEffectTileColors1 == 79

; Ordinary throws use the least likely of Legacy, Yellow and Crystal for this
; encounter. All 151 Legacy base rates equal Yellow's. Legacy's boosted HP
; factor is always at least Yellow's, with identical status and first-roll
; rules, so Yellow already supplies the lower of the two Gen I probabilities.
;
; Compare both generations on the same N * 256 equally likely outcomes.
; Inclusive endpoints fit in 16 bits, including a guaranteed Poké Ball catch.
TryWildCatch::
	call WildCatchThreshold
	ld e, c ; return Yellow's HP factor for the existing shake feedback
.roll
	call Random
	cp b
	jr z, .accepted
	jr nc, .roll
.accepted
	cp h
	ret c
	ret nz
	call Random
	cp l
	ret nz
	scf
	ret

; HL = last successful outcome, B = N - 1, C = Yellow HP threshold.
WildCatchThreshold::
	call YellowCatchHP
	ld c, a
	ld a, [wcf91]
	ld b, 255
	cp POKE_BALL
	jr z, .range
	ld b, 200
	cp GREAT_BALL
	jr z, .range
	ld b, 150
.range
	push bc
	ld a, [wEnemyMonStatus]
	ld e, 0
	and a
	jr z, .status
	ld e, 12
	and (1 << FRZ) | SLP_MASK
	jr z, .status
	ld e, 25
.status
	; S first-roll values win outright. The next K first-roll values
	; each admit X+1 second-roll values, up to the end of the range.
	ld a, b
	sub e
	ld b, a
	ld a, [wEnemyMonActualCatchRate]
	cp b
	jr c, .rate
	ld a, b
.rate
	push de
	ld b, c
	call InclusiveCatchProduct ; K*(X+1) - 1
	pop de
	ld a, h
	add e ; S*256
	ld h, a
	push hl
	call CrystalCatchByte
	pop de
	pop bc
	push bc
	push de
	call InclusiveCatchProduct ; (Crystal threshold+1)*N - 1
	pop de
	ld a, h
	cp d
	jr c, .done
	jr nz, .yellow
	ld a, l
	cp e
	jr c, .done
.yellow
	ld h, d
	ld l, e
.done
	pop bc
	ret

; min(255, floor(floor(255*maxHP / divisor) / max(1, floor(HP/4))))
YellowCatchHP:
	ld hl, wEnemyMonMaxHP
	xor a
	ldh [hMultiplicand], a
	ld a, [hli]
	ldh [hMultiplicand + 1], a
	ld a, [hl]
	ldh [hMultiplicand + 2], a
	ld a, 255
	ldh [hMultiplier], a
	call Multiply
	ld a, [wcf91]
	cp GREAT_BALL
	ld a, 8
	jr z, .divisor
	ld a, 12
.divisor
	ldh [hDivisor], a
	ld b, 4
	call Divide
	ld hl, wEnemyMonHP
	ld a, [hli]
	ld c, [hl]
	REPT 2
		srl a
		rr c
	ENDR
	ld a, c
	and a
	jr nz, .hp
	inc a
.hp
	ldh [hDivisor], a
	call Divide
	ldh a, [hQuotient + 2]
	and a
	ld a, 255
	ret nz
	ldh a, [hQuotient + 3]
	ret

; Return Crystal's inclusive 8-bit cutoff, retaining its rounding and cap.
CrystalCatchByte:
	ld a, [wBattleType]
	cp BATTLE_TYPE_SAFARI
	ld a, [wSafariCrystalCatchRate]
	jr z, .rate
	call GetCrystalSpeciesCatchRate
.rate
	ld b, a
	ld a, [wcf91]
	cp POKE_BALL
	jr z, .adjusted
	cp ULTRA_BALL
	ld a, b
	jr z, .add
	srl a ; Great and Crystal's unused Safari Ball multiplier are 1.5x
.add
	add b
	jr nc, .store
	ld a, 255
.store
	ld b, a
.adjusted
	push bc
	ld hl, wEnemyMonHP
	ld a, [hli]
	ld b, a
	ld c, [hl]
	sla c
	rl b ; BC = 2*HP
	ld hl, wEnemyMonMaxHP
	ld a, [hli]
	ld e, [hl]
	ld d, a
	ld h, d
	ld l, e
	add hl, hl
	add hl, de ; HL = 3*maxHP
	ld a, h
	and a
	jr z, .scaled
	REPT 2
		srl h
		rr l
		srl b
		rr c
	ENDR
	ld a, c
	and a
	jr nz, .scaled
	inc c
.scaled
	; Crystal uses only the low bytes here, even above 341 max HP.
	ld a, l
	and a
	jr nz, .divide
	; Retail would divide by zero and hang. Only Gen I has defined odds.
	pop bc
	ld a, 255
	ret
.divide
	sub c
	pop bc ; B = ball-adjusted rate
	ld c, l
	call MultiplyCatchBytes
	ld a, c
	ldh [hDivisor], a
	ld b, 4
	call Divide
	ldh a, [hQuotient + 3]
	and a
	jr nz, .bonus
	inc a
.bonus
	ld b, a
	ld a, [wEnemyMonStatus]
	and (1 << FRZ) | SLP_MASK
	ld a, b
	ret z
	add 10
	ret nc
	ld a, 255
	ret

; (A+1)*(B+1)-1 = A*B + A + B. Handles 255 in either input.
InclusiveCatchProduct:
	ld c, a
	call MultiplyCatchBytes
	ld d, 0
	ld e, c
	add hl, de
	ld e, b
	add hl, de
	ret

; A*B in HL and hProduct. Preserve BC.
MultiplyCatchBytes:
	ldh [hMultiplier], a
	xor a
	ldh [hMultiplicand], a
	ldh [hMultiplicand + 1], a
	ld a, b
	ldh [hMultiplicand + 2], a
	call Multiply
	ldh a, [hProduct + 2]
	ld h, a
	ldh a, [hProduct + 3]
	ld l, a
	ret

; Start both Safari comparisons from their species rate. The same bait, rocks
; and anger expiry will subsequently be applied to both.
InitCrystalSafariRate::
	call GetCrystalSpeciesCatchRate
	ld [wSafariCrystalCatchRate], a
	ret

GetCrystalSpeciesCatchRate::
	ld a, [wEnemyMonSpecies2]
	cp DRAGONAIR
	jr z, .dragon
	cp DRAGONITE
	jr z, .dragon
	ld a, [wEnemyMonActualCatchRate]
	ret
.dragon
	ld a, 45
	ret

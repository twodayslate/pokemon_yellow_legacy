; Holding a gifted HM in the PC on an older save still counts as acquisition.
; D = move. Return Z on success and wWhichPokemon = chosen party slot.
SelectedFieldHMUser:
	ld a, 1
	jr FindFieldHMUserInner
FindFieldHMUser:
	xor a
FindFieldHMUserInner:
	ld [wCaseWorkByte], a
	push bc
	push de
	push hl
	ld a, [wcf91]
	push af
	ld a, [wMoveNum]
	push af
	ld a, d
	ld [wMoveNum], a
	ld hl, .requirements
.row
	ld a, [hli]
	and a
	jr z, .fail
	cp d
	jr z, .match
	ld bc, 5
	add hl, bc
	jr .row
.match
	ld a, [wObtainedBadges]
	and [hl]
	jr z, .fail
	inc hl
	ld a, [hli]
	ld e, a
	ld b, [hl]
	inc hl
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, b
	and [hl]
	jr nz, .party
	call GetCaseQuantity
	ld a, e
	and a
	jr z, .fail
.party
	ld a, [wCaseWorkByte]
	and a
	jr z, .autoPick
	ld a, [wWhichPokemon]
	call .eligible
	jr nz, .fail
	jr .success
.autoPick
	ld a, [wPreferredFollowerSlot]
	cp FOLLOWER_NONE
	jr z, .scanParty
	and a
	jr z, .active
	dec a
	jr .preferred
.active
	ld a, [wFollowerPartySlot]
.preferred
	call .eligible
	jr z, .success
.scanParty
	xor a
.scan
	push af
	call .eligible
	jr z, .found
	pop af
	inc a
	ld hl, wPartyCount
	cp [hl]
	jr c, .scan
.fail
	ld a, 1
	jr .done
.found
	pop af
.success
	xor a
.done
	ld [wCaseWorkByte], a
	pop af
	ld [wMoveNum], a
	pop af
	ld [wcf91], a
	ld a, [wCaseWorkByte]
	and a
	pop hl
	pop de
	pop bc
	ret
.eligible
	ld hl, wPartyCount
	cp [hl]
	jr nc, .invalid
	push af
	ld e, a
	ld d, 0
	ld hl, wPartySpecies
	add hl, de
	ld a, [hl]
	ld [wcf91], a
	predef CanLearnTM
	ld a, c
	and a
	jr z, .incompatible
	pop af
	ld [wWhichPokemon], a
	xor a
	ret
.incompatible
	pop af
.invalid
	ld a, 1
	and a
	ret

MACRO field_machine
	db \1, 1 << \2, HM_\1, 1 << (\3 % 8)
	dw wEventFlags + \3 / 8
ENDM
.requirements
	field_machine CUT, BIT_CASCADEBADGE, EVENT_GOT_HM01
	field_machine FLY, BIT_THUNDERBADGE, EVENT_GOT_HM02
	field_machine SURF, BIT_SOULBADGE, EVENT_GOT_HM03
	field_machine STRENGTH, BIT_RAINBOWBADGE, EVENT_GOT_HM04
	field_machine FLASH, BIT_BOULDERBADGE, EVENT_GOT_HM05
	db 0

; Fill spare party-menu rows with field HMs the selected species can use.
; All five remain available in the case when four other actions fill the menu.
AppendPartyFieldHMs::
	ld e, 1
.loop
	ld a, [wNumFieldMoves]
	cp NUM_MOVES
	ret nc
	ld hl, wFieldMoves
	ld b, a
.find
	ld a, b
	and a
	jr z, .check
	ld a, [hli]
	cp e
	jr z, .next
	dec b
	jr .find
.check
	push hl
	push de
	call CheckPartyFieldAction
	pop de
	pop hl
	jr nz, .next
	ld [hl], e
	ld hl, wNumFieldMoves
	inc [hl]
	ld a, e
	cp 5 ; STRENGTH is longer than the default field action
	jr nz, .next
	inc hl
	ld a, [hl]
	cp 10
	jr c, .next
	ld [hl], 10
.next
	inc e
	ld a, e
	cp 3 ; unused Surf animation ID
	jr nz, .checkLast
	inc e
.checkLast
	ld a, e
	cp 7
	jr c, .loop
	ret

; Explicit party actions keep the nickname of the selected Pokémon. The
; original non-HM actions (Dig, Teleport, Softboiled) have no HM requirement.
CheckPartyFieldAction::
	ld a, e
	dec a
	cp 6
	jr nc, .other
	ld e, a
	ld d, 0
	ld hl, .moves
	add hl, de
	ld d, [hl]
	jp SelectedFieldHMUser
.other
	xor a
	ret
.moves
	db CUT, FLY, SURF, SURF, STRENGTH, FLASH

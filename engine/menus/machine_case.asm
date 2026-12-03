; SELECT changes the action in the bag. Shops and the PC use A to pick a copy.
BrowseMachineCase::
	ld a, 1
	jr OpenMachineCase
SelectCaseItemIfNeeded::
	ld a, [wcf91]
	cp TM_CASE
	jr z, .open
	and a
	ret
.open
	push de
	xor a
	call OpenMachineCase
	pop de
	push af
	ld a, e
	and a
	jr z, .pc
	call LoadScreenTilesFromBuffer1 ; the mart greeting behind the sale dialogue
	jr .restoreSprites
.pc
	call LoadScreenTilesFromBuffer2 ; the player's PC background
.restoreSprites
	call UpdateSprites
	pop af
	ret
OpenMachineCase:
	ld [wCaseBrowseMode], a
	xor a
	ld [wCaseFieldAction], a
	ld a, HM01 - 1
	ld [wCaseCursor], a
	ld d, 1
	call NextCaseMachine
	jr nc, .draw
	ld hl, .empty
	call PrintText
.cancel
	scf
	ret
.empty
	text "The case is empty."
	prompt
.draw
	call DrawMachineCard
.wait
	call DelayFrame
	call JoypadLowSensitivity
	ldh a, [hJoy5]
	bit BIT_B_BUTTON, a
	jr nz, .cancel
	bit BIT_A_BUTTON, a
	jp nz, .choose
	bit BIT_SELECT, a
	jr nz, .alternate
	ld d, -1
	and D_UP | D_LEFT
	jr nz, .step
	ldh a, [hJoy5]
	and D_DOWN | D_RIGHT
	jr z, .wait
	ld d, 1
.step
	call NextCaseMachine
	jr .draw
.alternate
	ld a, [wCaseBrowseMode]
	and a
	jr z, .wait
	ld a, [wCaseCursor]
	cp TM01
	jr c, .field
	ld a, $ff ; toss the selected TM, using the regular confirmation
	ld [wCaseFieldAction], a
	jr .choose
.field
	call CaseMoveNumber
	ld d, a
	call FindFieldHMUser
	jr z, .fieldReady
	ld hl, .unavailable
	call PrintText
	jr .draw
.fieldReady
	ld a, [wCaseCursor]
	sub HM01
	ld e, a
	ld d, 0
	ld hl, .actions
	add hl, de
	ld a, [hl]
	ld [wCaseFieldAction], a
	ld a, [wWhichPokemon]
	ld e, a
	ld hl, wPartySpecies
	add hl, de
	ld a, [hl]
	ld [wcf91], a
	and a
	ret
.actions
	db 1, 2, 4, 5, 6 ; start menu's field move IDs
.unavailable
	text "A badge and an"
	line "able #MON are"
	cont "needed for this HM."
	prompt
.choose
	ld a, [wCaseCursor]
	ld [wcf91], a
	ld [wd11e], a
	call GetItemName
	call CopyToStringBuffer
	call GetItemPrice
	ld a, [wCaseCursor]
	call CaseCountAddress
	ld a, [hli]
	and a
	ld a, 99
	jr nz, .max
	cp [hl]
	jr c, .max
	ld a, [hl]
.max
	ld [wMaxItemQuantity], a
	and a
	ret

; Walk in either direction, wrapping around and skipping unowned machines.
NextCaseMachine:
	ld a, [wCaseCursor]
	ld b, NUM_TM_HM
.loop
	add d
	cp TM01 + NUM_TMS
	jr c, .lower
	ld a, HM01
.lower
	cp HM01
	jr nc, .check
	ld a, TM01 + NUM_TMS - 1
.check
	ld c, a
	call CaseCountAddress
	ld a, [hli]
	or [hl]
	ld a, c
	jr nz, .found
	dec b
	jr nz, .loop
	scf
	ret
.found
	ld [wCaseCursor], a
	and a
	ret

CaseMoveNumber:
	ld a, [wCaseCursor]
	cp TM01
	jr nc, .tm
	add NUM_TM_HM
.tm
	sub TM01 - 1
	ld [wd11e], a
	predef TMToMove
	ld a, [wd11e]
	ret

DrawMachineCard:
	call ClearScreen
	call ClearSprites
	hlcoord 0, 0
	lb bc, 15, 18
	call TextBoxBorder
	hlcoord 2, 0
	ld de, .title
	call PlaceString
	ld a, [wCaseCursor]
	ld [wd11e], a
	call GetMachineName
	hlcoord 2, 2
	ld de, wcd6d
	call PlaceString
	call CaseMoveNumber
	push af
	call GetMoveName
	hlcoord 2, 4
	call PlaceString
	pop af
	dec a
	ld hl, Moves
	ld bc, MOVE_LENGTH
	call AddNTimes
	ld de, wPlayerMoveNum
	ld bc, MOVE_LENGTH
	ld a, BANK(Moves)
	call FarCopyData
	hlcoord 2, 6
	ld de, .type
	call PlaceString
	hlcoord 10, 6
	predef PrintMoveType
	hlcoord 2, 7
	ld de, .power
	call PlaceString
	hlcoord 10, 7
	ld de, wPlayerMovePower
	lb bc, 1, 3
	call PrintNumber
	hlcoord 2, 8
	ld de, .accuracy
	call PlaceString
	; Invert the move table's "n * 255 / 100" encoding exactly.
	ld a, [wPlayerMoveAccuracy]
	ld b, a
	ld c, 0
	ld hl, .accuracies
.findAccuracy
	ld a, [hli]
	cp b
	jr nc, .accuracyFound
	inc c
	jr .findAccuracy
.accuracyFound
	ld a, c
	ld [wCaseWorkByte], a
	hlcoord 10, 8
	ld de, wCaseWorkByte
	lb bc, 1, 3
	call PrintNumber
	hlcoord 2, 9
	ld de, .pp
	call PlaceString
	hlcoord 10, 9
	ld de, wPlayerMoveMaxPP
	lb bc, 1, 3
	call PrintNumber
	hlcoord 2, 11
	ld de, .copies
	call PlaceString
	ld a, [wCaseCursor]
	call CaseCountAddress
	ld d, h
	ld e, l
	hlcoord 8, 11
	lb bc, 2, 5
	call PrintNumber
	hlcoord 2, 13
	ld a, [wCaseBrowseMode]
	and a
	ld de, .pick
	jr z, .buttons
	ld de, .teach
	call PlaceString
	hlcoord 2, 14
	ld a, [wCaseCursor]
	cp TM01
	ld de, .field
	jr c, .buttons
	ld de, .toss
.buttons
	call PlaceString
	hlcoord 1, 17
	ld de, .browse
	jp PlaceString
.title db " TM CASE @"
.type db "TYPE@"
.power db "POWER@"
.accuracy db "ACC/100@"
.pp db "PP@"
.copies db "COPIES@"
.teach db "A: TEACH@"
.field db "SELECT: FIELD USE@"
.toss db "SELECT: TOSS@"
.pick db "A: CHOOSE@"
.browse db "UP/DN:BROWSE B:BACK@"
.accuracies
	FOR accuracy, 101
		db accuracy percent
	ENDR

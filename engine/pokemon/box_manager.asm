; Box names use the game's keyboard and ten-character nickname limit.
CurrentPCBoxLabel::
	ld a, [wCurrentBoxNum]
	and $7f
GetPCBoxLabel:
	push af
	ld a, BANK(sBoxNames)
	call SwitchSRAMBankAndLatchClockData
	call PCNamesMatchAdventure
	jr nz, .numbered
	pop af
	push af
	ld hl, sBoxNames
	call SkipFixedLengthTextEntries
	ld a, [hl]
	cp "@"
	jr z, .numbered
	and a
	jr z, .numbered
	ld de, wBoxNumString
	ld bc, NAME_LENGTH - 1
	call CopyData
	ld a, "@"
	ld [de], a
	pop af
	call PrepareRTCDataAndDisableSRAM
	scf ; custom label
	ret
.numbered
	call PrepareRTCDataAndDisableSRAM
	pop af
	ld hl, wBoxNumString
	ld [hl], "B"
	inc hl
	ld [hl], "O"
	inc hl
	ld [hl], "X"
	inc hl
	ld [hl], " "
	inc hl
	cp 9
	jr c, .units
	ld [hl], "1"
	inc hl
	sub 10
.units
	add "1"
	ld [hli], a
	ld [hl], "@"
	and a
	ret

PCNamesMatchAdventure:
	ld hl, wBoxNamesKey
	ld a, [hli]
	cp $42
	ret nz
	ld a, [hl]
	cp $4e
	ret nz
	ld hl, wPlayerID
	ld a, [sBoxNamesID]
	cp [hl]
	ret nz
	inc hl
	ld a, [sBoxNamesID + 1]
	cp [hl]
	ret

RenamePCBox::
	ld de, .title
	call ChoosePCBox
	ret c
	ld a, e
	ld [wPCDestBox], a
	ld a, [wUpdateSpritesEnabled]
	push af
	xor a
	ld [wUpdateSpritesEnabled], a
	ld a, NAME_BOX_SCREEN
	ld [wNamingScreenType], a
	ld de, wGymCityName ; private draft until the player confirms
	farcall EnterPCBoxName
	call ReloadMapSpriteTilePatterns
	pop af
	ld [wUpdateSpritesEnabled], a
	ld hl, wd730
	set 6, [hl] ; restore Bill's PC text mode after the keyboard
	ld a, [wGymCityName]
	cp "@"
	ret z
	ld hl, .confirm
	call PCConfirm
	ret nz
	ld a, BANK(sBoxNames)
	call SwitchSRAMBankAndLatchClockData
	call PCNamesMatchAdventure
	jr z, .initialized
	ld hl, sBoxNames
	ld bc, NUM_BOXES * NAME_LENGTH
	ld a, "@"
	call FillMemory
	ld hl, wPlayerID
	ld a, [hli]
	ld [sBoxNamesID], a
	ld a, [hl]
	ld [sBoxNamesID + 1], a
	ld hl, wBoxNamesKey
	ld [hl], $42
	inc hl
	ld [hl], $4e
.initialized
	ld a, [wPCDestBox]
	ld hl, sBoxNames
	call SkipFixedLengthTextEntries
	ld d, h
	ld e, l
	ld hl, wGymCityName
	ld bc, NAME_LENGTH
	call CopyData
	call PrepareRTCDataAndDisableSRAM
	farcall SavePCChanges
	ret
.title db "RENAME WHICH BOX?@"
.confirm
	text_ram wGymCityName
	text_start
	line "Use name and save?"
	done

ConfirmPCOverwrite::
	farcall CanSaveCatchBox
	ret z
	farcall ConfirmAdventureSave
	ret

PCConfirm:
	call PrintText
	call YesNoChoice
	ld a, [wCurrentMenuItem]
	and a
	ret nz
	jr ConfirmPCOverwrite

ChooseChangeBox::
	ld de, .title
	call ChoosePCBox
	ret c
	ld a, [wCurrentBoxNum]
	and $7f
	cp e
	jr z, .same
	and a
	ret
.same
	scf
	ret
.title db "CHANGE BOX@"

; E is the result, carry means cancel. Ten entries fit with room for a
; heading and navigation. Up/down traverses pages, left/right jumps a page.
ChoosePCBox:
	xor a
	ld [wPCPickingMon], a
	ld a, NUM_BOXES
	ld [wPCPickerCount], a
	ld a, [wCurrentBoxNum]
	and $7f
	jr PCSelection
ChoosePCMember:
	ld a, 1
	ld [wPCPickingMon], a
	ld de, .title
	xor a
	jr PCSelection
.title db "MOVE WHICH <PKMN>?@"

PCSelection:
	ld [wPCPickerIndex], a
	ld a, e
	ld [wPCPickerTitle], a
	ld a, d
	ld [wPCPickerTitle + 1], a
.draw
	call ClearScreen
	hlcoord 0, 0
	lb bc, 16, 18
	call TextBoxBorder
	ld hl, wPCPickerTitle
	ld e, [hl]
	inc hl
	ld d, [hl]
	hlcoord 1, 1
	call PlaceString
	ld a, [wPCPickerIndex]
	cp 10
	ld a, 0
	jr c, .page
	ld a, 10
.page
	ld [wPCPickerPage], a
	ld c, a
	hlcoord 2, 3
.row
	push bc
	push hl
	ld a, [wPCPickerIndex]
	cp c
	jr nz, .noArrow
	dec hl
	ld [hl], "▶"
	inc hl
.noArrow
	ld a, [wPCPickingMon]
	and a
	jr nz, .mon
	push bc
	push hl
	ld a, c
	call GetPCBoxLabel
	pop hl
	push hl
	ld de, wBoxNumString
	call PlaceString
	pop hl
	ld de, 12
	add hl, de
	pop bc
	push hl
	ld a, c
	call OpenPCBox
	ld a, [hl]
	call PrepareRTCDataAndDisableSRAM
	pop hl
	call .printCount
	inc hl
	ld de, .capacity
	call PlaceString
	jr .next
.mon
	push hl
	push bc
	ld a, [wPCSourceBox]
	call OpenPCBox
	ld bc, wBoxMonNicks - wBoxDataStart
	add hl, bc
	pop bc
	ld a, c
	call SkipFixedLengthTextEntries
	ld de, wBoxNumString
	ld bc, NAME_LENGTH - 1
	call CopyData
	ld a, "@"
	ld [de], a
	call PrepareRTCDataAndDisableSRAM
	pop hl
	ld de, wBoxNumString
	call PlaceString
.next
	pop hl
	ld de, SCREEN_WIDTH
	add hl, de
	pop bc
	inc c
	ld a, [wPCPickerCount]
	cp c
	jr z, .footer
	ld a, [wPCPickerPage]
	add 10
	cp c
	jr nz, .row
.footer
	hlcoord 2, 15
	ld de, .help
	call PlaceString
	call Delay3
.input
	call DelayFrame
	call JoypadLowSensitivity
	ldh a, [hJoy5]
	bit BIT_B_BUTTON, a
	jr nz, .cancel
	bit BIT_A_BUTTON, a
	jr nz, .choose
	ld b, a
	ld a, [wPCPickerIndex]
	bit BIT_D_DOWN, b
	jr nz, .down
	bit BIT_D_UP, b
	jr nz, .up
	bit BIT_D_LEFT, b
	jr nz, .left
	bit BIT_D_RIGHT, b
	jr z, .input
	add 10
	ld hl, wPCPickerCount
	cp [hl]
	jr c, .set
	ld a, [hl]
	dec a
	jr .set
.left
	sub 10
	jr nc, .set
	xor a
	jr .set
.down
	inc a
	ld hl, wPCPickerCount
	cp [hl]
	jr c, .set
	xor a
	jr .set
.up
	and a
	jr nz, .dec
	ld a, [wPCPickerCount]
.dec
	dec a
.set
	ld [wPCPickerIndex], a
	jp .draw
.cancel
	scf
	ret
.choose
	ld a, [wPCPickerIndex]
	ld e, a
	and a
	ret
.capacity db "/20@"
.help db "L/R PAGE  B BACK@"
.printCount
	ld [hl], " "
	cp 10
	jr c, .ones
	ld [hl], "1"
	sub 10
	cp 10
	jr c, .ones
	ld [hl], "2"
	sub 10
.ones
	inc hl
	add "0"
	ld [hl], a
	ret

; Open the live WRAM box or its SRAM counterpart. Before the first box
; switch all inactive boxes are logically empty regardless of SRAM contents.
OpenPCBox:
	ld e, a
	ld a, [wCurrentBoxNum]
	and $7f
	cp e
	ld hl, wBoxDataStart
	ret z
	ld hl, wCurrentBoxNum
	bit 7, [hl]
	ld hl, .empty
	ret z
	farcall IndexedBoxAddress
	ld a, d
	jp SwitchSRAMBankAndLatchClockData
.empty db 0, $ff

MoveBetweenBoxes::
	ld de, .from
	call ChoosePCBox
	ret c
	ld a, e
	ld [wPCSourceBox], a
	call OpenPCBox
	ld a, [hl]
	call PrepareRTCDataAndDisableSRAM
	and a
	ld hl, .empty
	jp z, PrintText
	cp MONS_PER_BOX + 1
	jp nc, PCInvalidBox
	ld [wPCPickerCount], a
	call ChoosePCMember
	ret c
	ld a, e
	ld [wPCMonSlot], a
	ld de, .to
	call ChoosePCBox
	ret c
	ld a, [wPCSourceBox]
	cp e
	ld hl, .same
	jp z, PrintText
	ld a, e
	ld [wPCDestBox], a
	call OpenPCBox
	ld a, [hl]
	call PrepareRTCDataAndDisableSRAM
	cp MONS_PER_BOX
	ld hl, .full
	jp nc, PrintText
	ld a, [wPCSourceBox]
	call OpenPCBox
	ld bc, wBoxMonNicks - wBoxDataStart
	add hl, bc
	ld a, [wPCMonSlot]
	call SkipFixedLengthTextEntries
	ld de, wGymCityName
	ld bc, NAME_LENGTH - 1
	call CopyData
	ld a, "@"
	ld [de], a
	call PrepareRTCDataAndDisableSRAM
	ld a, [wPCDestBox]
	call GetPCBoxLabel
	ld hl, .confirm
	call PCConfirm
	ret nz
	ld hl, wCurrentBoxNum
	bit 7, [hl]
	jr nz, .ready
	farcall EmptyAllSRAMBoxes
	ld hl, wCurrentBoxNum
	set 7, [hl]
.ready
	call PreparePCBoxMove
	ld a, 1
	ld [wPCMovePrepared], a
	farcall SavePCChanges
	ld hl, .done
	jp PrintText
.from db "MOVE FROM BOX@"
.to db "MOVE TO BOX@"
.empty
	text "That BOX is empty."
	prompt
.same
	text "It's already in"
	line "that BOX."
	prompt
.full
	text "That BOX is full."
	prompt
.confirm
	text "Move @"
	text_ram wGymCityName
	text_start
	line "to @"
	text_ram wBoxNumString
	text " and"
	cont "save?"
	done
.done
	text "<PKMN> moved!"
	prompt
PCInvalidBox:
	ld hl, .invalid
	jp PrintText
.invalid
	text "Can't read BOX."
	prompt

; Both complete after-images fit in spare SRAM bank 1. A four-byte marker
; publishes them after the ordinary adventure save has reached SRAM. Replaying
; the images is idempotent, including when a reset interrupts the replay itself.
PreparePCBoxMove:
	ld a, 1
	call SwitchSRAMBankAndLatchClockData
	xor a
	ld [sMoveMarker], a
	ld a, [wPCSourceBox]
	ld [sMoveSource], a
	ld de, sMoveSourceImage
	call StagePCBox
	ld a, [wPCDestBox]
	ld [sMoveDest], a
	ld de, sMoveDestImage
	call StagePCBox
	ld hl, wPlayerID
	ld a, [hli]
	ld [sMoveTrainerID], a
	ld a, [hl]
	ld [sMoveTrainerID + 1], a

	ld hl, sMoveSourceImage + 1 ; species list
	ld bc, 1
	call TransferBoxField
	ld hl, sMoveSourceImage + (wBoxMons - wBoxDataStart)
	ld bc, BOXMON_STRUCT_LENGTH
	call TransferBoxField
	ld hl, sMoveSourceImage + (wBoxMonOT - wBoxDataStart)
	ld bc, NAME_LENGTH
	call TransferBoxField
	ld hl, sMoveSourceImage + (wBoxMonNicks - wBoxDataStart)
	ld bc, NAME_LENGTH
	call TransferBoxField
	ld hl, sMoveSourceImage
	dec [hl]
	call .terminateList
	ld hl, sMoveDestImage
	inc [hl]
	call .terminateList
	xor a
	ld [sMoveChecksum], a
	call MoveImageSum
	cpl
	inc a
	ld [sMoveChecksum], a
	jp PrepareRTCDataAndDisableSRAM
.terminateList
	ld c, [hl]
	ld b, 0
	inc hl
	add hl, bc
	ld [hl], $ff
	ret

; Move one fixed-width field and shift only occupied slots in the source.
TransferBoxField:
	push hl
	ld de, sMoveDestImage - sMoveSourceImage
	add hl, de
	ld a, [sMoveDestImage]
	call AddNTimes
	ld d, h
	ld e, l
	pop hl
	ld a, [wPCMonSlot]
	call AddNTimes
	push hl
	push bc
	call CopyData
	pop bc
	pop hl
	ld d, h
	ld e, l
	add hl, bc
	ld a, [wPCMonSlot]
	cpl
	push hl
	ld hl, sMoveSourceImage
	add [hl] ; count - 1 - removed index
	pop hl
	ret z
.shift
	push af
	push bc
	call CopyData
	pop bc
	pop af
	dec a
	jr nz, .shift
	ret

StagePCBox:
	; DE = destination in bank 1, A = box index
	push de
	ld e, a
	ld a, [wCurrentBoxNum]
	and $7f
	cp e
	jr nz, .inactive
	ld hl, wBoxDataStart
	pop de
	ld bc, wBoxDataEnd - wBoxDataStart
	jp CopyData
.inactive
	farcall IndexedBoxAddress
	ld b, d
	ld c, 1
	pop de
	jr CopyBoxAcrossBanks

; HL in bank B -> DE in bank C. This never borrows map, party or box WRAM.
CopyBoxAcrossBanks:
	ld a, b
	ld [wPCPickerIndex], a
	ld a, c
	ld [wPCPickerPage], a
	ld bc, wBoxDataEnd - wBoxDataStart
.loop
	ld a, [wPCPickerIndex]
	ld [MBC1SRamBank], a
	ld a, [hli]
	push af
	ld a, [wPCPickerPage]
	ld [MBC1SRamBank], a
	pop af
	ld [de], a
	inc de
	dec bc
	ld a, b
	or c
	jr nz, .loop
	ret

CommitPCBoxMove::
	; Bank 1 is open, and sCurBoxData now contains the saved active box.
	ld hl, sMoveMarker + 1
	ld [hl], $4f
	inc hl
	ld [hl], $58
	inc hl
	ld [hl], $31
	ld a, $42
	ld [sMoveMarker], a
	call ReplayPCBoxMove
	ld hl, sCurBoxData
	ld de, wBoxDataStart
	ld bc, wBoxDataEnd - wBoxDataStart
	jp CopyData

RecoverPCBoxMove::
	ld a, 1
	call SwitchSRAMBankAndLatchClockData
	ld hl, sMoveMarker
	ld de, .marker
	ld b, 4
.check
	ld a, [de]
	inc de
	cp [hl]
	jr nz, .done
	inc hl
	dec b
	jr nz, .check
	ld hl, sMainData + (wPlayerID - wMainDataStart)
	ld a, [sMoveTrainerID]
	cp [hl]
	jr nz, .done
	inc hl
	ld a, [sMoveTrainerID + 1]
	cp [hl]
	jr nz, .done
	ld a, [sMoveSource]
	cp NUM_BOXES
	jr nc, .done
	ld hl, sMoveDest
	cp [hl]
	jr z, .done
	ld a, [hl]
	cp NUM_BOXES
	jr nc, .done
	call MoveImageSum
	and a
	call z, ReplayPCBoxMove
.done
	jp PrepareRTCDataAndDisableSRAM
.marker db $42, $4f, $58, $31

MoveImageSum:
	ld hl, sMoveSource
	ld bc, sMoveImagesEnd - sMoveSource
	ld d, 0
.loop
	ld a, [hli]
	add d
	ld d, a
	dec bc
	ld a, b
	or c
	jr nz, .loop
	ld a, d
	ret

ReplayPCBoxMove:
	ld hl, sMoveSourceImage
	ld a, [sMoveSource]
	call StoreMoveImage
	ld hl, sMoveDestImage
	ld a, [sMoveDest]
	call StoreMoveImage
	farcall RefreshMainSaveChecksum
	xor a
	ld [sMoveMarker], a
	ret

StoreMoveImage:
	ld e, a
	ld a, [sMainData + (wCurrentBoxNum - wMainDataStart)]
	and $7f
	cp e
	jr nz, .inactive
	ld de, sCurBoxData
	ld bc, wBoxDataEnd - wBoxDataStart
	jp CopyData
.inactive
	push hl
	farcall IndexedBoxAddress
	ld c, d
	ld b, 1
	ld d, h
	ld e, l
	pop hl
	call CopyBoxAcrossBanks
	farcall RefreshPCBankChecksums
	ld a, 1
	ld [MBC1SRamBank], a
	ret

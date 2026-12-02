; Refresh the companion after a map load, menu, battle, or party change.
; Carry means the visible companion is the player's original Pikachu.
SyncPartyFollower::
	ld a, [wPartyCount]
	cp PARTY_LENGTH + 1
	jr nc, .noFollower
	ld b, a
	ld c, 0
	ld hl, wPartyMon1
.scan
	ld a, c
	cp b
	jr z, .noFollower
	ld a, [hli] ; species, followed by big-endian current HP
	ld d, a
	ld a, [hli]
	or [hl]
	jr z, .next
	ld a, d
	and a
	jr z, .next
	cp NUM_POKEMON_INDEXES + 1
	jr nc, .next
	ld a, [wFollowerSpecies]
	cp d
	jr z, .found
	push hl
	ld e, d
	ld d, 0
	ld hl, PokedexOrder - 1
	add hl, de
	ld a, BANK(PokedexOrder)
	call GetFarByte
	ld d, e
	pop hl
	and a ; internal species IDs include gaps
	jr nz, .changed
.next
	ld de, wPartyMon2 - wPartyMon1 - 2
	add hl, de
	inc c
	jr .scan

.changed
	ld [wFollowerDex], a
	ld a, d
	ld [wFollowerSpecies], a
	push bc
	farcall ReloadFollowerTiles
	pop bc
	ldh a, [rOBP0]
	cpl
	ld [wLastOBP0], a
.found
	ld a, c
	ld [wFollowerPartySlot], a
	ld a, [wFollowerSpecies]
	cp PIKACHU
	jr nz, .ordinaryFollower
	ld a, [wWhichPokemon]
	push af
	ld a, c
	ld [wWhichPokemon], a
	call IsThisPartymonStarterPikachu_Party
	pop bc
	ld a, b
	ld [wWhichPokemon], a
	ret c
.ordinaryFollower
	; Switching companions also releases Pikachu from a map-specific pose.
	call EnablePikachuFollowingPlayer
	and a
	ret
.noFollower
	xor a
	ld [wFollowerSpecies], a
	ld [wFollowerDex], a
	jr .ordinaryFollower

IsStarterPikachuFollowing::
	ld a, [wd472]
	rlca ; bit 7 is set only for the active starter
	ret

TalkToPartyFollower::
	call IsStarterPikachuFollowing
	jp c, TalkToPikachu
	ld a, [wFollowerPartySlot]
	ld hl, wPartyMonNicks
	call GetPartyMonName
	ld hl, .text
	call PrintText
	ld a, [wFollowerSpecies]
	call PlayCry
	call WaitForSoundToFinish
	jp WaitForTextScrollButtonPress
.text
	text_ram wcd6d
	text_start
	line "is keeping pace!"
	done

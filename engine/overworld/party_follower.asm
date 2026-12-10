; Refresh the companion after a map load, menu, battle, or party change.
; Carry means the visible companion is the player's original Pikachu.
SyncPartyFollower::
	ld a, [wPreferredFollowerSlot]
	cp FOLLOWER_NONE
	jp z, .noFollower
	ld a, [wPartyCount]
	cp PARTY_LENGTH + 1
	jp nc, .noFollower
	ld b, a
	ld a, [wPreferredFollowerSlot]
	dec a
	cp b ; also rejects automatic mode ($ff after decrement)
	jr nc, .fromLead
	ld c, a
	push bc
	ld hl, wPartyMon1
	ld bc, wPartyMon2 - wPartyMon1
	call AddNTimes
	pop bc
	call .eligibleDex
	; A manually chosen companion waits until healed. Only AUTO scans the party.
	jr z, .noFollower
	jr .haveFollower
.fromLead
	ld c, 0
	ld hl, wPartyMon1
.scan
	ld a, c
	cp b
	jr z, .noFollower
	call .eligibleDex
	jr nz, .haveFollower
	ld de, wPartyMon2 - wPartyMon1
	add hl, de
	inc c
	jr .scan

.haveFollower
	ld e, a
	push bc
	ld bc, wPartyMon1DVs - wPartyMon1
	add hl, bc
	call IsShinyDVs
	pop bc
	ld a, 0
	jr nz, .checkColor
	inc a
.checkColor
	ld hl, wFollowerShiny
	cp [hl]
	jr z, .checkSpecies
	ld [hl], a
	ldh a, [rOBP0]
	cpl
	ld [wLastOBP0], a
.checkSpecies
	ld a, [wFollowerSpecies]
	cp d
	jr z, .found
	ld a, e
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
	ld [wFollowerShiny], a
	dec a
	ld [wFollowerPartySlot], a
	ld [wSpritePikachuStateData1ImageIndex], a
	jr .ordinaryFollower

; HL points to a party member. Return its species in D and dex number in A,
; or Z if it cannot follow. Preserve the party pointer and loop counters.
.eligibleDex
	ld d, [hl]
	inc hl
	ld a, [hli]
	or [hl]
	dec hl
	dec hl
	ret z
	ld a, d
	and a
	ret z
	cp NUM_POKEMON_INDEXES + 1
	jr nc, .invalid
	ld a, [wFollowerSpecies]
	cp d
	ld a, [wFollowerDex]
	jr z, .checkDex
	push hl
	ld e, d
	ld d, 0
	ld hl, PokedexOrder - 1
	add hl, de
	ld a, BANK(PokedexOrder)
	call GetFarByte
	ld d, e
	pop hl
.checkDex
	and a ; internal species IDs include gaps
	ret
.invalid
	xor a
	ret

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
	farcall PrintFollowerReaction
	ld a, [wFollowerSpecies]
	call PlayCry
	call WaitForSoundToFinish
	jp WaitForTextScrollButtonPress

; The five lists use the game's loaded land/surf tables and the same three rod
; tables as FishingInit. Duplicate encounter slots count once in each list,
; and each species counts once toward the location total across all methods.
DEF HERE_METHODS EQU 5
DEF HERE_LIST_SIZE EQU 11

ShowPokedexHere::
	call BuildHereLists
	ld a, [wHereTotal]
	and a
	jr z, .draw
	ld a, HERE_METHODS - 1
	ld [wHereMethod], a
	ld d, 1
	call NextHereMethod
.draw
	call DrawHerePage
.wait
	call DelayFrame
	call JoypadLowSensitivity
	ldh a, [hJoy5]
	bit BIT_B_BUTTON, a
	ret nz
	ld d, 1
	and D_RIGHT | D_DOWN
	jr nz, .step
	ldh a, [hJoy5]
	and D_LEFT | D_UP
	jr z, .wait
	ld d, -1
.step
	ld a, [wHereTotal]
	and a
	jr z, .wait
	call NextHereMethod
	jr .draw

NextHereMethod:
	ld a, [wHereMethod]
	add d
	cp $ff
	jr nz, .forward
	ld a, HERE_METHODS - 1
.forward
	cp HERE_METHODS
	jr c, .index
	xor a
.index
	ld [wHereMethod], a
	push de
	call HereListPointer
	pop de
	ld a, [hl]
	and a
	jr z, NextHereMethod
	ret

HereListPointer:
	ld hl, wHereLists
	ld bc, HERE_LIST_SIZE
	jp AddNTimes

BuildHereLists::
	ld hl, wHereStart
	ld bc, wHereEnd - wHereStart
	xor a
	call FillMemory
	ld a, [wGrassRate]
	and a
	jr z, .surf
	ld hl, wGrassMons + 1
	ld de, wHereLists
	call .tenSlots
.surf
	ld a, [wWaterRate]
	and a
	jr z, .rods
	ld hl, wWaterMons + 1
	ld de, wHereLists + HERE_LIST_SIZE
	call .tenSlots
.rods
	; Route 4 has an unused Super Rod row but no shore facing a walkable tile.
	ld a, [wCurMap]
	cp ROUTE_4
	ret z
	ld hl, SuperRodFishingSlots
	ld a, [wCurMap]
	ld c, a
.findSuper
	ld a, BANK(SuperRodFishingSlots)
	call GetFarByte
	cp $ff
	jr z, .otherShore
	cp c
	jr z, .super
	ld de, 9
	add hl, de
	jr .findSuper
.super
	inc hl
	ld de, wHereLists + HERE_LIST_SIZE * 4
	lb bc, 4, BANK(SuperRodFishingSlots)
	call .farSlots
	jr .commonRods
.otherShore
	; Fishable maps without a Super Rod entry. The original first two rods
	; only test the facing tile, including indoor water and ship shore tiles.
	ld hl, .otherFishingMaps
	ld de, 1
	ld a, [wCurMap]
	call IsInArray
	ret nc
.commonRods
	ld hl, OldRodMons + 1
	ld de, wHereLists + HERE_LIST_SIZE * 2
	lb bc, 2, BANK(OldRodMons)
	call .farSlots
	ld hl, GoodRodMons + 1
	ld de, wHereLists + HERE_LIST_SIZE * 3
	lb bc, 2, BANK(GoodRodMons)
.farSlots
	ld a, c
	call GetFarByte
	call AddHereSpecies
	inc hl
	inc hl
	dec b
	jr nz, .farSlots
	ret
.tenSlots
	ld b, 10
.localSlot
	ld a, [hli]
	call AddHereSpecies
	inc hl
	dec b
	jr nz, .localSlot
	ret
.otherFishingMaps
	db CERULEAN_GYM, LORELEIS_ROOM, ROUTE_14, ROUTE_16
	db SS_ANNE_1F, SS_ANNE_2F, SS_ANNE_BOW, -1

AddHereSpecies:
	push hl
	push de
	push bc
	ld l, e
	ld h, d
	ld e, a
.scan
	ld a, [hli]
	cp e
	jr z, .done
	and a
	jr nz, .scan
	dec hl
	ld [hl], e
	ld hl, PokedexOrder - 1
	ld d, 0
	add hl, de
	ld a, BANK(PokedexOrder)
	call GetFarByte
	dec a
	ld c, a
	push bc
	ld hl, wHereDistinct
	ld b, FLAG_TEST
	predef FlagActionPredef
	ld a, c
	pop bc
	and a
	jr nz, .done
	push bc
	ld hl, wHereDistinct
	ld b, FLAG_SET
	predef FlagActionPredef
	pop bc
	ld hl, wHereTotal
	inc [hl]
	ld hl, wPokedexOwned
	ld b, FLAG_TEST
	predef FlagActionPredef
	ld a, c
	and a
	jr z, .done
	ld hl, wHereOwned
	inc [hl]
.done
	pop bc
	pop de
	pop hl
	ret

DrawHerePage:
	xor a
	ldh [hAutoBGTransferEnabled], a
	call ClearScreen
	call DrawHereMapName
	hlcoord 1, 3
	ld de, .caught
	call PlaceString
	hlcoord 8, 3
	ld de, wHereOwned
	lb bc, 1, 2
	call PrintNumber
	hlcoord 10, 3
	ld [hl], "/"
	inc hl
	ld de, wHereTotal
	lb bc, LEFT_ALIGN | 1, 2
	call PrintNumber
	ld a, [wHereTotal]
	and a
	jr z, .empty
	ld a, [wHereMethod]
	add a
	ld e, a
	ld d, 0
	ld hl, .names
	add hl, de
	ld a, [hli]
	ld d, [hl]
	ld e, a
	ld a, [wHereMethod]
	and a
	jr nz, .method
	ld a, [wCurMapTileset]
	cp OVERWORLD
	jr z, .method
	cp FOREST
	jr z, .method
	cp PLATEAU
	jr z, .method
	ld de, .foot
.method
	hlcoord 1, 5
	call PlaceString
	ld a, [wHereMethod]
	call HereListPointer
	ld de, wTileMap + 7 * SCREEN_WIDTH + 1
.row
	ld a, [hli]
	and a
	jr z, .controls
	push hl
	push de
	ld [wd11e], a
	ld e, a
	ld d, 0
	ld hl, PokedexOrder - 1
	add hl, de
	ld a, BANK(PokedexOrder)
	call GetFarByte
	dec a
	ld c, a
	ld b, FLAG_TEST
	ld hl, wPokedexOwned
	predef FlagActionPredef
	pop hl
	ld a, c
	and a
	jr z, .name
	ld [hl], $72 ; owned Poké Ball icon
.name
	push hl
	inc hl
	inc hl
	push hl
	call GetMonName
	pop hl
	call PlaceString
	pop hl
	ld de, SCREEN_WIDTH
	add hl, de
	ld d, h
	ld e, l
	pop hl
	jr .row
.empty
	hlcoord 1, 8
	ld de, .noEncounters
	call PlaceString
.controls
	hlcoord 1, 17
	ld de, .buttons
	ld a, [wHereTotal]
	and a
	jr nz, .footer
	ld de, .back
.footer
	call PlaceString
	ld a, 1
	ldh [hAutoBGTransferEnabled], a
	jp Delay3

.names dw .grass, .surf, .old, .good, .super
.grass db "GRASS@"
.foot  db "ON FOOT@"
.surf  db "SURF@"
.old   db "OLD ROD@"
.good  db "GOOD ROD@"
.super db "SUPER ROD@"
.caught db "CAUGHT@"
.noEncounters db "No wild encounters@"
.buttons db "L/R METHOD  B BACK@"
.back db "B BACK@"

; The Town Map groups floors and Safari areas. Show the actual encounter map
; when two floors in the same landmark can have different checklists.
DrawHereMapName:
	ld a, [wCurMap]
	ld hl, .locations
	ld de, 3
	call IsInArray
	jr nc, .townMap
	inc hl
	ld a, [hli]
	ld d, [hl]
	ld e, a
	hlcoord 1, 1
	jp PlaceString
.townMap
	farjp DrawHereLocationName
.locations
	dbw MT_MOON_1F, .MT_MOON_1F
	dbw MT_MOON_B1F, .MT_MOON_B1F
	dbw MT_MOON_B2F, .MT_MOON_B2F
	dbw ROCK_TUNNEL_1F, .ROCK_TUNNEL_1F
	dbw VICTORY_ROAD_1F, .VICTORY_ROAD_1F
	dbw POKEMON_TOWER_1F, .POKEMON_TOWER_1F
	dbw POKEMON_TOWER_2F, .POKEMON_TOWER_2F
	dbw POKEMON_TOWER_3F, .POKEMON_TOWER_3F
	dbw POKEMON_TOWER_4F, .POKEMON_TOWER_4F
	dbw POKEMON_TOWER_5F, .POKEMON_TOWER_5F
	dbw POKEMON_TOWER_6F, .POKEMON_TOWER_6F
	dbw POKEMON_TOWER_7F, .POKEMON_TOWER_7F
	dbw SEAFOAM_ISLANDS_B1F, .SEAFOAM_ISLANDS_B1F
	dbw SEAFOAM_ISLANDS_B2F, .SEAFOAM_ISLANDS_B2F
	dbw SEAFOAM_ISLANDS_B3F, .SEAFOAM_ISLANDS_B3F
	dbw SEAFOAM_ISLANDS_B4F, .SEAFOAM_ISLANDS_B4F
	dbw POKEMON_MANSION_1F, .POKEMON_MANSION_1F
	dbw SEAFOAM_ISLANDS_1F, .SEAFOAM_ISLANDS_1F
	dbw VICTORY_ROAD_2F, .VICTORY_ROAD_2F
	dbw VICTORY_ROAD_3F, .VICTORY_ROAD_3F
	dbw POKEMON_MANSION_2F, .POKEMON_MANSION_2F
	dbw POKEMON_MANSION_3F, .POKEMON_MANSION_3F
	dbw POKEMON_MANSION_B1F, .POKEMON_MANSION_B1F
	dbw CERULEAN_CAVE_2F, .CERULEAN_CAVE_2F
	dbw CERULEAN_CAVE_B1F, .CERULEAN_CAVE_B1F
	dbw CERULEAN_CAVE_1F, .CERULEAN_CAVE_1F
	dbw ROCK_TUNNEL_B1F, .ROCK_TUNNEL_B1F
	dbw SAFARI_ZONE_EAST, .SAFARI_ZONE_EAST
	dbw SAFARI_ZONE_NORTH, .SAFARI_ZONE_NORTH
	dbw SAFARI_ZONE_WEST, .SAFARI_ZONE_WEST
	dbw SAFARI_ZONE_CENTER, .SAFARI_ZONE_CENTER
	dbw CERULEAN_GYM, .CERULEAN_GYM
	dbw LORELEIS_ROOM, .LORELEIS_ROOM
	dbw SS_ANNE_1F, .SS_ANNE_1F
	dbw SS_ANNE_2F, .SS_ANNE_2F
	dbw SS_ANNE_BOW, .SS_ANNE_BOW
	dbw VERMILION_DOCK, .VERMILION_DOCK
	db -1
.MT_MOON_1F db "MT.MOON 1F@"
.MT_MOON_B1F db "MT.MOON B1F@"
.MT_MOON_B2F db "MT.MOON B2F@"
.ROCK_TUNNEL_1F db "ROCK TUNNEL 1F@"
.VICTORY_ROAD_1F db "VICTORY ROAD 1F@"
.POKEMON_TOWER_1F db "#MON TOWER 1F@"
.POKEMON_TOWER_2F db "#MON TOWER 2F@"
.POKEMON_TOWER_3F db "#MON TOWER 3F@"
.POKEMON_TOWER_4F db "#MON TOWER 4F@"
.POKEMON_TOWER_5F db "#MON TOWER 5F@"
.POKEMON_TOWER_6F db "#MON TOWER 6F@"
.POKEMON_TOWER_7F db "#MON TOWER 7F@"
.SEAFOAM_ISLANDS_B1F db "SEAFOAM B1F@"
.SEAFOAM_ISLANDS_B2F db "SEAFOAM B2F@"
.SEAFOAM_ISLANDS_B3F db "SEAFOAM B3F@"
.SEAFOAM_ISLANDS_B4F db "SEAFOAM B4F@"
.POKEMON_MANSION_1F db "MANSION 1F@"
.SEAFOAM_ISLANDS_1F db "SEAFOAM 1F@"
.VICTORY_ROAD_2F db "VICTORY ROAD 2F@"
.VICTORY_ROAD_3F db "VICTORY ROAD 3F@"
.POKEMON_MANSION_2F db "MANSION 2F@"
.POKEMON_MANSION_3F db "MANSION 3F@"
.POKEMON_MANSION_B1F db "MANSION B1F@"
.CERULEAN_CAVE_2F db "CERULEAN CAVE 2F@"
.CERULEAN_CAVE_B1F db "CERULEAN CAVE B1F@"
.CERULEAN_CAVE_1F db "CERULEAN CAVE 1F@"
.ROCK_TUNNEL_B1F db "ROCK TUNNEL B1F@"
.SAFARI_ZONE_EAST db "SAFARI ZONE EAST@"
.SAFARI_ZONE_NORTH db "SAFARI ZONE NORTH@"
.SAFARI_ZONE_WEST db "SAFARI ZONE WEST@"
.SAFARI_ZONE_CENTER db "SAFARI ZONE CENTER@"
.CERULEAN_GYM db "CERULEAN GYM@"
.LORELEIS_ROOM db "LORELEI's ROOM@"
.SS_ANNE_1F db "S.S.ANNE 1F@"
.SS_ANNE_2F db "S.S.ANNE 2F@"
.SS_ANNE_BOW db "S.S.ANNE BOW@"
.VERMILION_DOCK db "VERMILION DOCK@"

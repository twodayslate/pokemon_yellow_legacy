// SameBoy executes the actual ROM. Only the cartridge NOR bus is simulated.
// No device I/O. Forward command writes to the MBC too (e.g. RAM bank selects).
#define GB_INTERNAL
#include "Core/gb.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { CAP = 0x400000, FIRST = 0x3e0000, SECTOR = 0x10000 };
static GB_gameboy_t *gb;
static uint8_t *rom;
static unsigned phase, id_mode, busy, busy_at, busy_value, writes, fault, cut,
    wrong, unsafe;
static unsigned marker_count, erased, programs, unlocks, sram_writes, rom_size;
static unsigned frames_run, mask_start, measuring, masked_frames, music_ticks;
static unsigned erase_busy_reads = 4, busy_muted, dot_writes, resumed_notes;
static unsigned bank = 1;
static uint32_t pixels[160 * 144];
static uint32_t color(GB_gameboy_t *g, uint8_t r, uint8_t green, uint8_t b) {
  (void)g;
  return (uint32_t)r << 16 | (uint32_t)green << 8 | b;
}
static uint8_t on_read(GB_gameboy_t *g, uint16_t a, uint8_t value) {
  (void)g;
  if (measuring && bank == 2 && a == 0x50af)
    music_ticks++;  // Audio1_UpdateMusic in the verified Followers release
  if (a >= 0x8000)
    return value;
  if (busy) {
    unsigned at = a < 0x4000 ? a : bank * 0x4000u + a - 0x4000;
    if (at != busy_at)
      unsafe++;
    busy--;
    return (busy_value ^ 0x80) ^ (busy & 1 ? 0x40 : 0);
  }
  if (id_mode) {
    if (a == 0)
      return wrong ? 4 : 1;
    if (a == 2)
      return 0x7e;
    if (a == 0x1c)
      return 0x1a;
    return 0;
  }
  return value;
}
static bool on_write(GB_gameboy_t *g, uint16_t a, uint8_t v) {
  if (a == 0xffff && bank == 127) {
    if (v == 0 && (GB_read_memory(g, 0xffff) & 1)) {
      measuring = 1;
      mask_start = frames_run;
      music_ticks = busy_muted = dot_writes = resumed_notes = 0;
    }
    else if (measuring && (v & 1)) {
      masked_frames = frames_run - mask_start;
      measuring = 0;
    }
  }
  if (measuring && busy && a == 0xff25 && v == 0)
    busy_muted++;
  if (measuring && busy_muted && !busy &&
      (a == 0xff13 || a == 0xff18 || a == 0xff1d) && GB_read_memory(g, 0xff25))
    resumed_notes++;
  if (measuring && (a & 0xfbff) >= 0x99c7 && (a & 0xfbff) <= 0x99c9)
    dot_writes++;
  if (a >= 0xa000 && a < 0xc000)
    sram_writes++;
  if (a >= 0x8000)
    return true;
  if (a >= 0x2000 && a < 0x3000)
    bank = v;
  if (cut)
    return true;
  if (a == 0xaaa && v == 0xaa)
    unlocks++;
  if (phase == 3 || phase == 6) {
    unsigned at = bank * 0x4000u + (a & 0x3fff);
    if (at < FIRST || at >= rom_size || a < 0x4000 ||
        (phase == 6 && v != 0x30)) {
      fprintf(stderr, "illegal NOR write at %x\n", at);
      abort();
    }
    int erase = phase == 6;
    phase = 0;
    if (++writes == fault) {
      // Torn operation: only part of the requested bits/sector changed.
      if (erase)
        memset(rom + (at & ~(SECTOR - 1)), 0xff, SECTOR / 3);
      else
        rom[at] &= v | 0x55;
      cut = 1;
      return true;
    }
    if (erase) {
      memset(rom + (at & ~(SECTOR - 1)), 0xff, SECTOR);
      erased++;
    } else {
      rom[at] &= v;
      programs++;
      if ((at & 0xffff) == 0x8008 && v == 0xa5)
        marker_count++;
    }
    busy_value = erase ? 255 : v;
    busy_at = at;
    busy = erase ? erase_busy_reads : 4;
    return true;
  }
  if (a == 0 && v == 0xf0) {
    id_mode = 0;
    phase = 0;
    return true;
  }
  switch (phase) {
  case 0:
    phase = (a == 0xaaa && v == 0xaa);
    break;
  case 1:
    phase = (a == 0x555 && v == 0x55) ? 2 : 0;
    break;
  case 2:
    phase = 0;
    if (a == 0xaaa) {
      if (v == 0x90)
        id_mode = 1;
      if (v == 0x80)
        phase = 4;
      if (v == 0xa0)
        phase = 3;
    }
    break;
  case 4:
    phase = (a == 0xaaa && v == 0xaa) ? 5 : 0;
    break;
  case 5:
    phase = (a == 0x555 && v == 0x55) ? 6 : 0;
    break;
  }
  return true;
}
void start_as(const uint8_t *image, const char *boot, const uint8_t *sram,
              unsigned monochrome, unsigned capacity) {
  if (capacity != CAP && capacity != CAP / 2)
    abort();
  rom_size = capacity;
  gb = GB_init(GB_alloc(), monochrome ? GB_MODEL_DMG_B : GB_MODEL_CGB_E);
  GB_set_rgb_encode_callback(gb, color);
  GB_set_pixels_output(gb, pixels);
  GB_load_rom_from_buffer(gb, image, rom_size);
  if (GB_load_boot_rom(gb, boot))
    abort();
  size_t size;
  rom = GB_get_direct_access(gb, GB_DIRECT_ACCESS_ROM, &size, NULL);
  if (size != rom_size)
    abort();
  uint8_t *ram =
      GB_get_direct_access(gb, GB_DIRECT_ACCESS_CART_RAM, &size, NULL);
  if (size != 32768)
    abort();
  memcpy(ram, sram, size);
  phase = id_mode = busy = writes = fault = cut = wrong = unsafe = 0;
  marker_count = erased = programs = unlocks = sram_writes = 0;
  measuring = masked_frames = music_ticks = frames_run = busy_muted = dot_writes = 0;
  erase_busy_reads = 4;
  bank = 1;
  GB_set_turbo_mode(gb, true, false);
  GB_set_read_memory_callback(gb, on_read);
  GB_set_write_memory_callback(gb, on_write);
}
void start(const uint8_t *image, const char *boot, const uint8_t *sram) {
  start_as(image, boot, sram, 0, CAP);
}
void stop(void) {
  GB_free(gb);
  free(gb);
  gb = NULL;
}
void frames(unsigned n) {
  while (n-- && !cut) {
    GB_run_frame(gb);
    frames_run++;
  }
}
void slow_erase(unsigned reads) { erase_busy_reads = reads; }
void key(unsigned k, int v) { GB_set_key_state(gb, k, v); }
unsigned peek(unsigned a) { return GB_read_memory(gb, a); }
unsigned vram(unsigned a) {
  const uint8_t *tiles = GB_get_direct_access(gb, GB_DIRECT_ACCESS_VRAM, NULL, NULL);
  return tiles[a - 0x8000];
}
void poke(unsigned a, unsigned v) { GB_write_memory(gb, a, v); }
void dump_rom(uint8_t *p) {
  memcpy(p, rom, rom_size);
  memset(p + rom_size, 0xff, CAP - rom_size);
}
void dump_ram(uint8_t *p) {
  memcpy(p, GB_get_direct_access(gb, GB_DIRECT_ACCESS_CART_RAM, NULL, NULL),
         32768);
}
void set_ram(const uint8_t *p) {
  memcpy(GB_get_direct_access(gb, GB_DIRECT_ACCESS_CART_RAM, NULL, NULL), p,
         32768);
}
void set_fault(unsigned n) { fault = n; }
void bad_chip(void) { wrong = 1; }
unsigned run_until(unsigned until, unsigned max) {
  GB_registers_t *r = GB_get_registers(gb);
  while (max-- && r->pc != until && !cut)
    GB_run(gb);
  return r->pc;
}
unsigned stat(unsigned i) {
  unsigned s[] = {writes,
                  cut,
                  unsafe,
                  marker_count,
                  erased,
                  programs,
                  GB_get_registers(gb)->pc,
                  unlocks,
                  sram_writes, masked_frames, music_ticks, busy_muted, dot_writes,
                  resumed_notes, busy};
  return s[i];
}
// Test a transaction entry in isolation after a *real* Color bootstrap.
unsigned invoke(unsigned selected_bank, unsigned where, unsigned max,
                unsigned until) {
  GB_registers_t *r = GB_get_registers(gb);
  // Direct entry can interrupt the game's HALT waiting for a VBlank. Start
  // each subroutine test at an awake instruction boundary with IRQs disabled.
  gb->halted = gb->stopped = gb->just_halted = gb->halt_bug = false;
  gb->ime = gb->ime_toggle = false;
  GB_write_memory(gb, 0xffff, 0);
  GB_write_memory(gb, 0xff70, 1);
  GB_write_memory(gb, 0x2100, selected_bank);
  GB_write_memory(gb, 0xffb8, selected_bank);
  r->sp = 0xdfef;
  GB_write_memory(gb, r->sp, 0x90);
  GB_write_memory(gb, r->sp + 1, 0xff);
  r->pc = where;
  return run_until(until, max);
}

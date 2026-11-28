#include <SMSlib.h>
#include <stdint.h>
#include "ms_assets.h"

#define ENEMIES 4
#define SHOT_MAX 10
#define FIELD_TOP 18
#define FIELD_BOTTOM 166
#define HUD_LINE 16

typedef struct {
    uint8_t x, y, type, hp, active, phase, fire;
} Enemy;
typedef struct { uint8_t x, y, active; } Shot;

static Enemy enemies[ENEMIES];
static Shot shots[SHOT_MAX], hostile[SHOT_MAX];
static uint8_t px = 116, py = 142, lives = 3, weapon, invuln;
static uint8_t fire_cooldown, special_pressed;
static uint16_t special_cooldown;
static uint16_t score;
static uint8_t scroll_px, wave_clock, wave_no, frame_no;
static uint8_t music_clock, music_step;
static uint16_t world_row;
static uint8_t boss_active, boss_hp, boss_x, boss_y, boss_clock, title_cheat;
static volatile uint8_t play_scroll;
static uint8_t game_state;
static __sfr __at(0x7f) PSG_PORT;

static void line_scroll(void) {
    SMS_setBGScrollY(play_scroll);
}

static void sound_effect(uint8_t pitch, uint8_t volume) {
    PSG_PORT = 0x80 | (pitch & 0x0f);
    PSG_PORT = (pitch >> 4) & 0x3f;
    PSG_PORT = 0x90 | (volume & 0x0f);
}

static void psg_tone(uint8_t channel, uint16_t period, uint8_t attenuation) {
    PSG_PORT = 0x80 | ((channel & 3) << 5) | (period & 0x0f);
    PSG_PORT = (period >> 4) & 0x3f;
    PSG_PORT = 0x90 | ((channel & 3) << 5) | (attenuation & 0x0f);
}

static void music_reset(void) {
    music_clock = 0;
    music_step = 0;
}

static void music_tick(void) {
    /* Short, repeating arcade theme: lead, harmony and a measured bass pulse. */
    static const uint16_t lead[32] = {
        214,254,285,340,285,254,214,190,
        214,254,285,340,381,340,285,254,
        190,214,254,285,340,285,254,214,
        190,214,254,285,340,381,340,285
    };
    static const uint16_t bass[8] = {856,856,680,680,762,762,571,571};
    static const uint16_t harmony[4] = {340,285,254,214};
    if (++music_clock < 7) return;
    music_clock = 0;
    psg_tone(0, lead[music_step], 5);
    psg_tone(2, harmony[(music_step >> 2) & 3], 10);
    if ((music_step & 3) == 0) psg_tone(1, bass[(music_step >> 2) & 7], 8);
    music_step = (music_step + 1) & 31;
}

static uint8_t clamp8(int16_t n, uint8_t lo, uint8_t hi) {
    if (n < lo) return lo;
    if (n > hi) return hi;
    return (uint8_t)n;
}

static void set_palette(void) {
    SMS_loadBGPalette(bg_palette);
    SMS_loadSpritePalette(sprite_palette);
}

static void load_map(void) {
    uint8_t row, col;
    SMS_loadTiles(bg_tiles, BG_TILE_BASE, BG_TILE_COUNT * 32);
    SMS_loadTiles(sprite_tiles, SPRITE_TILE_BASE, sizeof(sprite_tiles));
    for (row = 0; row < 32; ++row) {
        SMS_setNextTileatXY(0, row);
        for (col = 0; col < BG_MAP_COLS; ++col) {
            uint8_t packed = bg_map[(uint16_t)row * BG_MAP_COLS + col];
            uint16_t tile = (uint16_t)(BG_TILE_BASE | (packed & 0x7f));
            if (packed & 0x80) tile |= 0x0800;
            SMS_setTile(tile);
        }
    }
}

static void update_map_row(void) {
    uint8_t physical = (uint8_t)((world_row + 24) & 31);
    uint16_t logical = (uint16_t)(world_row + 24);
    uint8_t col;
    if (logical >= BG_MAP_ROWS) logical = 0;
    SMS_setNextTileatXY(0, physical);
    for (col = 0; col < BG_MAP_COLS; ++col) {
        uint8_t packed = bg_map[logical * BG_MAP_COLS + col];
        uint16_t tile = (uint16_t)(BG_TILE_BASE | (packed & 0x7f));
        if (packed & 0x80) tile |= 0x0800;
        SMS_setTile(tile);
    }
}

static void ui(void) {
    SMS_printatXY(1, 0, "TARRACO  PUNTOS");
    SMS_printatXY(1, 1, "SOL-INVICTUS    VIDAS");
}

static void draw_score(void) {
    char digits[6];
    static const uint16_t place[5] = {10000, 1000, 100, 10, 1};
    uint16_t value = score;
    uint8_t i, digit;
    for (i = 0; i < 5; ++i) {
        digit = 0;
        while (value >= place[i]) { value -= place[i]; ++digit; }
        digits[i] = '0' + digit;
    }
    digits[5] = 0;
    SMS_printatXY(18, 0, digits);
    SMS_printatXY(26, 1, lives == 0 ? "0" : lives == 1 ? "1" : lives == 2 ? "2" : lives == 3 ? "3" : "4");
}

static void clear_entities(void) {
    uint8_t i;
    for (i = 0; i < ENEMIES; ++i) enemies[i].active = 0;
    for (i = 0; i < SHOT_MAX; ++i) { shots[i].active = 0; hostile[i].active = 0; }
}

static void title_screen(void) {
    SMS_displayOff();
    SMS_VRAMmemsetW(0x7800, 0, 32 * 32 * 2);
    SMS_autoSetUpTextRenderer();
    set_palette();
    SMS_printatXY(9, 4, "TARRACO");
    SMS_printatXY(5, 7, "MASTER SYSTEM EDITION");
    SMS_printatXY(4, 11, "SOL-INVICTUS: SCRAMBLE");
    SMS_printatXY(4, 14, "1 FIRE  2 SPECIAL");
    SMS_printatXY(4, 17, "PRESS 1 TO LAUNCH");
    SMS_printatXY(5, 23, "TARRACO VICTRIX");
    SMS_displayOn();
    title_cheat = 0;
    music_reset();
    while (!(SMS_getKeysPressed() & PORT_A_KEY_1)) {
        SMS_waitForVBlank();
        music_tick();
        if (SMS_getKeysPressed() & PORT_A_KEY_DOWN) {
            if (title_cheat < 2) ++title_cheat;
        }
    }
    invuln = (title_cheat >= 2);
}

static void start_game(void) {
    px = 116; py = 142; score = 0; lives = 3; weapon = 0;
    scroll_px = 0; world_row = 0; wave_clock = 40; wave_no = 0;
    fire_cooldown = 0; special_cooldown = 0; special_pressed = 0;
    music_reset();
    boss_active = 0; boss_hp = 0; boss_clock = 0; frame_no = 0;
    clear_entities();
    SMS_displayOff();
    SMS_VRAMmemsetW(0x7800, 0, 32 * 32);
    SMS_autoSetUpTextRenderer();
    load_map();
    set_palette();
    ui(); draw_score();
    SMS_setBGScrollY(0);
    play_scroll = 0;
    SMS_setLineCounter(HUD_LINE);
    SMS_setLineInterruptHandler(line_scroll);
    SMS_enableLineInterrupt();
    SMS_displayOn();
    game_state = 1;
}

static void fire_player(void) {
    uint8_t i, count = weapon ? 3 : 1, shot_no = 0;
    for (i = 0; i < SHOT_MAX && count; ++i) {
        if (!shots[i].active) {
            shots[i].active = 1;
            shots[i].x = (uint8_t)(px + (weapon ? (2 + shot_no * 8) : 10));
            shots[i].y = py;
            ++shot_no;
            --count;
        }
    }
    sound_effect(0x28, 5);
}

static void spawn_wave(void) {
    uint8_t i, free_slot = 0xff;
    static const uint8_t base_x[4] = {28, 78, 148, 204};
    for (i = 0; i < ENEMIES; ++i) if (!enemies[i].active) { free_slot = i; break; }
    if (free_slot == 0xff) return;
    enemies[free_slot].active = 1;
    enemies[free_slot].x = base_x[(wave_no + free_slot) & 3];
    enemies[free_slot].y = FIELD_TOP;
    enemies[free_slot].type = (wave_no + free_slot) & 3;
    enemies[free_slot].hp = (enemies[free_slot].type == 2) ? 3 : 1;
    enemies[free_slot].phase = (wave_no + free_slot) & 1;
    enemies[free_slot].fire = (uint8_t)(55 + ((wave_no + free_slot) & 31));
    ++wave_no;
}

static void update_enemies(void) {
    uint8_t i;
    if (!boss_active && --wave_clock == 0) {
        spawn_wave();
        wave_clock = (wave_no & 3) == 0 ? 28 : 38;
        if (world_row > 480 && wave_no > 42) {
            boss_active = 1; boss_hp = 40; boss_x = 104; boss_y = 40; boss_clock = 0;
            clear_entities(); sound_effect(0x10, 1);
        }
    }
    for (i = 0; i < ENEMIES; ++i) if (enemies[i].active) {
        Enemy *e = &enemies[i];
        ++e->phase;
        if (e->type == 0) e->x = clamp8((int16_t)e->x + ((e->phase & 31) < 16 ? 1 : -1), 8, 230);
        else if (e->type == 1) e->x = clamp8((int16_t)e->x + (e->phase & 1 ? 2 : -2), 8, 230);
        else if (e->type == 2) e->x = clamp8((int16_t)e->x + (px > e->x ? 1 : -1), 8, 230);
        if ((frame_no & 1) == 0) ++e->y;
        if (--e->fire == 0 && e->y < 150) {
            uint8_t j;
            for (j = 0; j < SHOT_MAX; ++j) if (!hostile[j].active) {
                hostile[j].active = 1; hostile[j].x = e->x + 4; hostile[j].y = e->y + 12; break;
            }
            e->fire = (uint8_t)(85 + (i * 11));
        }
        if (e->y > 180) e->active = 0;
    }
    if (boss_active) {
        ++boss_clock;
        if ((boss_clock & 1) == 0) boss_y = (boss_y < 52) ? boss_y + 1 : 42;
        if ((boss_clock & 15) == 0) boss_x = clamp8((int16_t)boss_x + ((boss_clock & 16) ? 4 : -4), 64, 160);
        if ((boss_clock & 23) == 0) {
            uint8_t j;
            for (j = 0; j < SHOT_MAX; ++j) if (!hostile[j].active) {
                hostile[j].active = 1; hostile[j].x = boss_x + 12; hostile[j].y = boss_y + 20; break;
            }
        }
    }
}

static void update_shots(void) {
    uint8_t i, j;
    for (i = 0; i < SHOT_MAX; ++i) {
        if (shots[i].active) {
            if (shots[i].y < 4) shots[i].active = 0;
            else shots[i].y -= 5;
            for (j = 0; j < ENEMIES; ++j) if (enemies[j].active &&
                shots[i].x + 3 >= enemies[j].x && shots[i].x <= enemies[j].x + 15 &&
                shots[i].y + 5 >= enemies[j].y && shots[i].y <= enemies[j].y + 15) {
                shots[i].active = 0;
                if (--enemies[j].hp == 0) { enemies[j].active = 0; score += 10; sound_effect(0x18, 4); }
                break;
            }
            if (boss_active && shots[i].active && shots[i].x + 3 >= boss_x && shots[i].x < boss_x + 32 &&
                shots[i].y + 5 >= boss_y && shots[i].y < boss_y + 24) {
                shots[i].active = 0;
                if (boss_hp) --boss_hp;
                if (!boss_hp) { boss_active = 0; world_row = 0; scroll_px = 0; wave_no = 0; wave_clock = 80; score += 500; }
            }
        }
        if (hostile[i].active) {
            if (hostile[i].y > 182) hostile[i].active = 0;
            else ++hostile[i].y;
            if (!invuln && hostile[i].x + 4 >= px + 2 && hostile[i].x <= px + 22 &&
                hostile[i].y + 4 >= py + 2 && hostile[i].y <= py + 22) {
                hostile[i].active = 0;
                if (lives) --lives;
                invuln = 80; sound_effect(0x08, 2);
                px = 116; py = 140;
            }
        }
    }
}

static void draw_entities(void) {
    uint8_t i, x, y, t;
    SMS_initSprites();
    if (!(invuln && (frame_no & 4))) {
        for (y = 0; y < 3; ++y) for (x = 0; x < 3; ++x)
            SMS_addSprite(px + x * 8, py + y * 8, PLAYER_TILE + y * 3 + x);
    }
    for (i = 0; i < ENEMIES; ++i) if (enemies[i].active) {
        Enemy *e = &enemies[i];
        t = e->type == 0 ? ORBIS_TILE : e->type == 1 ? FALX_TILE : e->type == 2 ? TITAN_TILE : BASTION_TILE;
        SMS_addSprite(e->x, e->y, t); SMS_addSprite(e->x + 8, e->y, t + 1);
        SMS_addSprite(e->x, e->y + 8, t + 2); SMS_addSprite(e->x + 8, e->y + 8, t + 3);
    }
    if (boss_active) {
        uint8_t by, bx;
        for (by = 0; by < 3; ++by) for (bx = 0; bx < 4; ++bx)
            SMS_addSprite(boss_x + bx * 8, boss_y + by * 8, BOSS_TILE + by * 4 + bx);
    }
    for (i = 0; i < SHOT_MAX; ++i) {
        if (shots[i].active) SMS_addSprite(shots[i].x, shots[i].y, BULLET_TILE);
        if (hostile[i].active) SMS_addSprite(hostile[i].x, hostile[i].y, BULLET_TILE);
    }
    SMS_copySpritestoSAT();
}

static void update_world(void) {
    ++scroll_px;
    play_scroll = (uint8_t)(0 - scroll_px);
    if ((scroll_px & 7) == 0) {
        ++world_row;
        update_map_row();
        if (world_row >= BG_MAP_ROWS) world_row = 0;
    }
}

void main(void) {
    SMS_VRAMmemsetW(0x0000, 0, 16384);
    SMS_autoSetUpTextRenderer();
    SMS_setSpriteMode(SPRITEMODE_NORMAL);
    set_palette();
    SMS_displayOn();
    for (;;) {
        title_screen();
        start_game();
        while (game_state) {
            uint16_t keys;
            SMS_waitForVBlank();
            keys = SMS_getKeysStatus();
            if (keys & PORT_A_KEY_1) {
                if (!fire_cooldown) { fire_player(); fire_cooldown = 7; }
            } else fire_cooldown = 0;
            if (fire_cooldown) --fire_cooldown;
            if ((keys & PORT_A_KEY_2) && !special_pressed) {
                weapon = 1; special_cooldown = 400; special_pressed = 1;
            } else if (!(keys & PORT_A_KEY_2)) special_pressed = 0;
            if (special_cooldown && --special_cooldown == 0) weapon = 0;
            if (keys & PORT_A_KEY_UP) py = clamp8(py - 2, FIELD_TOP, FIELD_BOTTOM);
            if (keys & PORT_A_KEY_DOWN) py = clamp8(py + 2, FIELD_TOP, FIELD_BOTTOM);
            if (keys & PORT_A_KEY_LEFT) px = clamp8(px - 2, 2, 230);
            if (keys & PORT_A_KEY_RIGHT) px = clamp8(px + 2, 2, 230);
            if (invuln && !(title_cheat >= 2)) --invuln;
            update_world();
            update_enemies();
            update_shots();
            draw_entities();
            draw_score();
            music_tick();
            ++frame_no;
            if (lives == 0) {
                SMS_disableLineInterrupt();
                SMS_displayOff();
                SMS_printatXY(10, 12, "GAME OVER");
                SMS_printatXY(7, 14, "PRESS 1 TO REDEPLOY");
                SMS_displayOn();
                game_state = 0;
            }
        }
    }
}

SMS_EMBED_SEGA_ROM_HEADER(0, 0);

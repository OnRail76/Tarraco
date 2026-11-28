#!/usr/bin/env python3
"""Build compact Sega Master System tiles from the approved ZX source art."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.cluster.vq import kmeans2


def pack_tile(tile: np.ndarray) -> bytes:
    out = bytearray()
    for y in range(8):
        for plane in range(4):
            value = 0
            for x in range(8):
                value = (value << 1) | ((int(tile[y, x]) >> plane) & 1)
            out.append(value)
    return bytes(out)


def c_array(name: str, ctype: str, data, per_line: int = 16) -> str:
    vals = [int(x) for x in data]
    lines = []
    for i in range(0, len(vals), per_line):
        lines.append("    " + ",".join(str(x) for x in vals[i:i + per_line]))
    return f"const {ctype} {name}[{len(vals)}] = {{\n" + ",\n".join(lines) + "\n};\n"


def make_sprite_tiles(source: Image.Image, box, size, transparent=True):
    im = source.crop(box).convert("RGBA").resize(size, Image.Resampling.NEAREST)
    rgba = np.asarray(im)
    arr = rgba[:, :, :3].max(axis=2)
    visible = rgba[:, :, 3] > 0
    if transparent and np.all(rgba[:, :, 3] == 255):
        # Some source sprites have an opaque black canvas. Flood only dark
        # pixels connected to the canvas edge; keep internal ink as outlines.
        from scipy.ndimage import binary_propagation
        dark = arr <= 28
        seeds = np.zeros_like(dark)
        seeds[0, :] = dark[0, :]
        seeds[-1, :] = dark[-1, :]
        seeds[:, 0] = dark[:, 0]
        seeds[:, -1] = dark[:, -1]
        visible &= ~binary_propagation(seeds, mask=dark)

    # Transparent index zero, dark ink, saturated cyan and ivory highlights.
    pix = np.zeros(arr.shape, dtype=np.uint8)
    pix[visible & (arr <= 32)] = 1
    pix[visible & (arr > 32)] = 2
    pix[visible & (arr > 132)] = 3
    pix[visible & (arr > 220)] = 3
    if not transparent:
        pix[pix == 0] = 1
    tiles = []
    for y in range(0, size[1], 8):
        for x in range(0, size[0], 8):
            tiles.append(pack_tile(pix[y:y + 8, x:x + 8]))
    return tiles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path, required=True, help="ZX project root")
    ap.add_argument("--out", type=Path, required=True, help="directory for ms_assets.h")
    ap.add_argument("--tiles", type=int, default=80, help="background pattern budget")
    args = ap.parse_args()
    project = args.project.resolve()
    args.out.mkdir(parents=True, exist_ok=True)

    # Expand the 192-pixel Tarraco playfield to the full SMS viewport and map
    # its monochrome values onto a restrained four-step arcade palette.
    src = Image.open(project / "map.png").convert("L").resize((256, 4664), Image.Resampling.LANCZOS)
    gray = np.asarray(src)
    # Ordered quantization maintains the road/building outlines while limiting
    # every background tile to the four colors available in one SMS palette.
    quant = np.digitize(gray, (54, 126, 202)).astype(np.uint8)
    rows = (quant.shape[0] + 7) // 8
    tile_grid = np.zeros((rows, 32, 8, 8), dtype=np.uint8)
    for ty in range(rows):
        for tx in range(32):
            patch = quant[ty * 8:min(ty * 8 + 8, 4664), tx * 8:tx * 8 + 8]
            tile_grid[ty, tx, :patch.shape[0], :] = patch
    flat = tile_grid.reshape(-1, 64)
    # Cluster matching background blocks to keep the complete scroll map in a
    # small, console-friendly pattern bank. A fixed seed makes builds repeatable.
    centers, labels = kmeans2(flat.astype(np.float32), args.tiles, minit="points", iter=20, seed=20261128)
    centers = np.clip(np.rint(centers), 0, 3).astype(np.uint8)
    unique, inverse = np.unique(centers, axis=0, return_inverse=True)
    if len(unique) > 128:
        raise SystemExit("background tile budget must be 128 or less")
    pattern_bytes = b"".join(pack_tile(x.reshape(8, 8)) for x in unique)
    map_ids = inverse[labels].astype(np.uint8)

    assets = project / "assets"
    ship_img = Image.open(project / "nave_mono.png")
    enemy_dir = assets / "ENEMIGOS"
    sprite_tiles = []
    sprite_index = {}
    sprite_tiles.extend(make_sprite_tiles(ship_img, (0, 0, 24, 24), (24, 24)))
    sprite_index["PLAYER_TILE"] = 208
    for name in ("orbis_0.png", "falx_0.png", "titan_0.png", "bastion_0.png"):
        im = Image.open(enemy_dir / name)
        size = im.size[0]
        sprite_index[name.split("_")[0].upper() + "_TILE"] = 208 + len(sprite_tiles)
        sprite_tiles.extend(make_sprite_tiles(im, (0, 0, size, size), (16, 16)))

    # Two legible shots and a centered 24x12 boss silhouette, imported from the
    # game's approved monochrome source graphics.
    bullet = np.zeros((8, 8), dtype=np.uint8)
    bullet[1:7, 3:5] = 3
    sprite_index["BULLET_TILE"] = 208 + len(sprite_tiles)
    sprite_tiles.append(pack_tile(bullet))
    boss = Image.open(assets / "NODRIZA" / "sprite.png").convert("L")
    sprite_index["BOSS_TILE"] = 208 + len(sprite_tiles)
    sprite_tiles.extend(make_sprite_tiles(boss, (0, 0, *boss.size), (32, 24)))
    all_sprites = b"".join(sprite_tiles)
    if 208 + len(sprite_tiles) > 256:
        raise SystemExit(f"sprite tiles exceed SMS tile range: {208 + len(sprite_tiles)}")

    # Store a palette bit in the high bit and the 0..127 pattern ID below it.
    # Large vertical color zones turn the monochrome city into a consistent
    # blue/cyan and sunset-gold SMS scene without enlarging the scrolling map.
    palette_flags = np.tile(((np.arange(rows) // 96) & 1)[:, None], (1, 32)).reshape(-1)
    map_ids = map_ids.astype(np.uint8) | (palette_flags.astype(np.uint8) << 7)
    palette_bg = [0x00, 0x10, 0x1C, 0x3F, 0x00, 0x00, 0x00, 0x00,
                  0x00, 0x03, 0x0F, 0x3F, 0x00, 0x00, 0x00, 0x00]
    palette_spr = [0x00, 0x10, 0x1C, 0x3F, 0x03, 0x0F, 0x2F, 0x3F,
                  0x00, 0x04, 0x08, 0x0C, 0x10, 0x14, 0x18, 0x1C]
    header = ["/* Generated by tools/convert_assets.py; do not hand-edit. */",
              "#ifndef TARRACO_MS_ASSETS_H", "#define TARRACO_MS_ASSETS_H", "#include <stdint.h>",
              f"#define BG_TILE_COUNT {len(unique)}", f"#define BG_MAP_ROWS {rows}",
              f"#define BG_MAP_COLS 32", "#define BG_TILE_BASE 128", "#define SPRITE_TILE_BASE 208"]
    header += [f"#define {name} {idx}" for name, idx in sprite_index.items()]
    header.append(c_array("bg_tiles", "uint8_t", pattern_bytes, 24))
    header.append(c_array("bg_map", "uint8_t", map_ids, 24))
    header.append(c_array("sprite_tiles", "uint8_t", all_sprites, 24))
    header.append(c_array("bg_palette", "uint8_t", palette_bg, 16))
    header.append(c_array("sprite_palette", "uint8_t", palette_spr, 16))
    header.extend(["#endif", ""])
    (args.out / "ms_assets.h").write_text("\n".join(header), encoding="utf-8")
    print(f"SMS assets: {len(unique)} background tiles, {rows} map rows, "
          f"{len(sprite_tiles)} sprite tiles; {len(pattern_bytes)} + "
          f"{map_ids.nbytes} + {len(all_sprites)} bytes")


if __name__ == "__main__":
    main()

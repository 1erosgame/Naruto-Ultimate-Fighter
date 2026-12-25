#!/usr/bin/env python3
"""Build a MUGEN 1.0 Sasuke character from reviewed transparent PNG frames.

Expected input: assets/sasuke/frames/frame_01.png ... frame_35.png.
The source art is intentionally not fabricated when it is absent: the build
prints a clear skip and leaves the reference roster untouched.
"""
from pathlib import Path
import struct
import sys
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FRAME_DIR = ROOT / "assets" / "sasuke" / "frames"
FRAME_ARCHIVE = ROOT / "assets" / "sasuke" / "sasuke_frames_upload.zip"
OUT = ROOT / "local_chars" / "sasuke"
SELECT = ROOT / "tools" / "screenpack" / "data" / "select.def"

GROUPS = {
    "idle": (0, [1, 2, 3, 4], 8),
    "walk": (20, [5, 6, 7, 8, 9, 10, 11], 6),
    "run": (40, [12, 13, 14, 15, 16, 17], 5),
    "air_or_evade": (50, [18, 19, 20, 21], 5),
    "attack_light": (200, [22, 23, 24, 25], 5),
    "attack_followup": (210, [26, 27, 28], 5),
    "kick_candidate": (220, [29, 30, 31], 6),
    "chidori": (300, [32, 33, 34, 35], 6),
}
TRANSPARENT = (255, 0, 255)


def pcx_rle(data):
    out = bytearray()
    i = 0
    while i < len(data):
        run = 1
        while i + run < len(data) and data[i + run] == data[i] and run < 63:
            run += 1
        if run > 1 or data[i] >= 0xC0:
            out.extend((0xC0 | run, data[i]))
        else:
            out.append(data[i])
        i += run
    return out


def pcx_block(image, palette):
    w, h = image.size
    # PCX requires an even bytes-per-line value.
    bpl = w + (w & 1)
    header = bytearray(128)
    header[0:4] = bytes((0x0A, 5, 1, 8))
    struct.pack_into("<HHHH", header, 4, 0, 0, w - 1, h - 1)
    struct.pack_into("<HH", header, 12, 72, 72)
    header[65] = 1
    struct.pack_into("<H", header, 66, bpl)
    pixels = image.tobytes()
    body = bytearray()
    for y in range(h):
        row = pixels[y*w:(y+1)*w]
        if bpl != w:
            row += b"\x00"
        body += pcx_rle(row)
    pal = bytes(channel for rgb in palette for channel in rgb)
    return bytes(header) + bytes(body) + b"\x0c" + pal


def write_sff(path, entries, palette):
    blobs = [pcx_block(img, palette) for _, _, img in entries]
    header = bytearray(512)
    header[:12] = b"ElecbyteSpr\x00"
    header[0x0C:0x10] = bytes((0, 0, 0, 1))
    struct.pack_into("<I", header, 0x10, len({g for g, _, _ in entries}))
    struct.pack_into("<I", header, 0x14, len(entries))
    struct.pack_into("<I", header, 0x18, 512)
    struct.pack_into("<I", header, 0x1C, 32)
    header[0x24:0x24+15] = b"NUF Sasuke art\x00"
    body = bytearray()
    offset = 512
    for i, ((group, image, _), blob) in enumerate(zip(entries, blobs)):
        sub = bytearray(32)
        next_offset = offset + 32 + len(blob) if i + 1 < len(entries) else 0
        struct.pack_into("<I", sub, 0x00, next_offset)
        struct.pack_into("<I", sub, 0x04, len(blob))
        struct.pack_into("<h", sub, 0x08, entries[i][2].width // 2)
        struct.pack_into("<h", sub, 0x0A, entries[i][2].height)
        struct.pack_into("<H", sub, 0x0C, group)
        struct.pack_into("<H", sub, 0x0E, image)
        body += sub + blob
        offset += 32 + len(blob)
    path.write_bytes(bytes(header) + bytes(body))


def main():
    if not FRAME_DIR.is_dir() and FRAME_ARCHIVE.is_file():
        FRAME_DIR.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(FRAME_ARCHIVE) as archive:
            archive.extractall(FRAME_DIR.parent)
    files = [FRAME_DIR / f"frame_{i:02d}.png" for i in range(1, 36)]
    missing = [p.name for p in files if not p.is_file()]
    if missing:
        print("Sasuke build skipped: source frame PNGs are not in assets/sasuke/frames.")
        print("Missing:", ", ".join(missing[:8]))
        return 0

    images = []
    for path in files:
        image = Image.open(path).convert("RGBA")
        bbox = image.getbbox()
        if bbox:
            image = image.crop(bbox)
        images.append(image)

    # A shared 256-colour palette; index 0 is reserved for transparency.
    atlas = Image.new("RGBA", (sum(im.width for im in images), max(im.height for im in images)), (0,0,0,0))
    x = 0
    for im in images:
        atlas.alpha_composite(im, (x, 0))
        x += im.width
    rgb = Image.new("RGB", atlas.size, TRANSPARENT)
    rgb.paste(atlas.convert("RGB"), mask=atlas.getchannel("A"))
    quant = rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_palette = quant.getpalette()[:255*3]
    palette = [TRANSPARENT] + [tuple(raw_palette[i:i+3]) for i in range(0, len(raw_palette), 3)]
    palette += [(0,0,0)] * (256-len(palette))

    entries = []
    index = 0
    air = ["; Generated from the reviewed Sasuke frame map."]
    for _, frame_ids, duration in GROUPS.values():
        for frame_id in frame_ids:
            im = images[frame_id-1]
            # Convert against the same palette and reserve index 0 for alpha.
            rgba = im.convert("RGBA")
            pixels = Image.new("RGB", rgba.size, TRANSPARENT)
            pixels.paste(rgba.convert("RGB"), mask=rgba.getchannel("A"))
            indexed = pixels.quantize(palette=quant, dither=Image.Dither.NONE)
            data = bytearray(indexed.tobytes())
            alpha = rgba.getchannel("A").tobytes()
            for p, a in enumerate(alpha):
                data[p] = 0 if a < 16 else data[p] + 1
            pal_image = Image.frombytes("P", rgba.size, bytes(data))
            entries.append((0, index, pal_image))
            index += 1

    # Build AIR groups from the exact frame ordering in GROUPS.
    index = 0
    for _, frame_ids, duration in GROUPS.values():
        action_id = list(GROUPS.values())[list(GROUPS.values()).index((_, frame_ids, duration))][0]
        air.append(f"\n[Begin Action {action_id}]")
        for _frame in frame_ids:
            air.append(f"0, {index}, 0, 0, {duration}")
            index += 1

    OUT.mkdir(parents=True, exist_ok=True)
    write_sff(OUT / "sasuke.sff", entries, palette)
    (OUT / "sasuke.air").write_text("\n".join(air) + "\n", encoding="utf-8")
    (OUT / "sasuke.def").write_text("""[Info]
name = "Sasuke"
displayname = "Sasuke Uchiha"
versiondate = 2026,12,25
mugenversion = 1.0
author = "Naruto Ultimate Fighter"
localcoord = 320,240
pal.defaults = 1

[Files]
sff = sasuke.sff
air = sasuke.air
cns = sasuke.cns
cmd = sasuke.cmd
""", encoding="utf-8")
    (OUT / "sasuke.cns").write_text("""[Data]
life = 1000
power = 3000
attack = 100
defence = 100
fall.defence_up = 50
liedown.time = 60
airjuggle = 15
sparkno = 2
guard.sparkno = 40
KO.echo = 0
volume = 0

[Size]
xscale = 1
yscale = 1
ground.back = 15
ground.front = 16
air.back = 12
air.front = 12
height = 60
attack.dist = 160
proj.attack.dist = 90
proj.doscale = 0
head.pos = -5,-75
mid.pos = -5,-40
shadowoffset = 0
draw.offset = 0,0
""", encoding="utf-8")
    (OUT / "sasuke.cmd").write_text("""[Remap]
[Defaults]
command.time = 15
command.buffer.time = 1

; Basic inputs are handled by the engine's common states.
; Custom Chidori state is intentionally not bound until its startup/active/
; recovery frames and hitboxes have been manually validated.
""", encoding="utf-8")

    # Register only when a complete generated character package exists.
    text = SELECT.read_text(encoding="utf-8")
    entry = "sasuke/sasuke.def"
    if entry not in text:
        text = text.replace("[Characters]", "[Characters]\n" + entry, 1)
        SELECT.write_text(text, encoding="utf-8")
    print(f"Generated Sasuke SFF v1 + AIR/DEF/CNS/CMD in {OUT}")
    print("NOTE: animation groups are provisional; combat moves and hitboxes still need device testing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

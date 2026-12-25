#!/usr/bin/env python3
"""Apply the first Naruto Ultimate Fighter visual identity to the Anifight base."""
from pathlib import Path
import math
import re
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

def replace_function(source: str, name: str, replacement: str) -> str:
    pattern = rf"def {name}\(\).*?(?=\n\ndef |\n# -{{10,}}|\Z)"
    updated, count = re.subn(pattern, replacement.rstrip(), source, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError(f"Could not safely patch {name} in screenpack generator")
    return updated

# The title art is generated as real MUGEN sprites by the upstream screenpack tool.
gen_path = ROOT / "tools/screenpack/gen.py"
gen = gen_path.read_text(encoding="utf-8")

new_bg = r'''def make_title_bg() -> Canvas:
    """Build the title scene from the supplied village art and two original pixel fighters."""
    import base64
    import io
    from PIL import Image, ImageDraw

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    encoded_path = os.path.join(root, "assets", "title_konoha.png.b64")
    with open(encoded_path, "r", encoding="ascii") as handle:
        encoded = handle.read().strip()
    source = Image.open(io.BytesIO(base64.b64decode(encoded, validate=True))).convert("RGB")
    # The supplied scene was nearly monochrome. Re-map its luminance to a
    # restrained Konoha palette before adding the hand-drawn pixel fighters.
    from PIL import ImageOps
    source = source.convert("L")
    source = ImageOps.colorize(
        source,
        black=(18, 27, 48),
        white=(218, 194, 151),
        blackpoint=8,
        whitepoint=238,
    ).convert("RGB")
    # Work at the source's pixel-art resolution so the fighters stay crisp.
    source = source.resize((80, 60), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(source)
    # Warm village ground fills the lower edge on wide Android screens.
    draw.rectangle((0, 51, 79, 59), fill=(73, 58, 48))
    draw.line((0, 51, 79, 51), fill=(154, 119, 76))
    draw.line((0, 54, 79, 54), fill=(92, 72, 56))

    # Original Naruto-inspired orange-clad ninja, placed at the left edge.
    # The sprite is intentionally small so the approved central logo and menu
    # remain readable on a phone in landscape orientation.
    orange = (224, 112, 35)
    orange_light = (255, 184, 66)
    skin = (238, 176, 132)
    hair = (246, 202, 74)
    dark = (35, 31, 48)
    metal = (178, 190, 202)
    # legs and sandals
    draw.rectangle((8, 48, 11, 57), fill=dark)
    draw.rectangle((14, 48, 17, 57), fill=dark)
    draw.rectangle((7, 56, 12, 59), fill=(25, 23, 31))
    draw.rectangle((14, 56, 19, 59), fill=(25, 23, 31))
    # jacket, arms and face
    draw.rectangle((7, 35, 18, 49), fill=orange)
    draw.rectangle((5, 38, 7, 47), fill=orange_light)
    draw.rectangle((18, 38, 20, 47), fill=orange_light)
    draw.rectangle((9, 29, 16, 36), fill=skin)
    draw.rectangle((8, 26, 17, 30), fill=hair)
    draw.point((7, 29), fill=hair)
    draw.point((18, 29), fill=hair)
    draw.rectangle((9, 31, 10, 32), fill=dark)
    draw.rectangle((15, 31, 16, 32), fill=dark)
    draw.rectangle((11, 34, 14, 34), fill=(170, 75, 65))
    # forehead protector and village plate
    draw.rectangle((9, 27, 16, 28), fill=dark)
    draw.rectangle((11, 27, 14, 28), fill=metal)
    draw.point((12, 27), fill=(75, 90, 110))
    # jacket zipper and shoulder details
    draw.line((13, 36, 13, 47), fill=orange_light)
    draw.rectangle((8, 40, 10, 42), fill=(190, 60, 40))

    # Original dark-haired rival ninja on the right, in blue clothing.
    blue = (48, 75, 126)
    blue_light = (92, 126, 184)
    hair2 = (29, 32, 47)
    draw.rectangle((62, 48, 65, 57), fill=dark)
    draw.rectangle((69, 48, 72, 57), fill=dark)
    draw.rectangle((61, 56, 66, 59), fill=(25, 23, 31))
    draw.rectangle((69, 56, 74, 59), fill=(25, 23, 31))
    draw.rectangle((61, 35, 73, 49), fill=blue)
    draw.rectangle((59, 38, 61, 47), fill=blue_light)
    draw.rectangle((72, 38, 75, 47), fill=blue_light)
    draw.rectangle((64, 29, 70, 36), fill=skin)
    draw.polygon([(62, 30), (63, 24), (66, 27), (69, 23), (73, 29), (71, 32), (70, 28), (67, 30)], fill=hair2)
    draw.rectangle((64, 31, 65, 32), fill=(180, 45, 50))
    draw.rectangle((69, 31, 70, 32), fill=dark)
    draw.rectangle((64, 27, 70, 28), fill=dark)
    draw.rectangle((66, 27, 68, 28), fill=metal)
    draw.line((67, 36, 67, 47), fill=blue_light)
    draw.rectangle((63, 40, 65, 42), fill=(35, 48, 82))

    # Enlarge without smoothing: hard pixels are part of the game's visual style.
    source = source.resize((320, 240), Image.Resampling.NEAREST)
    palette_image = Image.new("P", (1, 1))
    palette_values = [255, 0, 255]
    for red, green, blue in PALETTE[1:]:
        palette_values.extend((red, green, blue))
    palette_image.putpalette(palette_values)
    indexed = source.quantize(palette=palette_image, dither=Image.Dither.NONE)

    canvas = Canvas(320, 240)
    canvas.px[:] = bytes(indexed.getdata())
    return canvas'''

new_ground = r'''def make_ground_tile() -> Canvas:
    """Transparent: the Konoha artwork already contains its own arena floor."""
    return Canvas(32, 24)'''

new_logo = r'''def make_logo() -> Canvas:
    """Two-line NARUTO / ULTIMATE FIGHTER wordmark in crisp pixel lettering."""
    c = Canvas(220, 60)
    for y in range(60):
        shade = 5 if y < 30 else 7
        c.hline(2, y, 216, shade)
    c.frame(0, 0, 220, 60, 13)
    c.frame(1, 1, 218, 58, 3)

    def draw_word(word: str, scale: int, y: int, color: int, gap: int):
        glyph_w = 5 * scale
        step = glyph_w + gap
        total = len(word) * step - gap
        ox = (220 - total) // 2
        for i, ch in enumerate(word):
            if ch == " ":
                continue
            columns = FONT_5X7.get(ord(ch))
            if columns is None:
                continue
            bx = ox + i * step
            for col, bits in enumerate(columns):
                for row in range(7):
                    if bits & (1 << row):
                        c.rect(bx + col * scale, y + row * scale, scale, scale, color)

    draw_word("NARUTO", 4, 5, 12, 2)
    draw_word("ULTIMATE FIGHTER", 1, 43, 2, 1)
    return c'''

gen = replace_function(gen, "make_title_bg", new_bg)
gen = replace_function(gen, "make_ground_tile", new_ground)
gen = replace_function(gen, "make_logo", new_logo)
gen_path.write_text(gen, encoding="utf-8")

# Spanish menu labels and a layout that leaves room for the new wordmark.
system_path = ROOT / "tools/screenpack/data/system.def"
system = system_path.read_text(encoding="utf-8")
replacements = {
    'name = "Anifight Default"': 'name = "Naruto Ultimate Fighter"',
    'menu.pos = 160,116': 'menu.pos = 160,126',
    'menu.boxcursor.coords = -40,-9,39,2': 'menu.boxcursor.coords = -76,-9,76,2',
    'menu.itemname.arcade = "ARCADE"': 'menu.itemname.arcade = "MODO ARCADE"',
    'menu.itemname.versus = "VS MODE"': 'menu.itemname.versus = "MODO VERSUS"',
    'menu.itemname.training = "ENGINE TEST"': 'menu.itemname.training = ""',
    'menu.itemname.options = "OPTIONS"': 'menu.itemname.options = "OPCIONES"',
    'menu.itemname.exit = "EXIT"': 'menu.itemname.exit = "SALIR"',
    'start = 80,36': 'start = 50,26',
}
for old, new in replacements.items():
    if old not in system:
        raise RuntimeError(f"Expected screenpack setting not found: {old}")
    system = system.replace(old, new)
system_path.write_text(system, encoding="utf-8")

# Replace the English input hint with a concise Spanish instruction.
title_cpp = ROOT / "app/src/main/cpp/engine/screens/title_screen.cpp"
if title_cpp.exists():
    cpp = title_cpp.read_text(encoding="utf-8")
    cpp = cpp.replace("UP/DOWN TO CHOOSE - START TO CONFIRM", "TOCA UNA OPCION PARA JUGAR")
    title_cpp.write_text(cpp, encoding="utf-8")

# ---------------------------------------------------------------------------
# Full-screen Android presentation and touch-only title menu.
#
# The upstream MUGEN coordinate space is 320x240. "fit" letterboxes that
# 4:3 canvas on a phone, leaving a small central picture; stretch fills the
# landscape display. The artwork remains pixel-art and the approved logo
# generator above is deliberately untouched.
cfg = ROOT / "tools/screenpack/data/mugen.cfg"
cfg_text = cfg.read_text(encoding="utf-8")
if "aspect = fit" not in cfg_text:
    raise RuntimeError("Expected aspect = fit setting was not found")
cfg.write_text(cfg_text.replace("aspect = fit", "aspect = stretch"), encoding="utf-8")

# Hide the on-screen fighting pad by default. Only the actual fight screen
# opts back in, so menus and character selection stay clean.
screen_header = ROOT / "app/src/main/cpp/engine/screen.h"
screen_text = screen_header.read_text(encoding="utf-8")
old_pad_default = "virtual bool wantsTouchPad() const { return true; }"
if old_pad_default not in screen_text:
    raise RuntimeError("Could not find default touch-pad visibility")
screen_header.write_text(screen_text.replace(
    old_pad_default, "virtual bool wantsTouchPad() const { return false; }"
), encoding="utf-8")

fight_header = ROOT / "app/src/main/cpp/engine/screens/fight_screen.h"
fight_text = fight_header.read_text(encoding="utf-8")
fight_anchor = "    [[nodiscard]] bool fadesTouchPad() const override { return true; }"
if fight_anchor not in fight_text:
    raise RuntimeError("Could not find FightScreen touch-pad override")
fight_text = fight_text.replace(
    fight_anchor,
    fight_anchor + "\n    [[nodiscard]] bool wantsTouchPad() const override { return true; }"
)
fight_header.write_text(fight_text, encoding="utf-8")

# The title menu accepts raw taps but never draws the combat pad.
title_header = ROOT / "app/src/main/cpp/engine/screens/title_screen.h"
title_h = title_header.read_text(encoding="utf-8")
title_decl = "    void update(double dt, const InputState& input) override;\n    void draw(Renderer& renderer) override;"
if title_decl not in title_h:
    raise RuntimeError("Could not find title screen declarations")
title_h = title_h.replace(
    title_decl,
    title_decl + "\n    void touch(const std::vector<touchpad::Contact>& contacts) override;\n"
    "    [[nodiscard]] bool acceptsTouchInput() const override { return true; }"
)
title_h = title_h.replace(
    "    int leaveTick_ = 0;",
    "    int leaveTick_ = 0;\n    int lastTouchFinger_ = -1;"
)
title_header.write_text(title_h, encoding="utf-8")

title_cpp = ROOT / "app/src/main/cpp/engine/screens/title_screen.cpp"
title_c = title_cpp.read_text(encoding="utf-8")
touch_impl = """void TitleScreen::touch(const std::vector<touchpad::Contact>& contacts) {
    if (contacts.empty()) {
        lastTouchFinger_ = -1;
        return;
    }
    const touchpad::Contact& finger = contacts.front();
    if (finger.id == lastTouchFinger_ || leaving_ || engine() == nullptr) return;
    lastTouchFinger_ = finger.id;

    // Convert the finger from real phone pixels into the same 320x240 menu
    // coordinates used to draw the labels. A tap on a label selects and opens it.
    float virtualX = 0.0f;
    float virtualY = 0.0f;
    engine()->renderer().framebufferToVirtual(finger.x, finger.y, &virtualX, &virtualY);
    (void)virtualX;
    const TitleInfo& title = game_.system().title;
    const float spacing = title.menuItemSpacing.y > 0.0f ? title.menuItemSpacing.y : 12.0f;
    const float row = (virtualY - title.menuPos.y) / spacing;
    const int index = static_cast<int>(row + 0.5f);
    if (index < 0 || index >= visibleItemCount() ||
        row < -0.45f || row > static_cast<float>(visibleItemCount() - 1) + 0.45f) {
        return;
    }

    selected_ = firstVisible_ + index;
    if (selected_ < 0 || selected_ >= static_cast<int>(items_.size())) return;
    if (title.fadeOutTime <= 0) {
        activate();
    } else {
        leaving_ = true;
        leaveTick_ = 0;
    }
}

"""
if "void TitleScreen::touch(" not in title_c:
    marker = "void TitleScreen::update(double dt, const InputState& input) {"
    if marker not in title_c:
        raise RuntimeError("Could not find title update insertion point")
    title_c = title_c.replace(marker, touch_impl + marker, 1)
title_cpp.write_text(title_c, encoding="utf-8")

# The splash card is also tap-to-skip, without showing combat controls.
splash_header = ROOT / "app/src/main/cpp/engine/screens/splash_screen.h"
splash_h = splash_header.read_text(encoding="utf-8")
splash_anchor = "    [[nodiscard]] bool wantsTouchPad() const override { return false; }"
if splash_anchor not in splash_h:
    raise RuntimeError("Could not find splash touch-pad override")
splash_h = splash_h.replace(
    splash_anchor,
    splash_anchor + "\n    [[nodiscard]] bool acceptsTouchInput() const override { return true; }",
    1
)
splash_header.write_text(splash_h, encoding="utf-8")

# Use the exact approved pixel-art cover as the Android launcher icon.
icon_source = ROOT / "assets/launcher_icon.jpg"
if not icon_source.exists():
    raise RuntimeError("Approved launcher icon artwork is missing")
approved_icon = Image.open(icon_source).convert("RGBA")
res = ROOT / "app/src/main/res"
for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    approved_icon.resize((size, size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")

manifest = ROOT / "app/src/main/AndroidManifest.xml"
xml = manifest.read_text(encoding="utf-8")
if 'android:icon="@mipmap/ic_launcher"' not in xml:
    xml = xml.replace('<application\n', '<application\n        android:icon="@mipmap/ic_launcher"\n')
manifest.write_text(xml, encoding="utf-8")

strings = ROOT / "app/src/main/res/values/strings.xml"
strings.parent.mkdir(parents=True, exist_ok=True)
strings.write_text('''<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="app_name">Naruto Ultimate Fighter</string>\n</resources>\n''', encoding="utf-8")



# ---------------------------------------------------------------------------
# Phone-first navigation for character and stage selection.
# These screens deliberately use direct taps instead of showing the fight pad.
select_header = ROOT / "app/src/main/cpp/engine/screens/select_screen.h"
select_h = select_header.read_text(encoding="utf-8")
select_decl = "    void update(double dt, const InputState& input) override;\n    void draw(Renderer& renderer) override;"
if select_decl not in select_h:
    raise RuntimeError("Could not find SelectScreen declarations")
select_h = select_h.replace(
    select_decl,
    select_decl + "\n    void touch(const std::vector<touchpad::Contact>& contacts) override;\n    [[nodiscard]] bool acceptsTouchInput() const override { return true; }"
)
select_h = select_h.replace("    int fade_ = 0;", "    int fade_ = 0;\n    int lastTouchFinger_ = -1;")
select_header.write_text(select_h, encoding="utf-8")

select_cpp = ROOT / "app/src/main/cpp/engine/screens/select_screen.cpp"
select_c = select_cpp.read_text(encoding="utf-8")
select_touch = """void SelectScreen::touch(const std::vector<touchpad::Contact>& contacts) {
    if (contacts.empty()) {
        lastTouchFinger_ = -1;
        return;
    }
    const touchpad::Contact& finger = contacts.front();
    if (finger.id == lastTouchFinger_) return;
    lastTouchFinger_ = finger.id;

    float x = 0.0f;
    float y = 0.0f;
    if (engine() == nullptr) return;
    engine()->renderer().framebufferToVirtual(finger.x, finger.y, &x, &y);

    // A persistent, visible back control in the upper-left corner.
    if (x >= 8.0f && x <= 62.0f && y >= 8.0f && y <= 29.0f) {
        if (p1Cell_ >= 0) cancel();
        else engine()->popScreen();
        return;
    }

    const SelectInfo& info = game_.system().select;
    const float stepX = info.cellSize.x + static_cast<float>(info.cellSpacing);
    const float stepY = info.cellSize.y + static_cast<float>(info.cellSpacing);
    const int column = static_cast<int>((x - info.pos.x) / stepX);
    const int row = static_cast<int>((y - info.pos.y) / stepY);
    if (column < 0 || column >= info.columns || row < 0 || row >= info.rows) return;
    const int cell = row * std::max(1, info.columns) + column;
    if (!canLandOn(cell)) return;

    row_ = row;
    column_ = column;
    confirm();
}

"""
if "void SelectScreen::touch(" not in select_c:
    anchor = "void SelectScreen::update(double dt, const InputState& input) {"
    if anchor not in select_c: raise RuntimeError("Could not find SelectScreen update")
    select_c = select_c.replace(anchor, select_touch + anchor, 1)

# Draw a back chip and concise Spanish instructions on character select.
select_draw_anchor = "    if (info.fadeInTime > 0 && fade_ < info.fadeInTime) {"
select_draw = """    renderer.fillRect(7.0f, 7.0f, 57.0f, 22.0f, Color::rgba8(20, 28, 48, 230));
    renderer.fillRect(7.0f, 7.0f, 57.0f, 1.0f, Color::rgba8(120, 220, 255));
    if (Font* backFont = fonts.get(1)) {
        backFont->draw(renderer, 15.0f, 13.0f, "< VOLVER", 0, TextAlign::Left,
                       Color{1.0f, 1.0f, 1.0f, 1.0f});
        backFont->draw(renderer, middleX, 218.0f, "TOCA UN PERSONAJE PARA ELEGIR", 0,
                       TextAlign::Center, kHintColor);
    }

"""
if select_draw_anchor not in select_c: raise RuntimeError("Could not find SelectScreen draw fade anchor")
select_c = select_c.replace(select_draw_anchor, select_draw + select_draw_anchor, 1)
select_cpp.write_text(select_c, encoding="utf-8")

# Stage selection uses the same tap-to-choose and visible back affordance.
stage_header = ROOT / "app/src/main/cpp/engine/screens/stage_select_screen.h"
stage_h = stage_header.read_text(encoding="utf-8")
stage_decl = "    void update(double dt, const InputState& input) override;\n    void draw(Renderer& renderer) override;"
if stage_decl not in stage_h: raise RuntimeError("Could not find StageSelectScreen declarations")
stage_h = stage_h.replace(
    stage_decl,
    stage_decl + "\n    void touch(const std::vector<touchpad::Contact>& contacts) override;\n    [[nodiscard]] bool acceptsTouchInput() const override { return true; }"
)
stage_h = stage_h.replace("    long long tick_ = 0;", "    long long tick_ = 0;\n    int lastTouchFinger_ = -1;")
stage_header.write_text(stage_h, encoding="utf-8")

stage_cpp = ROOT / "app/src/main/cpp/engine/screens/stage_select_screen.cpp"
stage_c = stage_cpp.read_text(encoding="utf-8")
stage_touch = """void StageSelectScreen::touch(const std::vector<touchpad::Contact>& contacts) {
    if (contacts.empty()) {
        lastTouchFinger_ = -1;
        return;
    }
    const touchpad::Contact& finger = contacts.front();
    if (finger.id == lastTouchFinger_ || launched_ || engine() == nullptr) return;
    lastTouchFinger_ = finger.id;

    float x = 0.0f;
    float y = 0.0f;
    engine()->renderer().framebufferToVirtual(finger.x, finger.y, &x, &y);
    if (x >= 8.0f && x <= 62.0f && y >= 8.0f && y <= 29.0f) {
        if (onCancel_) onCancel_();
        engine()->popScreen();
        return;
    }

    const int row = static_cast<int>((y - kListTop) / kRowStep);
    if (row < 0 || row >= kVisibleRows) return;
    const int index = firstVisible_ + row;
    if (index < 0 || index >= stageCount()) return;
    selected_ = index;
    choose(stageAt(selected_));
}

"""
if "void StageSelectScreen::touch(" not in stage_c:
    anchor = "void StageSelectScreen::update(double dt, const InputState& input) {"
    if anchor not in stage_c: raise RuntimeError("Could not find StageSelectScreen update")
    stage_c = stage_c.replace(anchor, stage_touch + anchor, 1)

stage_draw_anchor = "    if (font != nullptr) {\n        font->draw(renderer, middleX, kHeadingY, \"SELECT STAGE\""
stage_draw = """    renderer.fillRect(7.0f, 7.0f, 57.0f, 22.0f, Color::rgba8(20, 28, 48, 230));
    renderer.fillRect(7.0f, 7.0f, 57.0f, 1.0f, Color::rgba8(120, 220, 255));
"""
if stage_draw_anchor not in stage_c: raise RuntimeError("Could not find StageSelectScreen draw heading")
stage_c = stage_c.replace(stage_draw_anchor, stage_draw + stage_draw_anchor, 1)
stage_c = stage_c.replace('"SELECT STAGE"', '"ELEGIR ESCENARIO"')
stage_c = stage_c.replace('"UP/DOWN TO CHOOSE - A TO FIGHT - B TO GO BACK"',
                          '"TOCA UN ESCENARIO PARA PELEAR"')
stage_c = stage_c.replace('"SELECT STAGE"', '"ELEGIR ESCENARIO"')
# Add the back label after the stage font has been resolved.
stage_c = stage_c.replace(
    '    if (font != nullptr) {\n        font->draw(renderer, middleX, kHeadingY, "ELEGIR ESCENARIO"',
    '    if (font != nullptr) {\n        font->draw(renderer, 15.0f, 13.0f, "< VOLVER", 0, TextAlign::Left, kTextColor);\n        font->draw(renderer, middleX, kHeadingY, "ELEGIR ESCENARIO"',
    1
)
stage_cpp.write_text(stage_c, encoding="utf-8")


print("Naruto Ultimate Fighter branding applied.")

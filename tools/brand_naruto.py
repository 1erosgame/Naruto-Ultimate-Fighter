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
    """Create a colorful, readable pixel-art Konoha title scene."""
    from PIL import Image, ImageDraw
    source = Image.new("RGB", (80, 60), (91, 151, 194))
    d = ImageDraw.Draw(source)
    # Sky, distant mountains and Hokage monument.
    d.rectangle((0, 0, 79, 30), fill=(103, 169, 207))
    d.rectangle((0, 26, 79, 43), fill=(80, 139, 111))
    d.polygon([(0, 31), (12, 17), (24, 30), (37, 14), (51, 31), (65, 18), (79, 30)], fill=(93, 117, 119))
    d.polygon([(0, 34), (13, 22), (27, 35), (42, 21), (58, 34), (72, 23), (79, 29)], fill=(125, 145, 130))
    # Village buildings with warm tiled roofs.
    for x, y, w, h in [(1,34,17,15),(20,31,16,18),(43,33,15,16),(63,35,16,14)]:
        d.rectangle((x,y,x+w,y+h), fill=(224, 190, 139))
        d.polygon([(x-2,y+2),(x+w//2,y-5),(x+w+2,y+2)], fill=(151,65,52))
        d.line((x,y+5,x+w,y+5), fill=(116,77,62))
        d.rectangle((x+4,y+8,x+7,y+12), fill=(74,111,137))
    # Trees and ground.
    for x,y in [(3,31),(17,34),(39,33),(59,32),(76,34)]:
        d.rectangle((x,y,x+2,48), fill=(92,65,43))
        d.rectangle((x-3,y-5,x+5,y+2), fill=(45,112,69))
    d.rectangle((0,49,79,59), fill=(104,82,58))
    d.line((0,49,79,49), fill=(174,139,87))
    # Pixel-art Naruto, orange outfit, left side.
    d.rectangle((7,43,11,56), fill=(37,39,53)); d.rectangle((15,43,19,56), fill=(37,39,53))
    d.rectangle((6,34,20,47), fill=(230,111,31)); d.rectangle((8,27,18,36), fill=(239,184,139))
    d.polygon([(7,29),(8,22),(12,26),(15,20),(19,27),(21,30),(17,28),(14,30)], fill=(246,198,65))
    d.rectangle((9,29,11,30), fill=(36,35,46)); d.rectangle((16,29,18,30), fill=(36,35,46))
    d.rectangle((10,25,18,26), fill=(51,53,65)); d.rectangle((12,25,16,26), fill=(183,194,202))
    d.line((13,36,13,45), fill=(255,187,67))
    # Pixel-art Sasuke, dark hair and blue outfit, right side.
    d.rectangle((61,43,65,56), fill=(33,36,49)); d.rectangle((70,43,74,56), fill=(33,36,49))
    d.rectangle((59,34,75,47), fill=(49,77,132)); d.rectangle((63,27,72,36), fill=(238,184,144))
    d.polygon([(60,29),(61,21),(66,26),(69,19),(76,27),(73,31),(70,27),(66,30)], fill=(34,34,48))
    d.rectangle((64,29,66,30), fill=(168,39,48)); d.rectangle((70,29,72,30), fill=(39,39,52))
    d.rectangle((63,25,72,26), fill=(47,47,60)); d.rectangle((66,25,69,26), fill=(180,190,203))
    d.line((67,36,67,45), fill=(106,143,201))
    # Scale nearest-neighbour for crisp pixels, then map into engine palette.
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

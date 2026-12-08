#!/usr/bin/env python3
"""Generate EP11 Dual Covers: cover.png (16:9 1920x1080) & cover-4x3.png (4:3 1440x1080)
from the Blender Cycles hero frame (Ignis / Dragon / Twilight Portal)."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]


def get_font(sz):
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def build_cover(hero_png, out_png, w, h):
    base = Image.open(hero_png).convert("RGBA")
    # Center-crop to target aspect ratio, then Lanczos resize
    bw, bh = base.size
    target_ar = w / h
    cur_ar = bw / bh
    if cur_ar > target_ar:
        nw = int(bh * target_ar)
        x0 = (bw - nw) // 2
        base = base.crop((x0, 0, x0 + nw, bh))
    else:
        nh = int(bw / target_ar)
        y0 = (bh - nh) // 2
        base = base.crop((0, y0, bw, y0 + nh))
    base = base.resize((w, h), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay, "RGBA")
    # Cinema vignette gradient at bottom & top
    for y in range(h):
        if y < int(h * 0.22):
            a = int(170 * (1.0 - y / (h * 0.22)))
            d.line([(0, y), (w, y)], fill=(6, 8, 16, a))
        elif y > int(h * 0.56):
            f = (y - h * 0.56) / (h * 0.44)
            a = int(225 * (f ** 1.2))
            d.line([(0, y), (w, y)], fill=(6, 8, 16, a))

    # Top-left Episode Series Tag
    pad = int(w * 0.042)
    f_tag = get_font(int(h * 0.036))
    tag_txt = "我的世界小游戏起源 · EP11"
    tb = d.textbbox((0, 0), tag_txt, font=f_tag)
    d.rounded_rectangle((pad, pad, pad + (tb[2] - tb[0]) + 40, pad + (tb[3] - tb[1]) + 24),
                        radius=10, fill=(14, 22, 38, 215), outline=(66, 226, 255, 240), width=3)
    d.text((pad + 20, pad + 10), tag_txt, font=f_tag, fill=(116, 244, 255, 255))

    # Big Punchy Title at Bottom
    f_big = get_font(int(h * 0.092))
    f_sub = get_font(int(h * 0.044))
    t1 = "三大硬核 RPG 模组"
    t2 = "暮色森林 × 冰与火之歌 × 灾变 · 4.4亿下载底层拆解"

    # Drop shadow + crisp gold-white headline
    y_t1 = int(h * 0.72)
    y_t2 = int(h * 0.85)
    for dx, dy in [(-4, 4), (4, 4), (0, 6)]:
        d.text((pad + dx, y_t1 + dy), t1, font=f_big, fill=(0, 0, 0, 215))
    d.text((pad, y_t1), t1, font=f_big, fill=(255, 216, 98, 255))

    for dx, dy in [(-3, 3), (3, 3)]:
        d.text((pad + dx, y_t2 + dy), t2, font=f_sub, fill=(0, 0, 0, 215))
    d.text((pad, y_t2), t2, font=f_sub, fill=(242, 248, 255, 255))

    out = Image.alpha_composite(base, overlay).convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    out.save(out_png, quality=96)
    print(f"[COVER] {w}x{h} -> {out_png}")


def main():
    hero_png = sys.argv[1]
    out_dir = sys.argv[2]
    build_cover(hero_png, os.path.join(out_dir, "cover.png"), 1920, 1080)
    build_cover(hero_png, os.path.join(out_dir, "cover-4x3.png"), 1440, 1080)


if __name__ == "__main__":
    main()

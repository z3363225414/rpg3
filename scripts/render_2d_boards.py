#!/usr/bin/env python3
"""Render ultra-crisp 1920x1080 native 60fps Animated 2D Documentary Breakdown Boards
for EP11 (tf_lock, iaf_forge, cat_eyes, cat_mech).
Safe subtitle zone preserved cleanly (all content strictly above y=890 so subtitles never collide).
"""
import argparse
import json
import math
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 60

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_CACHE = {}


def get_font(size):
    if size in FONT_CACHE:
        return FONT_CACHE[size]
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                FONT_CACHE[size] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    FONT_CACHE[size] = f
    return f


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def col_a(rgb, a):
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(clamp(a, 0, 255)))


def draw_bg_grid(img, d, t, accent, bg_top=(10, 14, 24), bg_bot=(6, 8, 15)):
    # Subtle dark obsidian gradient + animated drafting grid + drifting sparks
    for y in range(0, H, 12):
        f = y / H
        r = int(bg_top[0] * (1 - f) + bg_bot[0] * f)
        g = int(bg_top[1] * (1 - f) + bg_bot[1] * f)
        b = int(bg_top[2] * (1 - f) + bg_bot[2] * f)
        d.rectangle((0, y, W, y + 12), fill=(r, g, b, 255))
    # Subtle parallax grid lines (dimmed RGB so grid stays ultra-clean matte)
    gx_col = (int(bg_top[0] + accent[0] * 0.14), int(bg_top[1] + accent[1] * 0.14), int(bg_top[2] + accent[2] * 0.14), 255)
    ox = int((t * 14) % 80)
    for x in range(-ox, W + 80, 80):
        d.line([(x, 0), (x, H)], fill=gx_col, width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=gx_col, width=1)
    # Ambient drifting particles
    for k in range(28):
        px = int(((k * 173 + t * (18 + (k % 5) * 7)) % (W + 60)) - 30)
        py = int((H - ((k * 97 + t * (22 + (k % 4) * 9)) % (H + 60))))
        rad = 2 + (k % 3)
        pulse = 0.5 + 0.5 * math.sin(t * 3.0 + k)
        d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=col_a(accent, 45 + 75 * pulse))


def draw_header(d, title, subtitle, badge, accent, alpha=1.0):
    f_title = get_font(44)
    f_sub = get_font(22)
    f_badge = get_font(24)
    d.rounded_rectangle((72, 38, W - 72, 146), radius=16,
                        fill=(14, 18, 30, int(225 * alpha)),
                        outline=col_a(accent, int(195 * alpha)), width=2)
    d.rectangle((92, 58, 100, 126), fill=col_a(accent, int(255 * alpha)))
    d.text((120, 50), title, font=f_title, fill=(246, 248, 255, int(255 * alpha)))
    d.text((122, 108), subtitle, font=f_sub, fill=(168, 182, 204, int(235 * alpha)))

    tb = d.textbbox((0, 0), badge, font=f_badge)
    bw = tb[2] - tb[0] + 44
    bx = W - 96 - bw
    d.rounded_rectangle((bx, 64, bx + bw, 114), radius=10,
                        fill=col_a(accent, int(48 * alpha)),
                        outline=col_a(accent, int(220 * alpha)), width=2)
    d.text((bx + 22, 74), badge, font=f_badge, fill=(248, 250, 255, int(255 * alpha)))


def draw_card(d, rect, title, accent, alpha=1.0, fill=(16, 22, 34)):
    if alpha <= 0.02:
        return
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=14,
                        fill=(fill[0], fill[1], fill[2], int(222 * alpha)),
                        outline=col_a(accent, int(195 * alpha)), width=2)
    if title:
        d.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 48), radius=12,
                            fill=col_a(accent, int(42 * alpha)))
        d.text((x0 + 20, y0 + 11), title, font=get_font(23), fill=(246, 249, 255, int(255 * alpha)))


# ==============================================================================
# BOARD 1: tf_lock — Twilight Forest Progression Tree & Biome Barriers
# ==============================================================================
def render_tf_lock(img, d, t, dur):
    accent = (56, 218, 186)
    warn = (255, 92, 82)
    draw_bg_grid(img, d, t, accent, (8, 20, 24), (5, 10, 14))
    u = t / max(0.1, dur)
    draw_header(d, "暮色森林 · 成就进度树与生态结界",
                "THE TWILIGHT FOREST  |  Benimatic 首发于 2011 年（Beta 1.7.3）",
                "CurseForge 2.14 亿+ 下载", accent, ease(t / 0.6))

    # Left Card: 2x2 Classic Portal Recipe (appears at u=0.06)
    a_port = ease((u - 0.05) / 0.10)
    draw_card(d, (72, 170, 520, 620), "经典入口 · 2×2 鲜花钻石门", accent, a_port)
    if a_port > 0.05:
        cx, cy = 296, 360
        cell = 56
        for gx in range(-2, 2):
            for gy in range(-2, 2):
                px, py = cx + gx * cell, cy + gy * cell
                is_water = gx in (-1, 0) and gy in (-1, 0)
                if is_water:
                    p = 0.7 + 0.3 * math.sin(t * 5.0 + gx + gy)
                    c = (int(40 * p), int(215 * p), int(245 * p), int(245 * a_port))
                    d.rounded_rectangle((px + 3, py + 3, px + cell - 3, py + cell - 3), radius=6, fill=c)
                else:
                    d.rounded_rectangle((px + 3, py + 3, px + cell - 3, py + cell - 3), radius=6,
                                        fill=(26, 76, 48, int(230 * a_port)), outline=(76, 175, 106, int(200 * a_port)))
                    fc = [(255, 212, 58), (245, 78, 96), (92, 224, 255)][(gx + gy) % 3]
                    d.ellipse((px + 18, py + 18, px + cell - 18, py + cell - 18), fill=col_a(fc, 240 * a_port))
        # Animated diamond icon pulsing at center
        dy = int(8 * math.sin(t * 4.5))
        pts = [(cx, cy - 26 + dy), (cx + 22, cy + dy), (cx, cy + 26 + dy), (cx - 22, cy + dy)]
        d.polygon(pts, fill=(110, 248, 255, int(255 * a_port)), outline=(255, 255, 255, int(255 * a_port)))
        d.text((108, 496), "① 挖出 2×2 浅水池，四周种满花朵", font=get_font(21), fill=(215, 238, 232, int(245 * a_port)))
        d.text((108, 534), "② 投入 1 颗钻石，引落雷激活传送门", font=get_font(21), fill=(115, 242, 235, int(245 * a_port)))

    # Bottom-Left Card: Biome Barrier Warning (appears at u=0.55)
    a_warn = ease((u - 0.52) / 0.12)
    draw_card(d, (72, 648, 520, 868), "越级惩罚 · 生态结界强制劝退", warn, a_warn, fill=(32, 14, 18))
    if a_warn > 0.05:
        pulse = 0.65 + 0.35 * math.sin(t * 6.5)
        d.text((96, 712), "• 强行闯入黑暗森林：永久失明 + 饥饿", font=get_font(19), fill=(255, 196, 188, int(245 * a_warn)))
        d.text((96, 752), "• 强行闯入极光雪林：暴风雪重度减速", font=get_font(19), fill=(255, 196, 188, int(245 * a_warn)))
        d.text((96, 792), "• 越级踏入高地：穿透掩体酸雨持续掉血", font=get_font(19),
               fill=(255, int(110 + 90 * pulse), 95, int(255 * a_warn)))

    # Right Main Panel: Strict Boss Progression Tree (reveals progressively u=0.20..0.75)
    a_tree = ease((u - 0.18) / 0.12)
    draw_card(d, (556, 170, W - 72, 868), "硬核 RPG 秩序核心 · 成就锁死的主线 Boss 进度树", accent, a_tree)
    if a_tree > 0.05:
        nodes = [
            (610, 480, 185, 84, "1. 娜迦", "娜迦庭院", (74, 214, 130), 0.22),
            (855, 480, 200, 84, "2. 暮色巫妖", "破盾解锁三分支", (166, 114, 255), 0.30),
            (1140, 275, 210, 76, "3A. 米诺菇", "迷宫地下城", (255, 174, 66), 0.40),
            (1410, 275, 205, 76, "九头蛇", "火焰沼泽 3→7头", (255, 102, 54), 0.48),
            (1140, 480, 210, 76, "3B. 幻影骑士", "哥布林要塞", (130, 162, 230), 0.44),
            (1410, 480, 205, 76, "暮色恶魂", "黑暗高塔", (230, 88, 120), 0.52),
            (1140, 685, 210, 76, "3C. 雪怪首领", "雪怪洞穴", (98, 216, 255), 0.48),
            (1410, 685, 205, 76, "冰雪女王", "极光宫殿", (136, 232, 255), 0.56),
            (1665, 480, 155, 116, "终局高地", "解除酸雨\n荆棘之地", (255, 214, 82), 0.65),
        ]
        # Connecting lines
        edges = [
            ((795, 522), (855, 522), 0.28),
            ((1055, 522), (1140, 313), 0.38),
            ((1055, 522), (1140, 518), 0.42),
            ((1055, 522), (1140, 723), 0.46),
            ((1350, 313), (1410, 313), 0.46),
            ((1350, 518), (1410, 518), 0.50),
            ((1350, 723), (1410, 723), 0.54),
            ((1615, 313), (1665, 518), 0.62),
            ((1615, 518), (1665, 538), 0.62),
            ((1615, 723), (1665, 558), 0.62),
        ]
        for (x0, y0), (x1, y1), tu in edges:
            ea = ease((u - tu) / 0.08)
            if ea > 0.02:
                mx = x0 + (x1 - x0) * ea
                my = y0 + (y1 - y0) * ea
                d.line([(x0, y0), (mx, my)], fill=col_a(accent, 210 * ea), width=4)

        for nx, ny, nw, nh, t1, t2, nc, tu in nodes:
            na = ease((u - tu) / 0.08)
            if na <= 0.02:
                continue
            d.rounded_rectangle((nx, ny, nx + nw, ny + nh), radius=10,
                                fill=(20, 28, 42, int(235 * na)),
                                outline=col_a(nc, int(235 * na)), width=3)
            d.text((nx + 14, ny + 12), t1, font=get_font(22), fill=(248, 250, 255, int(255 * na)))
            d.text((nx + 14, ny + 44), t2, font=get_font(17), fill=col_a(nc, int(245 * na)))


# ==============================================================================
# BOARD 2: iaf_forge — Dragon Egg Hatching & 3x3x3 Live-Dragon Forge Blueprint
# ==============================================================================
def render_iaf_forge(img, d, t, dur):
    accent = (255, 148, 46)
    draw_bg_grid(img, d, t, accent, (22, 13, 12), (10, 7, 10))
    u = t / max(0.1, dur)
    draw_header(d, "冰与火之歌 · 元素孵蛋与 3×3×3 龙钢锻炉",
                "ICE AND FIRE: DRAGONS  |  Alexthe666 & Raptorfarian（2016–2017 首发）",
                "CurseForge 1.10 亿+ 下载", accent, ease(t / 0.6))

    # Left Column: 3-Element Dragon Egg Hatching Rules (u=0.04..0.38)
    a_egg = ease((u - 0.03) / 0.10)
    draw_card(d, (72, 170, 620, 868), "三系龙蛋 · 绑定自然元素孵化", accent, a_egg)
    eggs = [
        ("火龙蛋", "置于燃烧的烈火中持续加热", (255, 96, 36), 0.08, 245),
        ("冰龙蛋", "浸入清水方块并冻结成冰块", (68, 214, 255), 0.18, 455),
        ("电龙蛋", "露天放置在雷雨天气中引雷唤醒", (176, 108, 255), 0.28, 665),
    ]
    for title, desc, ec, tu, ey in eggs:
        ea = ease((u - tu) / 0.10)
        if ea <= 0.02:
            continue
        pulse = 0.65 + 0.35 * math.sin(t * 5.0 + ey)
        d.rounded_rectangle((102, ey, 590, ey + 172), radius=12,
                            fill=(24, 18, 24, int(230 * ea)),
                            outline=col_a(ec, int((170 + 80 * pulse) * ea)), width=3)
        # Stylized Glowing Egg icon
        d.ellipse((128, ey + 34, 216, ey + 142), fill=col_a(ec, int(225 * ea)),
                  outline=(255, 248, 232, int(220 * ea)), width=3)
        d.ellipse((146, ey + 56, 172, ey + 92), fill=(255, 255, 255, int(90 * ea)))
        d.text((242, ey + 40), title, font=get_font(30), fill=(250, 250, 255, int(255 * ea)))
        d.text((242, ey + 90), desc, font=get_font(21), fill=col_a(ec, int(245 * ea)))

    # Right Main Panel: 3x3x3 Dragon Forge Multiblock & Live Dragon Breath Flow (u=0.38..1.0)
    a_fg = ease((u - 0.36) / 0.12)
    draw_card(d, (656, 170, W - 72, 868), "装备革命 · 3×3×3 多方块活体龙钢锻炉", accent, a_fg)
    if a_fg > 0.05:
        # Top comparison banner: Vanilla vs Dragon Forge
        d.rounded_rectangle((696, 242, 1210, 326), radius=10,
                            fill=(38, 22, 24, int(220 * a_fg)), outline=(235, 84, 84, int(200 * a_fg)), width=2)
        d.text((720, 260), "原版：3×3 工作台摆好材料 1 秒出货", font=get_font(22), fill=(215, 168, 168, int(230 * a_fg)))
        d.line([(716, 276), (1188, 276)], fill=(255, 76, 76, int(230 * a_fg)), width=3)

        d.rounded_rectangle((1240, 242, W - 108, 326), radius=10,
                            fill=(28, 36, 22, int(225 * a_fg)), outline=(112, 235, 134, int(220 * a_fg)), width=2)
        d.text((1264, 260), "龙钢锻炉：必须牵引 3 阶段+ 活体巨龙吐息点火！", font=get_font(22), fill=(156, 252, 174, int(255 * a_fg)))

        # Stylized 3x3x3 Multiblock Grid on center-left + Live Dragon Breath Beam!
        bx, by = 1120, 415
        bs = 66
        for row in range(3):
            for col in range(3):
                px, py = bx + col * bs, by + row * bs
                is_core = (row == 1 and col == 1)
                is_ap = (row == 1 and col == 0)
                if is_core:
                    fc = (255, 124, 34)
                    lbl = "核心"
                elif is_ap:
                    fc = (255, 206, 74)
                    lbl = "炉口"
                else:
                    fc = (72, 64, 78)
                    lbl = "龙砖"
                d.rounded_rectangle((px + 3, py + 3, px + bs - 3, py + bs - 3), radius=7,
                                    fill=col_a(fc, 235 * a_fg), outline=(255, 226, 170, int(180 * a_fg)), width=2)
                d.text((px + 13, py + 20), lbl, font=get_font(19), fill=(255, 252, 244, int(255 * a_fg)))

        # Animated Dragon Breath Stream shooting from left (Dragon node) into Forge Aperture (u > 0.62)
        a_br = ease((u - 0.60) / 0.12)
        d.rounded_rectangle((700, 442, 955, 585), radius=14,
                            fill=(46, 20, 16, int(235 * a_fg)), outline=(255, 96, 38, int(235 * a_fg)), width=3)
        d.text((734, 468), "3~5 阶段活体巨龙", font=get_font(24), fill=(255, 224, 198, int(255 * a_fg)))
        d.text((734, 514), "持续喷吐火/冰/电龙息", font=get_font(20), fill=(255, 148, 72, int(245 * a_fg)))
        if a_br > 0.05:
            beam_x1 = 955 + int((1120 - 955) * a_br)
            w_pulse = 12 + int(6 * math.sin(t * 14.0))
            d.rectangle((955, 514 - w_pulse, beam_x1, 514 + w_pulse), fill=(255, 118, 24, int(220 * a_br)))
            d.rectangle((955, 514 - w_pulse // 2, beam_x1, 514 + w_pulse // 2), fill=(255, 238, 168, int(245 * a_br)))

        # Smelting Output Card on far right
        a_out = ease((u - 0.72) / 0.12)
        if a_out > 0.05:
            d.line([(1325, 514), (1415, 514)], fill=(255, 188, 68, int(245 * a_out)), width=5)
            d.rounded_rectangle((1420, 405, W - 108, 625), radius=14,
                                fill=(34, 24, 16, int(240 * a_out)), outline=(255, 196, 68, int(250 * a_out)), width=3)
            d.text((1452, 430), "熔炼配方", font=get_font(26), fill=(255, 214, 108, int(255 * a_out)))
            d.text((1452, 476), "铁锭 + 对应元素龙血", font=get_font(22), fill=(238, 242, 250, int(255 * a_out)))
            d.text((1452, 516), "↓  活体龙息驱动", font=get_font(20), fill=(255, 138, 56, int(245 * a_out)))
            d.text((1452, 558), "火 / 冰 / 电 龙钢锭", font=get_font(28), fill=(116, 244, 255, int(255 * a_out)))

        # Bottom summary strip
        d.rounded_rectangle((696, 688, W - 108, 825), radius=12,
                            fill=(22, 18, 28, int(225 * a_fg)), outline=col_a(accent, int(170 * a_fg)), width=2)
        d.text((726, 714), "完整闭环：深层地底讨伐四五阶段雌龙 → 收集龙蛋与龙血 → 按元素孵化驯龙",
               font=get_font(22), fill=(242, 236, 224, int(245 * a_fg)))
        d.text((726, 762), "→ 搭建 3×3×3 龙钢锻炉 → 活体巨龙吐息冶炼 → 锻造顶级龙钢神兵与护甲",
               font=get_font(22), fill=(255, 188, 92, int(255 * a_fg)))


# ==============================================================================
# BOARD 3: cat_eyes — Cataclysm Tri-Dimension Eyes of Tracking & 7 Mega-Dungeons
# ==============================================================================
def render_cat_eyes(img, d, t, dur):
    accent = (196, 98, 255)
    draw_bg_grid(img, d, t, accent, (16, 10, 26), (8, 6, 14))
    u = t / max(0.1, dur)
    draw_header(d, "灾变 · 跨维度「寻踪之眼」与七大 Boss 遗迹",
                "L_ENDER'S CATACLYSM  |  mcl_ender 首发于 2021 年 12 月",
                "CurseForge 1.23 亿+ 下载", accent, ease(t / 0.6))

    # Central Pulsing Tracking Eye
    cx, cy = W // 2, 520
    a_eye = ease((u - 0.10) / 0.14)
    if a_eye > 0.04:
        for r_ring, sp in [(108, 1.4), (82, -2.0)]:
            pulse = 0.65 + 0.35 * math.sin(t * 4.0 * sp)
            d.ellipse((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring),
                      outline=col_a(accent, int((110 + 110 * pulse) * a_eye)), width=3)
        d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(36, 18, 62, int(240 * a_eye)),
                  outline=(236, 174, 255, int(245 * a_eye)), width=3)
        d.ellipse((cx - 24, cy - 36, cx + 24, cy + 36), fill=(116, 240, 255, int(255 * a_eye)))
        d.ellipse((cx - 8, cy - 24, cx + 8, cy + 24), fill=(12, 10, 24, int(255 * a_eye)))
        d.text((cx - 66, cy + 120), "寻踪之眼体系", font=get_font(22), fill=(238, 212, 255, int(255 * a_eye)))

    # 7 Mega-Dungeons distributed cleanly across 3 Dimension Columns
    dungeons = [
        # Left: Nether (Orange-Red)
        (88, 210, 470, 140, "下界 · 下界熔炉", "下界合金巨兽  Netherite Monstrosity", (255, 114, 48), 0.25),
        (88, 390, 470, 155, "下界 · 烈焰竞技场", "焰魔 Ignis（燃灰祭坛召唤 · 三阶段）", (255, 86, 42), 0.34),
        # Bottom-Left: The End (Violet)
        (88, 610, 470, 155, "末地 · 破败要塞", "末影守卫 Ender Guardian（虚空震荡）", (188, 110, 255), 0.43),
        # Right: Overworld (Cyan / Frost / Gold / Steel)
        (W - 558, 190, 470, 132, "主世界 · 深海沉没之城", "利维坦 Leviathan", (56, 206, 255), 0.50),
        (W - 558, 355, 470, 132, "主世界 · 冰霜监狱", "咒翼灵骸 Maledictus", (126, 232, 255), 0.58),
        (W - 558, 520, 470, 132, "主世界 · 远古工厂", "先驱者 The Harbinger", (255, 92, 128), 0.64),
        (W - 558, 685, 470, 132, "主世界 · 诅咒金字塔", "远古遗魂 Ancient Remnant", (255, 204, 78), 0.70),
    ]
    for dx, dy, dw, dh, loc, boss, dc, tu in dungeons:
        da = ease((u - tu) / 0.10)
        if da <= 0.02:
            continue
        # Sightline from central eye to dungeon card
        ex = dx + dw if dx < cx else dx
        ey = dy + dh // 2
        lx = cx + (ex - cx) * da
        ly = cy + (ey - cy) * da
        d.line([(cx, cy), (lx, ly)], fill=col_a(dc, int(175 * da)), width=3)

        d.rounded_rectangle((dx, dy, dx + dw, dy + dh), radius=12,
                            fill=(18, 18, 32, int(235 * da)), outline=col_a(dc, int(235 * da)), width=3)
        d.text((dx + 22, dy + 22), loc, font=get_font(21), fill=col_a(dc, int(245 * da)))
        d.text((dx + 22, dy + 62), boss, font=get_font(24), fill=(248, 250, 255, int(255 * da)))


# ==============================================================================
# BOARD 4: cat_mech — Ignis Blazing Brand Armor Shred (5 Stacks -> 0%) & Incinerator
# ==============================================================================
def render_cat_mech(img, d, t, dur):
    accent = (34, 218, 255)
    fire = (255, 108, 42)
    draw_bg_grid(img, d, t, accent, (10, 16, 28), (6, 9, 16))
    u = t / max(0.1, dur)
    draw_header(d, "灾变 · 「炽热烙印」破甲模型与机械融合砧",
                "魂系多阶段动作机制拆解  |  彻底终结满附魔站桩硬扛",
                "Blazing Brand V = -100% 护甲", accent, ease(t / 0.6))

    # Left Card: Live Animated Armor Shred Meter (100% -> 0% across 5 stacks!)
    a_left = ease((u - 0.04) / 0.10)
    draw_card(d, (72, 175, 1020, 865), "炽热烙印（Blazing Brand）实时护甲崩塌演示", fire, a_left)
    if a_left > 0.05:
        # Stack progression from 0 to 5 between u=0.14 and u=0.58
        stacks_f = clamp((u - 0.14) / 0.44, 0.0, 1.0) * 5.0
        stacks_i = int(round(stacks_f))
        remain_pct = max(0.0, 100.0 - stacks_f * 20.0)

        # 5 Stack Badges
        for s in range(1, 6):
            bx = 112 + (s - 1) * 172
            active = stacks_f >= (s - 0.15)
            bc = fire if active else (75, 82, 98)
            d.rounded_rectangle((bx, 260, bx + 148, 368), radius=12,
                                fill=(44, 20, 18, 240) if active else (20, 24, 34, 210),
                                outline=col_a(bc, 245), width=3)
            t_top = f"烙印 {s} 层"
            t_bot = f"-{s * 20}% 甲"
            tb1 = d.textbbox((0, 0), t_top, font=get_font(22))
            tb2 = d.textbbox((0, 0), t_bot, font=get_font(23))
            d.text((bx + (148 - (tb1[2] - tb1[0])) // 2, 276), t_top, font=get_font(22), fill=(255, 242, 232) if active else (130, 138, 152))
            d.text((bx + (148 - (tb2[2] - tb2[0])) // 2, 318), t_bot, font=get_font(23), fill=(255, 116, 62) if active else (105, 114, 128))

        # Big Armor Defense Bar shrinking to ZERO!
        bar_x, bar_y, bar_w, bar_h = 112, 430, 868, 56
        d.text((bar_x, bar_y - 42), "满附魔下界合金护甲 + 护甲韧性剩余防御：", font=get_font(24), fill=(232, 240, 250))
        pct_txt = f"{int(round(remain_pct))}%"
        d.text((bar_x + bar_w - 110, bar_y - 46), pct_txt, font=get_font(34),
               fill=(255, 72, 68) if remain_pct < 25 else (82, 236, 255))
        d.rounded_rectangle((bar_x, bar_y, bar_x + bar_w, bar_y + bar_h), radius=10,
                            fill=(22, 26, 38, 240), outline=(120, 135, 160, 200), width=2)
        fw = int(bar_w * (remain_pct / 100.0))
        if fw > 8:
            bc = (54, 214, 255) if remain_pct > 50 else ((255, 162, 46) if remain_pct > 20 else (255, 62, 62))
            d.rounded_rectangle((bar_x + 4, bar_y + 4, bar_x + fw - 4, bar_y + bar_h - 4), radius=7, fill=col_a(bc, 250))
        elif stacks_i >= 5:
            pulse = 0.6 + 0.4 * math.sin(t * 9.0)
            d.text((bar_x + 310, bar_y + 12), "防线彻底清零！", font=get_font(28),
                   fill=(255, int(68 + 80 * pulse), 68, 255))

        # Boss Lifesteal & Tactics Callout (u > 0.56)
        a_ls = ease((u - 0.54) / 0.12)
        if a_ls > 0.04:
            d.rounded_rectangle((112, 540, 980, 685), radius=12,
                                fill=(18, 34, 28, int(235 * a_ls)), outline=(76, 238, 148, int(235 * a_ls)), width=3)
            d.text((144, 566), "双重惩罚 · 吸血回血机制", font=get_font(26), fill=(116, 252, 172, int(255 * a_ls)))
            d.text((144, 616), "焰魔攻击携带「炽热烙印」的玩家时，会按层数回复自身生命值", font=get_font(21),
                   fill=(228, 248, 236, int(245 * a_ls)))

        d.rounded_rectangle((112, 718, 980, 830), radius=12,
                            fill=(20, 26, 40, int(225 * a_left)), outline=col_a(accent, int(185 * a_left)), width=2)
        d.text((144, 742), "设计意图：废除“满级神装站桩互砍”，逼出读招、走位与破盾反击。",
               font=get_font(22), fill=(182, 236, 255, int(250 * a_left)))

    # Right Card: Mechanical Fusion Anvil -> The Incinerator (u > 0.62)
    a_right = ease((u - 0.60) / 0.14)
    draw_card(d, (1056, 175, W - 72, 865), "正反馈终局 · 机械融合砧锻造神器", accent, a_right)
    if a_right > 0.04:
        # 3 Ignitium Ingots Drop Card
        d.rounded_rectangle((1096, 255, W - 112, 390), radius=12,
                            fill=(36, 22, 18, int(235 * a_right)), outline=(255, 144, 52, int(235 * a_right)), width=2)
        d.text((1128, 276), "击杀焰魔必掉战利品", font=get_font(22), fill=(255, 176, 92, int(245 * a_right)))
        d.text((1128, 320), "3× 狱炎锭（Ignitium Ingot）", font=get_font(30), fill=(255, 244, 226, int(255 * a_right)))

        d.text((1400, 412), "↓  送入「机械融合砧」", font=get_font(24), fill=col_a(accent, int(250 * a_right)))

        # The Incinerator Weapon Tooltip Card
        pulse = 0.65 + 0.35 * math.sin(t * 5.0)
        d.rounded_rectangle((1096, 466, W - 112, 825), radius=14,
                            fill=(18, 12, 28, int(242 * a_right)),
                            outline=(int(255 * pulse), int(126 + 70 * pulse), 48, int(255 * a_right)), width=3)
        d.text((1130, 496), "焚炎大剑 · The Incinerator", font=get_font(32), fill=(255, 196, 86, int(255 * a_right)))
        d.text((1130, 548), "传奇主动技能大剑  |  永不损毁", font=get_font(21), fill=(112, 236, 255, int(245 * a_right)))
        d.line([(1130, 592), (W - 146, 592)], fill=(255, 138, 62, int(160 * a_right)), width=2)
        d.text((1130, 616), "• 右键蓄力挥斩：释放远程直线火焰冲击波", font=get_font(22), fill=(242, 244, 252, int(248 * a_right)))
        d.text((1130, 662), "• 命中附带「炽热烙印」减甲与灼烧效果", font=get_font(22), fill=(242, 244, 252, int(248 * a_right)))
        d.text((1130, 708), "• 击败 Boss → 亲手挥舞 Boss 同款招式", font=get_font(22), fill=(255, 198, 108, int(255 * a_right)))
        d.text((1130, 760), "让每一场苦战，都换来肉眼可见的玩法质变。", font=get_font(21), fill=(170, 196, 224, int(240 * a_right)))


BOARD_RENDERERS = {
    "tf_lock": render_tf_lock,
    "iaf_forge": render_iaf_forge,
    "cat_eyes": render_cat_eyes,
    "cat_mech": render_cat_mech,
}


def render_board_video(board_id, duration, out_mp4, preview_png=None):
    fn = BOARD_RENDERERS[board_id]
    if preview_png:
        img = Image.new("RGBA", (W, H), (8, 10, 18, 255))
        d = ImageDraw.Draw(img, "RGBA")
        fn(img, d, duration * 0.78, duration)
        img.convert("RGB").save(preview_png)
        print(f"[2D PREVIEW] {board_id} -> {preview_png}")
        return

    n_frames = max(1, int(round(duration * FPS)))
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
        "-video_track_timescale", "15360", out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in range(n_frames):
        t = f / FPS
        img = Image.new("RGBA", (W, H), (8, 10, 18, 255))
        d = ImageDraw.Draw(img, "RGBA")
        fn(img, d, t, duration)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg encode failed for 2D board {board_id}")
    print(f"[2D BOARD] {board_id}: {n_frames} frames ({duration:.2f}s @ {FPS}fps) -> {out_mp4}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--board", required=True, choices=list(BOARD_RENDERERS.keys()))
    p.add_argument("--duration", type=float, default=24.0)
    p.add_argument("--out", required=True)
    p.add_argument("--preview", action="store_true")
    args = p.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if args.preview:
        render_board_video(args.board, args.duration, None, preview_png=args.out)
    else:
        render_board_video(args.board, args.duration, args.out)


if __name__ == "__main__":
    main()

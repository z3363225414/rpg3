#!/usr/bin/env python3
"""Generate broadcast-grade ASS subtitles (with safe bottom margin above any letterbox,
S3 compliant!) and standard SRT from real ep11-rpg-mods/data/timeline.json.
Also injects subtle, non-intrusive top-left chapter badges during 3D Blender scenes
(never '示意画面', strictly real mod names & release years!).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ass_time(t):
    t = max(0.0, float(t))
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int(round((t - math.floor(t)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
        if s >= 60:
            s = 0
            m += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t):
    t = max(0.0, float(t))
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - math.floor(t)) * 1000))
    if ms >= 1000:
        ms = 0
        s += 1
        if s >= 60:
            s = 0
            m += 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


import math

BADGES_3D = {
    "open": ("EP11 · 硬核 RPG 模组神作拆解", "暮色森林 · 冰与火之歌 · 灾变"),
    "tf_boss": ("01 · 暮色森林（2011）", "暮色巫妖魔盾  &  火焰沼泽九头蛇"),
    "iaf_world": ("02 · 冰与火之歌（2016）", "主世界神话生态  &  五阶段巨龙"),
    "iaf_gear": ("02 · 冰与火之歌（2016）", "火 / 冰 / 电 三系龙钢神兵"),
    "cat_ignis": ("03 · 灾变（2021）", "烈焰竞技场  ·  三阶段焰魔（Ignis）"),
    "ending": ("EP11 · 三座硬核 RPG 丰碑", "探索秩序  ·  生态锻造  ·  魂系动作 Boss"),
}


def main(ep="ep11-rpg-mods"):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    out_dir = os.path.join(epdir, "out")
    os.makedirs(out_dir, exist_ok=True)

    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Narrator,Noto Sans CJK SC Bold,46,&H00F8FAFF,&H000000FF,&H000A0C12,&H90080A10,-1,0,0,0,100,100,1.2,0,1,3.2,1.6,2,90,90,46,1",
        "Style: BadgeTitle,Noto Sans CJK SC Bold,30,&H0074F4FF,&H000000FF,&H00080A12,&HA8080A14,-1,0,0,0,100,100,1.0,0,1,2.4,1.0,7,68,68,48,1",
        "Style: BadgeSub,Noto Sans CJK SC Bold,24,&H00E8EEF8,&H000000FF,&H00080A12,&HA8080A14,-1,0,0,0,100,100,0.8,0,1,2.0,1.0,7,68,68,86,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    srt_items = []
    idx = 1

    for sc in tl["scenes"]:
        sid = sc["id"]
        if sid in BADGES_3D:
            bt, bs = BADGES_3D[sid]
            s0 = sc["start"] + 0.35
            s1 = max(s0 + 1.0, sc["end"] - 0.35)
            ass_lines.append(f"Dialogue: 1,{ass_time(s0)},{ass_time(s1)},BadgeTitle,,0,0,0,,{{\\fad(350,350)}}{bt}")
            ass_lines.append(f"Dialogue: 1,{ass_time(s0)},{ass_time(s1)},BadgeSub,,0,0,0,,{{\\fad(350,350)}}{bs}")

    all_lines = tl.get("lines") or [ln for sc in tl["scenes"] for ln in sc.get("lines", [])]
    for ln in all_lines:
        st = ln["start"]
        et = ln["end"]
        txt = ln["sub"].strip()
        ass_lines.append(f"Dialogue: 2,{ass_time(st)},{ass_time(et)},Narrator,,0,0,0,,{{\\fad(80,80)}}{txt}")
        srt_items.append(f"{idx}\n{srt_time(st)} --> {srt_time(et)}\n{txt}\n")
        idx += 1

    ass_p = os.path.join(out_dir, "ep11-rpg-mods.ass")
    srt_p = os.path.join(out_dir, "ep11-rpg-mods-1080p60-完整.srt")
    with open(ass_p, "w", encoding="utf-8") as f:
        f.write("\n".join(ass_lines) + "\n")
    with open(srt_p, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_items))
    print(f"[SUBS] Wrote {idx - 1} lines -> {ass_p} & {srt_p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ep11-rpg-mods")

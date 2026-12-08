#!/usr/bin/env python3
"""Generate EP11 documentary sound & cine-score cues directly from real timeline.json."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(ep):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    scenes = {s["id"]: s for s in tl["scenes"]}

    cues = []

    def add(t, sfx, scene, name=None):
        item = {"t": round(float(t), 3), "sfx": sfx, "scene": scene}
        if name:
            item["name"] = name
        cues.append(item)

    score_map = {
        "open": "bloom",
        "tf_lock": "beyond",
        "tf_boss": "chain",
        "iaf_world": "beyond",
        "iaf_forge": "question",
        "iaf_gear": "bloom",
        "cat_eyes": "chain",
        "cat_ignis": "peak",
        "cat_mech": "chain",
        "ending": "outro",
    }

    for sc in tl["scenes"]:
        sid = sc["id"]
        t0 = sc["start"]
        if sid in score_map:
            add(max(0.2, t0 + 0.1), "score", sid, score_map[sid])
        if sid != "open":
            add(max(0.0, t0 - 0.15), "whoosh", sid)

        lines = sc.get("lines", [])
        if sid == "open":
            add(t0 + 1.4, "swell", sid)
            add(t0 + 2.4, "shatter", sid)
        elif sid == "tf_lock":
            for ln in lines[:3]:
                add(ln["start"] + 0.15, "ding", sid)
        elif sid == "tf_boss":
            if len(lines) >= 2:
                add(lines[1]["start"] + 0.3, "shatter", sid)
            if len(lines) >= 4:
                add(lines[3]["start"] + 0.2, "boom", sid)
        elif sid == "iaf_world":
            add(t0 + 0.5, "braam", sid)
        elif sid == "iaf_forge":
            for ln in lines[:3]:
                add(ln["start"] + 0.1, "place", sid)
            if len(lines) >= 5:
                add(lines[4]["start"] + 0.25, "swell", sid)
        elif sid == "iaf_gear":
            add(t0 + 0.4, "equip", sid)
            if len(lines) >= 3:
                add(lines[2]["start"] + 0.2, "ding", sid)
        elif sid == "cat_eyes":
            for ln in lines[:3]:
                add(ln["start"] + 0.15, "ding", sid)
        elif sid == "cat_ignis":
            add(t0 + 0.4, "braam", sid)
            if len(lines) >= 5:
                add(lines[4]["start"] + 0.1, "boom", sid)
        elif sid == "cat_mech":
            if len(lines) >= 2:
                add(lines[1]["start"] + 0.2, "shatter", sid)
            if len(lines) >= 4:
                add(lines[3]["start"] + 0.3, "equip", sid)
        elif sid == "ending":
            add(t0 + 0.3, "swell", sid)

    cues.sort(key=lambda c: c["t"])
    out_p = os.path.join(epdir, "data", "cues.json")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    with open(out_p, "w", encoding="utf-8") as f:
        json.dump(cues, f, ensure_ascii=False, indent=1)
    print(f"[EP11 CUES] Generated {len(cues)} cues -> {out_p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ep11-rpg-mods")

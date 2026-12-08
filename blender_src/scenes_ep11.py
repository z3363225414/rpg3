"""All 6 Blender 4.2 Cycles/EEVEE Cinema 3D Scenes for EP11:
  1. open       - Twilight Forest horizon panorama + 2x2 flower diamond portal
  2. tf_boss    - Twilight Lich (5 orbiting magic shields) + Fiery Swamp Hydra (3->7 heads)
  3. iaf_world  - Alpine mountain range + Crimson Fire Dragon atop gold treasure hoard
  4. iaf_gear   - Obsidian Mirror Hall 360-deg showcase of Fire / Ice / Lightning Dragonsteel swords
  5. cat_ignis  - Nether Burning Arena + Ignis (Shield Stance -> Phase 2/3 Blue Soul Fire surge!)
  6. ending     - Hall of Three RPG Legends panoramic pullback
Every scene uses horizon-spanning terrain (FEEDBACK #21), quaternion Steadicam, and zero awkward combat.
"""
import math
import random
import bpy
from mathutils import Vector

from textures_ep11 import build_ep11_materials
from voxel_kit import (
    add_box, add_cylinder, add_light, add_empty,
    set_world_sky, keyframe_steadicam, build_voxel_greatsword,
)


def _fresh_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col_w = bpy.data.collections.new("World")
    col_h = bpy.data.collections.new("Hero")
    col_l = bpy.data.collections.new("LightsCam")
    for c in (col_w, col_h, col_l):
        scene.collection.children.link(c)
    mats = build_ep11_materials()
    return scene, col_w, col_h, col_l, mats


def _build_canopy_tree(name, x, y, z, h, mats, col):
    add_box(f"{name}_trunk", (x, y, z + h * 0.5), (1.1, 1.1, h), mats["tw_bark"], col)
    add_box(f"{name}_can1", (x, y, z + h + 0.8), (5.2, 5.2, 1.8), mats["tw_leaf"], col)
    add_box(f"{name}_can2", (x, y, z + h + 2.2), (3.6, 3.6, 1.4), mats["tw_leaf"], col)


def _build_stepped_peak(name, px, py, base_z, w, h, mats, col):
    """Natural stepped voxel mountain peak with snow-capped summit."""
    add_box(f"{name}_t1", (px, py, base_z + h * 0.22), (w, w * 0.85, h * 0.44), mats["alpine"], col)
    add_box(f"{name}_t2", (px, py, base_z + h * 0.56), (w * 0.66, w * 0.58, h * 0.34), mats["alpine"], col)
    add_box(f"{name}_t3", (px, py, base_z + h * 0.82), (w * 0.38, w * 0.34, h * 0.24), mats["snow"], col)
    add_box(f"{name}_t4", (px, py, base_z + h * 0.98), (w * 0.18, w * 0.16, h * 0.14), mats["snow"], col)


# ==============================================================================
# SCENE 1: open — Twilight Forest Horizon Panorama + 2x2 Flower Diamond Portal
# ==============================================================================
def build_scene_open(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.08, 0.26, 0.30),
        zenith_col=(0.02, 0.06, 0.14),
        strength=0.95,
        mist_start=16.0, mist_depth=85.0,
        mist_col=(0.05, 0.17, 0.22), mist_fac=0.30,
    )

    # Horizon-spanning rolling forest terrain (keep vista open behind archway!)
    add_box("GroundMain", (0, 0, -1.0), (160, 160, 2.0), mats["tw_grass"], col_w)
    rng = random.Random(11)
    for i in range(18):
        ang = i * (2 * math.pi / 18)
        if 1.1 < ang < 2.0:  # keep scenic horizon valley open straight ahead!
            continue
        dist = 34 + (i % 3) * 10
        hx, hy = math.cos(ang) * dist, math.sin(ang) * dist
        hh = 3.0 + (i % 4) * 1.8
        add_box(f"Hill_{i}", (hx, hy, hh * 0.5 - 0.5), (16, 16, hh), mats["tw_grass"], col_w)

    # Twilight Canopy Trees framing the clearing & extending to distant hills
    tree_spots = [
        (-7, 5, 7), (7, 5, 8), (-9, -2, 6), (9, -3, 7),
        (-13, 12, 9), (12, 11, 8), (0, 15, 10), (-6, 18, 9), (8, 19, 9),
        (-18, 8, 10), (18, 7, 10), (-15, -9, 7), (15, -8, 8),
        (-24, 22, 12), (22, 24, 12), (-10, 28, 12), (10, 30, 11),
    ]
    for idx, (tx, ty, th) in enumerate(tree_spots):
        _build_canopy_tree(f"Tree_{idx}", tx, ty, 0.0, th, mats, col_w)

    # Mossy ruined stone archway behind the portal for epic depth
    add_box("ArchPillarL", (-4.2, 4.5, 3.2), (1.3, 1.3, 6.4), mats["moss_brick"], col_w, bevel=0.03)
    add_box("ArchPillarR", (4.2, 4.5, 3.2), (1.3, 1.3, 6.4), mats["moss_brick"], col_w, bevel=0.03)
    add_box("ArchTop", (0, 4.5, 6.6), (10.2, 1.5, 1.2), mats["moss_brick"], col_w, bevel=0.03)

    # 2x2 Classic Twilight Portal surrounded by 12 glowing wildflowers
    add_box("PortalFrame", (0, 0, 0.06), (3.8, 3.8, 0.14), mats["moss_brick"], col_h, bevel=0.02)
    portal = add_box("PortalWater", (0, 0, 0.14), (2.4, 2.4, 0.10), mats["portal_tw"], col_h)
    flower_mats = [mats["flower_gold"], mats["flower_rose"], mats["flower_cyan"]]
    f_idx = 0
    for fx, fy in [(-1.8, -1.8), (-0.6, -1.8), (0.6, -1.8), (1.8, -1.8),
                   (-1.8, 1.8), (-0.6, 1.8), (0.6, 1.8), (1.8, 1.8),
                   (-1.8, -0.6), (-1.8, 0.6), (1.8, -0.6), (1.8, 0.6)]:
        add_box(f"Stem_{f_idx}", (fx, fy, 0.30), (0.09, 0.09, 0.40), mats["tw_leaf"], col_h)
        add_box(f"Blossom_{f_idx}", (fx, fy, 0.56), (0.34, 0.34, 0.24), flower_mats[f_idx % 3], col_h)
        f_idx += 1

    # Dropping Diamond + Lightning Activation Beam!
    diamond = add_box("PortalDiamond", (0, 0, 5.0), (0.55, 0.55, 0.55), mats["diamond"], col_h, rot=(0.6, 0.7, 0.4), bevel=0.04)
    beam = add_cylinder("PortalBeam", (0, 0, 12.0), 0.38, 24.0, mats["portal_tw"], col_h, verts=12)

    # Drifting Twilight Fireflies
    fireflies = []
    for k in range(24):
        fx = rng.uniform(-11, 11)
        fy = rng.uniform(-7, 12)
        fz = rng.uniform(0.9, 5.5)
        ff = add_box(f"Firefly_{k}", (fx, fy, fz), (0.14, 0.14, 0.14), mats["firefly"], col_h)
        fireflies.append((ff, fx, fy, fz, rng.uniform(0, 6.28)))

    # Lighting
    add_light("TwilightSun", "SUN", (18, -16, 22), 2.4, (0.45, 0.85, 0.95), col_l, size=4.0, rot=(0.85, 0.25, -0.65))
    add_light("WarmRim", "SUN", (-15, 20, 12), 1.8, (1.0, 0.68, 0.35), col_l, size=6.0, rot=(1.15, -0.2, 2.4))
    p_light = add_light("PortalGlow", "POINT", (0, 0, 1.4), 220.0, (0.20, 0.88, 1.0), col_l, size=1.4)

    # Animate Diamond Drop -> Portal Surge + Fireflies
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        # Diamond floats down smoothly u=0.08..0.28 then vanishes inside portal
        if u < 0.26:
            du = max(0.0, (u - 0.04) / 0.22)
            dz = 4.2 * (1.0 - du * du) + 0.35
            diamond.location = (0, 0, dz)
            diamond.rotation_euler = (0.6 + u * 8.0, 0.7 + u * 6.0, u * 12.0)
            diamond.scale = (0.55, 0.55, 0.55)
        else:
            diamond.location = (0, 0, -2.0)
            diamond.scale = (0.01, 0.01, 0.01)
        diamond.keyframe_insert("location", frame=fr)
        diamond.keyframe_insert("rotation_euler", frame=fr)
        diamond.keyframe_insert("scale", frame=fr)

        # Lightning/Portal surge right at u=0.26..0.38
        if 0.25 <= u <= 0.40:
            bu = math.sin(math.pi * (u - 0.25) / 0.15)
            beam.scale = (0.2 + 1.4 * bu, 0.2 + 1.4 * bu, 1.0)
            p_light.data.energy = 260.0 + 1800.0 * bu
        else:
            beam.scale = (0.001, 0.001, 0.001)
            p_light.data.energy = 380.0 + 90.0 * math.sin(u * 18.0) if u > 0.26 else 180.0
        beam.keyframe_insert("scale", frame=fr)
        p_light.data.keyframe_insert("energy", frame=fr)

        for ff, bx, by, bz, ph in fireflies:
            ff.location = (bx + 0.55 * math.sin(u * 8.0 + ph), by + 0.45 * math.cos(u * 6.5 + ph), bz + 0.45 * math.sin(u * 10.0 + ph * 1.3))
            ff.keyframe_insert("location", frame=fr)

    # Sweeping Aerial -> Portal Orbit Steadicam
    def cam_pos(u):
        ang = -1.65 + u * 1.15
        r = 16.5 - 7.5 * (u ** 0.75)
        z = 7.2 - 4.4 * (u ** 0.8) + 0.5 * math.sin(u * math.pi)
        return (math.cos(ang) * r, math.sin(ang) * r, z)

    def cam_tgt(u):
        return (0.0, 0.8 - 0.6 * u, 1.4 + 0.5 * (1.0 - u))

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 30.0 + 6.0 * u)
    return scene


# ==============================================================================
# SCENE 2: tf_boss — Twilight Lich (5 Orbiting Shields) & Fiery Swamp Hydra (3->7 Heads)
# ==============================================================================
def build_scene_tf_boss(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.14, 0.08, 0.16),
        zenith_col=(0.03, 0.03, 0.08),
        strength=0.72,
        mist_start=12.0, mist_depth=70.0,
        mist_col=(0.12, 0.06, 0.10), mist_fac=0.25,
    )

    # Reflective obsidian-swamp floor + distant rocky horizon
    add_box("SwampFloor", (0, 0, -0.5), (140, 140, 1.0), mats["swamp_floor"], col_w)
    for i in range(20):
        ang = i * (2 * math.pi / 20)
        add_box(f"Ridge_{i}", (math.cos(ang) * 34, math.sin(ang) * 34, 4.0), (14, 14, 9 + (i % 4) * 3), mats["moss_brick"], col_w)

    # ---- LEFT LANDMARK: Twilight Lich Tower Balcony & Lich w/ 5 Orbiting Shields ----
    lx, ly = -7.0, 2.0
    add_box("LichPlinth", (lx, ly, 1.2), (6.4, 6.4, 2.4), mats["moss_brick"], col_w, bevel=0.04)
    for cx, cy in [(-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6)]:
        add_box(f"TowerCol_{cx}_{cy}", (lx + cx, ly + cy, 5.2), (1.0, 1.0, 6.8), mats["moss_brick"], col_w, bevel=0.03)
    add_box("TowerRoof", (lx, ly, 9.0), (7.0, 7.0, 0.9), mats["moss_brick"], col_w, bevel=0.03)

    lich = add_empty("TwilightLich", (lx, ly, 2.6), col_h)
    add_box("LichBody", (0, 0, 1.3), (0.95, 0.60, 2.1), mats["lich_robe"], col_h).parent = lich
    add_box("LichHead", (0, 0, 2.75), (0.85, 0.85, 0.85), mats["bone"], col_h).parent = lich
    add_box("LichCrown", (0, 0, 3.30), (0.96, 0.96, 0.34), mats["gold"], col_h).parent = lich
    add_box("LichEyeL", (-0.22, -0.44, 2.78), (0.18, 0.08, 0.14), mats["lich_orb"], col_h).parent = lich
    add_box("LichEyeR", (0.22, -0.44, 2.78), (0.18, 0.08, 0.14), mats["lich_orb"], col_h).parent = lich
    add_box("LichStaff", (0.95, -0.25, 1.7), (0.16, 0.16, 2.8), mats["gold"], col_h, rot=(0.18, 0, 0)).parent = lich
    add_box("LichStaffOrb", (0.95, -0.52, 3.15), (0.42, 0.42, 0.42), mats["lich_orb"], col_h).parent = lich

    # 5 Rotating Magic Shields orbiting the Lich!
    shield_ring = add_empty("LichShieldRing", (lx, ly, 4.4), col_h)
    for k in range(5):
        a = k * (2 * math.pi / 5)
        sh = add_box(f"LichShield_{k}", (math.cos(a) * 2.1, math.sin(a) * 2.1, 0), (0.18, 1.05, 1.55),
                     mats["lich_shield"], col_h, rot=(0, 0, a), bevel=0.02)
        sh.parent = shield_ring

    # ---- RIGHT LANDMARK: Fiery Swamp Lair & 3->7 Headed Hydra ----
    hx, hy = 8.5, 4.0
    # Molten magma veins on the swamp floor
    for k in range(8):
        a = k * (math.pi / 4)
        add_box(f"LavaVein_{k}", (hx + math.cos(a) * 4.5, hy + math.sin(a) * 4.5, 0.03), (5.5, 0.45, 0.08),
                mats["lava_glow"], col_w, rot=(0, 0, a))
    # Colossal Hydra Body
    add_box("HydraBody", (hx, hy + 1.2, 2.2), (4.8, 5.6, 3.8), mats["hydra_scale"], col_h, bevel=0.06)
    add_box("HydraChest", (hx, hy - 1.5, 2.0), (4.2, 1.0, 3.0), mats["hydra_belly"], col_h)

    # 7 Hydra Necks & Heads (3 active from start, 4 more sprout smoothly mid-shot!)
    head_configs = [
        (-2.0, -2.5, 5.2, -0.25, True),
        (0.0,  -2.9, 6.2,  0.00, True),
        (2.0,  -2.5, 5.2,  0.25, True),
        (-3.4, -1.8, 4.5, -0.45, False),
        (3.4,  -1.8, 4.5,  0.45, False),
        (-1.2, -2.2, 7.2, -0.12, False),
        (1.2,  -2.2, 7.2,  0.12, False),
    ]
    hydra_heads = []
    for idx, (ox, oy, oz, yaw, initial) in enumerate(head_configs):
        hroot = add_empty(f"HydraHeadRoot_{idx}", (hx + ox * 0.45, hy - 0.8, 2.6), col_h)
        neck_len = math.hypot(ox * 0.55, oz - 2.6)
        add_box(f"HNeck_{idx}", (ox * 0.25, oy * 0.35, (oz - 2.6) * 0.5), (0.85, 0.85, neck_len),
                mats["hydra_scale"], col_h, rot=(0.35, -yaw * 0.6, 0)).parent = hroot
        add_box(f"HSkull_{idx}", (ox * 0.55, oy * 0.72, oz - 2.6), (1.25, 1.85, 1.05),
                mats["hydra_scale"], col_h, rot=(0.12, 0, yaw), bevel=0.03).parent = hroot
        add_box(f"HJawGlow_{idx}", (ox * 0.55, oy * 0.72 - 0.55, oz - 2.95), (0.95, 1.25, 0.35),
                mats["lava_glow"], col_h, rot=(0.25, 0, yaw)).parent = hroot
        hydra_heads.append((hroot, initial, idx))

    # Lights
    add_light("LichLight", "POINT", (lx, ly - 1.5, 5.2), 550.0, (0.55, 0.42, 1.0), col_l, size=1.8)
    add_light("HydraFire", "POINT", (hx, hy - 3.5, 4.2), 950.0, (1.0, 0.40, 0.08), col_l, size=2.4)
    add_light("MoonFill", "SUN", (-12, -16, 20), 1.4, (0.50, 0.68, 0.95), col_l, size=5.0, rot=(0.9, 0.2, -0.5))

    # Animate Lich shields rotating + Hydra extra heads sprouting cleanly!
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        shield_ring.rotation_euler = (0, 0, u * math.pi * 6.0)
        shield_ring.location = (lx, ly, 4.3 + 0.25 * math.sin(u * 12.0))
        shield_ring.keyframe_insert("rotation_euler", frame=fr)
        shield_ring.keyframe_insert("location", frame=fr)

        lich.location = (lx, ly, 2.7 + 0.22 * math.sin(u * 10.0))
        lich.keyframe_insert("location", frame=fr)

        for hroot, initial, idx in hydra_heads:
            if initial:
                s = 1.0
            else:
                # Extra heads sprout cleanly at u=0.58..0.76
                su = max(0.0, min(1.0, (u - (0.55 + (idx - 3) * 0.04)) / 0.14))
                s = 0.01 + 0.99 * (su * su * (3.0 - 2.0 * su))
            hroot.scale = (s, s, s)
            hroot.rotation_euler = (0.08 * math.sin(u * 14.0 + idx), 0.06 * math.cos(u * 11.0 + idx), 0)
            hroot.keyframe_insert("scale", frame=fr)
            hroot.keyframe_insert("rotation_euler", frame=fr)

    # Smooth Steadicam: starts orbiting Lich Tower (u=0..0.46), sweeps across swamp to Hydra (u=0.46..1.0)
    def cam_pos(u):
        if u < 0.45:
            t = u / 0.45
            ang = -1.9 + t * 0.9
            return (lx + math.cos(ang) * 9.5, ly + math.sin(ang) * 9.5, 5.2 + 0.6 * math.sin(t * math.pi))
        t = (u - 0.45) / 0.55
        st = t * t * (3.0 - 2.0 * t)
        # Transition smoothly from Lich vantage to Hydra wide hero angle
        p0 = Vector((lx + math.cos(-1.0) * 9.5, ly + math.sin(-1.0) * 9.5, 5.2))
        p1 = Vector((hx + 3.5 * math.sin(st * 1.1), hy - 13.5 + 1.5 * st, 4.4 + 2.2 * st))
        blend = min(1.0, t / 0.35)
        blend = blend * blend * (3.0 - 2.0 * blend)
        p = p0.lerp(p1, blend)
        return (p.x, p.y, p.z)

    def cam_tgt(u):
        if u < 0.45:
            return (lx, ly, 4.5)
        t = min(1.0, (u - 0.45) / 0.25)
        t = t * t * (3.0 - 2.0 * t)
        v0 = Vector((lx, ly, 4.5))
        v1 = Vector((hx, hy - 0.6, 4.2))
        v = v0.lerp(v1, t)
        return (v.x, v.y, v.z)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0 - 4.0 * u)
    return scene


# ==============================================================================
# SCENE 3: iaf_world — Ice and Fire: Alpine Peaks + Stage 5 Crimson Fire Dragon
# ==============================================================================
def build_scene_iaf_world(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.48, 0.20, 0.10),
        zenith_col=(0.06, 0.08, 0.18),
        strength=0.95,
        mist_start=18.0, mist_depth=95.0,
        mist_col=(0.24, 0.12, 0.09), mist_fac=0.26,
    )

    # Horizon-spanning snow & basalt mountain range
    add_box("ValleyFloor", (0, 0, -4.0), (180, 180, 2.0), mats["alpine"], col_w)
    # Central dragon crag
    add_box("DragonCrag1", (0, 2, -1.0), (14, 12, 6.0), mats["alpine"], col_w)
    add_box("DragonCrag2", (0, 2, 2.2), (10, 9, 1.2), mats["snow"], col_w)
    # Distant jagged stepped snow peaks (natural voxel mountain silhouettes!)
    peaks = [(-28, 28, 22, 22), (-10, 38, 24, 28), (12, 36, 26, 30), (30, 26, 22, 24), (-38, 8, 20, 18), (38, 10, 20, 19)]
    for i, (px, py, pw, ph) in enumerate(peaks):
        _build_stepped_peak(f"Peak_{i}", px, py, -4.0, pw, ph, mats, col_w)

    # Shimmering Gold Hoard beneath the dragon!
    rng = random.Random(2016)
    for k in range(28):
        gx = rng.uniform(-4.2, 4.2)
        gy = rng.uniform(-2.0, 5.2)
        gz = 2.95 + rng.uniform(0.0, 0.9) * max(0.0, 1.0 - math.hypot(gx, gy - 1.5) / 4.5)
        add_box(f"Gold_{k}", (gx, gy, gz), (0.85, 0.85, 0.85), mats["gold"], col_h, bevel=0.02)

    # Sculpted Voxel Stage 5 Crimson Fire Dragon
    droot = add_empty("FireDragon", (0, 1.8, 3.6), col_h)
    add_box("DBody", (0, 0.5, 1.6), (3.2, 5.8, 2.5), mats["dragon_red"], col_h, bevel=0.05).parent = droot
    add_box("DBelly", (0, 0.2, 0.8), (2.5, 5.2, 0.9), mats["dragon_belly"], col_h).parent = droot
    # Four powerful legs
    for lx, ly in [(-1.8, -1.6), (1.8, -1.6), (-1.9, 2.2), (1.9, 2.2)]:
        add_box(f"DLeg_{lx}_{ly}", (lx, ly, 0.2), (1.0, 1.1, 2.6), mats["dragon_red"], col_h).parent = droot
    # Sweeping spiked tail
    for t in range(5):
        add_box(f"DTail_{t}", (0.4 * t, 3.8 + t * 1.4, 1.2 - t * 0.18), (1.5 - t * 0.22, 1.6, 1.2 - t * 0.16),
                mats["dragon_red"], col_h, rot=(0, 0, -0.18 * t)).parent = droot
    # Articulated Neck & Horned Head
    dhead = add_empty("DHeadRig", (0, -2.2, 2.4), col_h)
    dhead.parent = droot
    add_box("DNeck1", (0, -1.0, 1.0), (1.5, 2.4, 1.5), mats["dragon_red"], col_h, rot=(0.65, 0, 0)).parent = dhead
    add_box("DNeck2", (0, -2.2, 2.3), (1.3, 2.2, 1.3), mats["dragon_red"], col_h, rot=(0.45, 0, 0)).parent = dhead
    add_box("DSkull", (0, -3.5, 2.9), (1.7, 2.6, 1.3), mats["dragon_red"], col_h, bevel=0.04).parent = dhead
    add_box("DSnout", (0, -4.9, 2.6), (1.2, 1.6, 0.85), mats["dragon_red"], col_h).parent = dhead
    add_box("DMawGlow", (0, -4.6, 2.15), (0.9, 1.4, 0.35), mats["lava_glow"], col_h).parent = dhead
    add_box("DHornL", (-0.75, -2.5, 3.8), (0.28, 1.9, 0.28), mats["bone"], col_h, rot=(0.45, 0, -0.25)).parent = dhead
    add_box("DHornR", (0.75, -2.5, 3.8), (0.28, 1.9, 0.28), mats["bone"], col_h, rot=(0.45, 0, 0.25)).parent = dhead
    add_box("DEyeL", (-0.86, -3.8, 3.15), (0.12, 0.38, 0.22), mats["lava_glow"], col_h).parent = dhead
    add_box("DEyeR", (0.86, -3.8, 3.15), (0.12, 0.38, 0.22), mats["lava_glow"], col_h).parent = dhead

    # Massive Connected Articulated Wings (Left & Right — continuous skeletal spars + membrane)
    wing_l = add_empty("WingL", (-1.5, -0.2, 2.5), col_h)
    wing_l.parent = droot
    add_box("WL_Arm1", (-2.6, 0.2, 1.0), (5.2, 0.45, 0.45), mats["dragon_red"], col_h, rot=(0, -0.35, 0.05)).parent = wing_l
    add_box("WL_Arm2", (-7.1, 0.6, 1.4), (4.8, 0.36, 0.36), mats["dragon_red"], col_h, rot=(0, 0.22, -0.08)).parent = wing_l
    add_box("WL_Mem1", (-2.7, 1.7, 0.6), (5.4, 3.4, 0.14), mats["dragon_wing"], col_h, rot=(0.12, -0.35, 0.05)).parent = wing_l
    add_box("WL_Mem2", (-7.1, 2.0, 1.0), (5.0, 3.2, 0.12), mats["dragon_wing"], col_h, rot=(0.10, 0.22, -0.08)).parent = wing_l

    wing_r = add_empty("WingR", (1.5, -0.2, 2.5), col_h)
    wing_r.parent = droot
    add_box("WR_Arm1", (2.6, 0.2, 1.0), (5.2, 0.45, 0.45), mats["dragon_red"], col_h, rot=(0, 0.35, -0.05)).parent = wing_r
    add_box("WR_Arm2", (7.1, 0.6, 1.4), (4.8, 0.36, 0.36), mats["dragon_red"], col_h, rot=(0, -0.22, 0.08)).parent = wing_r
    add_box("WR_Mem1", (2.7, 1.7, 0.6), (5.4, 3.4, 0.14), mats["dragon_wing"], col_h, rot=(0.12, 0.35, -0.05)).parent = wing_r
    add_box("WR_Mem2", (7.1, 2.0, 1.0), (5.0, 3.2, 0.12), mats["dragon_wing"], col_h, rot=(0.10, -0.22, 0.08)).parent = wing_r

    # Lighting
    add_light("SunsetSun", "SUN", (-22, 18, 14), 4.2, (1.0, 0.56, 0.26), col_l, size=3.0, rot=(1.22, -0.2, 2.3))
    add_light("SkyFill", "SUN", (14, -20, 18), 1.4, (0.45, 0.65, 1.0), col_l, size=8.0, rot=(0.8, 0.2, -0.5))
    add_light("GoldBounce", "POINT", (0, -1.5, 4.5), 420.0, (1.0, 0.65, 0.18), col_l, size=2.2)

    # Animate majestic wing spread & slow dragon breathing
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        flap = 0.26 * math.sin(u * math.pi * 4.0)
        wing_l.rotation_euler = (0.08 * math.sin(u * 8.0), -0.15 + flap, 0)
        wing_r.rotation_euler = (0.08 * math.sin(u * 8.0), 0.15 - flap, 0)
        dhead.rotation_euler = (0.12 * math.sin(u * math.pi * 3.0), 0, 0.22 * math.sin(u * math.pi * 2.0))
        wing_l.keyframe_insert("rotation_euler", frame=fr)
        wing_r.keyframe_insert("rotation_euler", frame=fr)
        dhead.keyframe_insert("rotation_euler", frame=fr)

    # Grand sweeping aerial orbit showcasing FULL dragon wingspan + snow mountain horizon
    def cam_pos(u):
        ang = -2.10 + u * 1.25
        r = 25.0 - 3.5 * math.sin(u * math.pi)
        z = 8.5 + 3.5 * u
        return (math.cos(ang) * r, math.sin(ang) * r, z)

    def cam_tgt(u):
        return (0.0, 1.0, 5.4 + 0.5 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 28.0 + 3.0 * u)
    return scene


# ==============================================================================
# SCENE 4: iaf_gear — Fire, Ice, Lightning Dragonsteel Greatswords 360° Showcase
# ==============================================================================
def build_scene_iaf_gear(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.06, 0.05, 0.11),
        zenith_col=(0.01, 0.01, 0.03),
        strength=0.45,
        mist_start=10.0, mist_depth=45.0,
        mist_col=(0.05, 0.04, 0.09), mist_fac=0.22,
    )

    # Mirror-like Obsidian Forge Hall Floor + Background Runic Pillars
    add_box("MirrorFloor", (0, 0, -0.25), (60, 60, 0.5), mats["obsidian_mirror"], col_w)
    for k in range(8):
        a = -math.pi * 0.15 + k * (math.pi * 1.3 / 7)
        add_box(f"HallPillar_{k}", (math.cos(a) * 14, math.sin(a) * 14, 6.0), (1.6, 1.6, 12.0), mats["blackstone_matte"], col_w, bevel=0.04)

    # 3 Pedestals + 3 Towering Glowing Dragonsteel Greatswords
    configs = [
        ("FireDragonsteel",      -4.0, 0.6, mats["fire_blade"], mats["netherite"], mats["gold"], (1.0, 0.36, 0.06)),
        ("IceDragonsteel",        0.0, 0.0, mats["ice_blade"],  mats["netherite"], mats["bone"], (0.28, 0.86, 1.0)),
        ("LightningDragonsteel",  4.0, 0.6, mats["bolt_blade"], mats["netherite"], mats["gold"], (0.72, 0.32, 1.0)),
    ]
    swords = []
    for name, sx, sy, bmat, hmat, amat, lcol in configs:
        add_box(f"{name}_Ped1", (sx, sy, 0.35), (2.4, 2.4, 0.7), mats["blackstone"], col_w, bevel=0.03)
        add_box(f"{name}_Ped2", (sx, sy, 0.82), (1.7, 1.7, 0.25), amat, col_w, bevel=0.02)
        add_cylinder(f"{name}_RuneRing", (sx, sy, 0.04), 1.85, 0.06, bmat, col_w, verts=24)
        sw = build_voxel_greatsword(name, col_h, bmat, hmat, amat, length=3.6)
        sw.location = (sx, sy, 2.3)
        swords.append((sw, sx, sy))
        add_light(f"{name}_Light", "POINT", (sx, sy - 1.2, 3.2), 320.0, lcol, col_l, size=1.2)

    add_light("TopRim", "AREA", (0, 2.5, 9.5), 480.0, (0.85, 0.90, 1.0), col_l, size=8.0, rot=(0.2, 0, 0))

    # Smooth floating hover + slow museum turntable spin
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        for idx, (sw, sx, sy) in enumerate(swords):
            sw.location = (sx, sy, 2.25 + 0.20 * math.sin(u * math.pi * 4.0 + idx * 1.4))
            sw.rotation_euler = (0.05 * math.sin(u * 6.0 + idx), 0.04 * math.cos(u * 5.0), u * math.pi * 2.0 + idx * 0.6)
            sw.keyframe_insert("location", frame=fr)
            sw.keyframe_insert("rotation_euler", frame=fr)

    # Low-angle luxury showcase arc — full swords tip-to-pommel + mirror reflections in frame!
    def cam_pos(u):
        ang = -2.10 + u * 1.05
        r = 14.5 - 1.2 * math.sin(u * math.pi)
        return (math.cos(ang) * r, math.sin(ang) * r, 3.2 + 0.9 * math.sin(u * math.pi))

    def cam_tgt(u):
        return (-1.0 + 2.0 * u, 0.2, 3.1)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0)
    return scene


# ==============================================================================
# SCENE 5: cat_ignis — Cataclysm Burning Arena + Ignis Soul Fire Phase Surge
# ==============================================================================
def build_scene_cat_ignis(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.32, 0.08, 0.04),
        zenith_col=(0.05, 0.02, 0.04),
        strength=0.75,
        mist_start=12.0, mist_depth=68.0,
        mist_col=(0.18, 0.05, 0.04), mist_fac=0.25,
    )

    # Vast Nether Lava Sea extending to horizon + Elevated Octagonal Burning Arena
    add_box("LavaSea", (0, 0, -4.5), (180, 180, 1.0), mats["lava_sea"], col_w)
    add_cylinder("ArenaDeck", (0, 0, -0.6), 13.5, 1.2, mats["blackstone"], col_w, verts=8)
    add_cylinder("ArenaRim", (0, 0, -0.1), 14.2, 0.4, mats["blackstone_matte"], col_w, verts=8)

    # 8 Monumental Colosseum Pillars + Dynamic Brazier Flames
    braziers = []
    for k in range(8):
        a = k * (math.pi / 4) + math.pi / 8
        px, py = math.cos(a) * 12.0, math.sin(a) * 12.0
        add_box(f"ArenaPillar_{k}", (px, py, 5.2), (1.8, 1.8, 10.4), mats["blackstone_matte"], col_w, rot=(0, 0, a), bevel=0.04)
        add_box(f"PillarGold_{k}", (px, py, 9.8), (2.1, 2.1, 0.6), mats["gold"], col_w, rot=(0, 0, a))
        fb_o = add_box(f"FlameOrange_{k}", (px, py, 11.0), (1.1, 1.1, 1.6), mats["lava_glow"], col_h)
        fb_b = add_box(f"FlameSoul_{k}", (px, py, 11.0), (1.1, 1.1, 1.6), mats["soul_fire"], col_h)
        braziers.append((fb_o, fb_b))

    # Floor Magic Rings (Orange -> Soul Cyan shift!)
    ring_o = add_cylinder("RingOrange", (0, 0, 0.03), 5.6, 0.06, mats["lava_glow"], col_h, verts=32)
    ring_b = add_cylinder("RingSoul", (0, 0, 0.04), 5.6, 0.06, mats["soul_fire"], col_h, verts=32)

    # Towering Armored IGNIS Boss (4.4 blocks tall)
    ignis = add_empty("IgnisBoss", (0, 0, 0.0), col_h)
    add_box("ILegL", (-0.62, 0, 1.05), (0.78, 0.78, 2.1), mats["ignis_armor"], col_h, bevel=0.03).parent = ignis
    add_box("ILegR", (0.62, 0, 1.05), (0.78, 0.78, 2.1), mats["ignis_armor"], col_h, bevel=0.03).parent = ignis
    add_box("ITorso", (0, 0, 3.05), (2.1, 1.15, 2.2), mats["ignis_armor"], col_h, bevel=0.04).parent = ignis
    core_o = add_box("ICoreOrange", (0, -0.58, 3.15), (0.95, 0.14, 1.15), mats["lava_glow"], col_h)
    core_o.parent = ignis
    core_b = add_box("ICoreSoul", (0, -0.59, 3.15), (0.95, 0.14, 1.15), mats["soul_fire"], col_h)
    core_b.parent = ignis
    add_box("IShoulderL", (-1.45, 0, 3.95), (1.05, 1.25, 0.95), mats["gold"], col_h, bevel=0.03).parent = ignis
    add_box("IShoulderR", (1.45, 0, 3.95), (1.05, 1.25, 0.95), mats["gold"], col_h, bevel=0.03).parent = ignis
    add_box("IHelm", (0, 0, 4.75), (1.25, 1.25, 1.25), mats["ignis_armor"], col_h, bevel=0.03).parent = ignis
    add_box("IHornL", (-0.75, 0, 5.55), (0.28, 0.28, 1.05), mats["gold"], col_h, rot=(0, -0.35, 0)).parent = ignis
    add_box("IHornR", (0.75, 0, 5.55), (0.28, 0.28, 1.05), mats["gold"], col_h, rot=(0, 0.35, 0)).parent = ignis
    visor_o = add_box("IVisorO", (0, -0.64, 4.78), (0.85, 0.10, 0.24), mats["lava_glow"], col_h)
    visor_o.parent = ignis
    visor_b = add_box("IVisorB", (0, -0.65, 4.78), (0.85, 0.10, 0.24), mats["soul_fire"], col_h)
    visor_b.parent = ignis

    # Left Arm + Massive Tower Shield (Shield Stance!)
    arm_l = add_empty("IgnisArmL", (-1.55, 0, 3.65), col_h)
    arm_l.parent = ignis
    add_box("IArmLMesh", (0, -0.45, -0.65), (0.66, 0.66, 1.75), mats["ignis_armor"], col_h, rot=(0.55, 0, 0)).parent = arm_l
    add_box("TowerShield", (0.28, -1.52, -0.85), (2.05, 0.28, 3.2), mats["ignis_armor"], col_h, rot=(0, 0, -0.35), bevel=0.04).parent = arm_l
    add_box("ShieldTrim", (0.28, -1.62, -0.85), (1.75, 0.16, 2.85), mats["gold"], col_h, rot=(0, 0, -0.35)).parent = arm_l

    # Right Arm + Blazing Incinerator Greatsword (switches from Orange to Soul Blue!)
    arm_r = add_empty("IgnisArmR", (1.55, 0, 3.65), col_h)
    arm_r.parent = ignis
    add_box("IArmRMesh", (0, -0.25, -0.75), (0.68, 0.68, 1.8), mats["ignis_armor"], col_h, rot=(0.25, 0, 0)).parent = arm_r
    sw_o = build_voxel_greatsword("IgnisBladeO", col_h, mats["fire_blade"], mats["netherite"], mats["gold"], length=3.8)
    sw_o.parent = arm_r
    sw_o.location = (0.15, -0.75, -1.45)
    sw_o.rotation_euler = (-1.15, 0, 0)
    sw_b = build_voxel_greatsword("IgnisBladeB", col_h, mats["soul_fire"], mats["netherite"], mats["gold"], length=3.8)
    sw_b.parent = arm_r
    sw_b.location = (0.15, -0.75, -1.45)
    sw_b.rotation_euler = (-1.15, 0, 0)

    # Dynamic Phase Lights (Orange -> Soul Fire Cyan at u=0.62!)
    aura_o = add_light("AuraOrange", "POINT", (0, -2.5, 3.6), 1100.0, (1.0, 0.38, 0.06), col_l, size=2.4)
    aura_b = add_light("AuraSoul", "POINT", (0, -2.5, 3.6), 0.0, (0.12, 0.88, 1.0), col_l, size=2.4)
    add_light("NetherRim", "SUN", (10, 18, 14), 2.0, (1.0, 0.35, 0.12), col_l, size=6.0, rot=(1.1, 0, 2.8))

    # Preserve exact base scales for Orange/Soul phase-swap meshes!
    phase_pairs = [(core_o, core_b), (visor_o, visor_b), (ring_o, ring_b), (sw_o, sw_b)] + braziers
    base_scales = {obj: tuple(obj.scale) for pair in phase_pairs for obj in pair}

    # Animate Shield Stance (u=0..0.58) -> Soul Fire Awakening (u=0.62..1.0)!
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        soul = max(0.0, min(1.0, (u - 0.58) / 0.08))
        soul = soul * soul * (3.0 - 2.0 * soul)

        so = max(0.001, 1.0 - soul)
        sb = max(0.001, soul)
        for obj_o, obj_b in phase_pairs:
            bo = base_scales[obj_o]
            bb = base_scales[obj_b]
            obj_o.scale = (bo[0] * so, bo[1] * so, bo[2] * so)
            obj_b.scale = (bb[0] * sb, bb[1] * sb, bb[2] * sb)
            obj_o.keyframe_insert("scale", frame=fr)
            obj_b.keyframe_insert("scale", frame=fr)

        aura_o.data.energy = 1150.0 * (1.0 - soul)
        aura_b.data.energy = 1650.0 * soul
        aura_o.data.keyframe_insert("energy", frame=fr)
        aura_b.data.keyframe_insert("energy", frame=fr)

        # Shield raised in Phase 1 -> opens wide + raises Soul Blade in Phase 2/3!
        arm_l.rotation_euler = (0.15 * (1.0 - soul), -0.15 * soul, -0.35 * (1.0 - soul) + 0.45 * soul)
        arm_r.rotation_euler = (-0.15 + 0.85 * soul + 0.06 * math.sin(u * 10.0), 0.15 * soul, 0)
        arm_l.keyframe_insert("rotation_euler", frame=fr)
        arm_r.keyframe_insert("rotation_euler", frame=fr)

    # Hero low-angle Steadicam orbit pushing closer on Soul Fire Awakening
    def cam_pos(u):
        ang = -2.1 + u * 1.25
        r = 11.8 - 2.6 * math.sin(u * math.pi * 0.85)
        z = 3.2 + 1.6 * u
        return (math.cos(ang) * r, math.sin(ang) * r, z)

    def cam_tgt(u):
        return (0.0, 0.0, 3.1 + 0.4 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0 + 6.0 * u)
    return scene


# ==============================================================================
# SCENE 6: ending — Hall of Three RPG Legends Panoramic Pullback
# ==============================================================================
def build_scene_ending(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_scene()
    set_world_sky(
        scene,
        horizon_col=(0.40, 0.22, 0.18),
        zenith_col=(0.03, 0.05, 0.14),
        strength=0.90,
        mist_start=16.0, mist_depth=90.0,
        mist_col=(0.16, 0.11, 0.14), mist_fac=0.26,
    )

    # Grand Sanctuary Terrace overlooking distant mountains & glowing valley
    add_box("TerraceFloor", (0, 0, -0.5), (34, 24, 1.0), mats["obsidian_mirror"], col_w)
    add_box("TerraceBorder", (0, 12.2, 0.2), (34, 1.0, 1.2), mats["moss_brick"], col_w, bevel=0.03)
    add_box("DistantValley", (0, 45, -10.0), (180, 120, 2.0), mats["tw_grass"], col_w)
    for i, (px, py, pw, ph) in enumerate([(-38, 52, 26, 26), (-14, 62, 30, 32), (14, 60, 28, 30), (36, 50, 24, 24)]):
        _build_stepped_peak(f"EndPeak_{i}", px, py, -10.0, pw, ph, mats, col_w)

    # THREE MONUMENTS SIDE BY SIDE:
    # 1. Left (-6.5): Twilight Forest Portal & Hovering Diamond (2011)
    add_box("Mon1Base", (-6.5, 2.0, 0.5), (4.2, 4.2, 1.0), mats["moss_brick"], col_w, bevel=0.03)
    add_box("Mon1Portal", (-6.5, 2.0, 1.06), (2.6, 2.6, 0.12), mats["portal_tw"], col_h)
    mon1_gem = add_box("Mon1Diamond", (-6.5, 2.0, 3.0), (0.85, 0.85, 0.85), mats["diamond"], col_h, rot=(0.6, 0.7, 0.4), bevel=0.04)
    add_light("Mon1Light", "POINT", (-6.5, 0.8, 3.2), 380.0, (0.20, 0.90, 1.0), col_l, size=1.4)

    # 2. Center (0.0): Ice & Fire 3x3x3 Dragon Forge Shrine & Dragonsteel Crest (2016)
    add_box("Mon2Base", (0.0, 2.5, 1.4), (3.4, 3.4, 2.8), mats["blackstone_matte"], col_w, bevel=0.04)
    add_box("Mon2Core", (0.0, 0.82, 1.5), (1.35, 0.22, 1.35), mats["lava_glow"], col_h)
    add_box("Mon2Gold", (0.0, 2.5, 2.95), (3.7, 3.7, 0.32), mats["gold"], col_w, bevel=0.02)
    mon2_sw = build_voxel_greatsword("Mon2DragonSword", col_h, mats["fire_blade"], mats["netherite"], mats["gold"], length=3.2)
    mon2_sw.location = (0.0, 2.5, 4.4)
    add_light("Mon2Light", "POINT", (0.0, 0.4, 3.4), 480.0, (1.0, 0.52, 0.12), col_l, size=1.6)

    # 3. Right (+6.5): Cataclysm Ignis Soul-Fire Blade & Tower Shield Monument (2021)
    add_box("Mon3Base", (6.5, 2.0, 0.5), (4.2, 4.2, 1.0), mats["blackstone"], col_w, bevel=0.03)
    add_cylinder("Mon3Ring", (6.5, 2.0, 1.04), 1.8, 0.08, mats["soul_fire"], col_h, verts=24)
    mon3_sw = build_voxel_greatsword("Mon3SoulSword", col_h, mats["soul_fire"], mats["netherite"], mats["gold"], length=3.5)
    mon3_sw.location = (6.5, 2.0, 2.6)
    add_light("Mon3Light", "POINT", (6.5, 0.8, 3.2), 440.0, (0.14, 0.88, 1.0), col_l, size=1.4)

    add_light("EndSun", "SUN", (-16, 26, 12), 3.2, (1.0, 0.66, 0.38), col_l, size=5.0, rot=(1.25, -0.15, 2.5))

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        mon1_gem.rotation_euler = (0.6, 0.7, u * math.pi * 4.0)
        mon1_gem.location = (-6.5, 2.0, 3.0 + 0.22 * math.sin(u * 8.0))
        mon1_gem.keyframe_insert("rotation_euler", frame=fr)
        mon1_gem.keyframe_insert("location", frame=fr)

        mon2_sw.rotation_euler = (0, 0, u * math.pi * 2.0)
        mon2_sw.location = (0.0, 2.5, 4.4 + 0.18 * math.sin(u * 7.0 + 1.0))
        mon2_sw.keyframe_insert("rotation_euler", frame=fr)
        mon2_sw.keyframe_insert("location", frame=fr)

        mon3_sw.rotation_euler = (0, 0, -u * math.pi * 2.0)
        mon3_sw.location = (6.5, 2.0, 2.6 + 0.20 * math.sin(u * 7.5 + 2.0))
        mon3_sw.keyframe_insert("rotation_euler", frame=fr)
        mon3_sw.keyframe_insert("location", frame=fr)

    # Majestic slow pullback revealing all 3 RPG milestones & twilight horizon
    def cam_pos(u):
        return (-1.5 + 3.0 * u, -10.5 - 8.5 * u, 3.4 + 4.0 * u)

    def cam_tgt(u):
        return (0.0, 2.2, 2.8 + 0.8 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0 - 4.0 * u)
    return scene


SCENE_BUILDERS = {
    "open": build_scene_open,
    "tf_boss": build_scene_tf_boss,
    "iaf_world": build_scene_iaf_world,
    "iaf_gear": build_scene_iaf_gear,
    "cat_ignis": build_scene_cat_ignis,
    "ending": build_scene_ending,
}

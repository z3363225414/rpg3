import sys, time, math
import bpy

mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "cycles8"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"

# Build a representative moody RPG voxel scene (reflective floor + 60 emissive/PBR blocks + 4 lights)
mat_floor = bpy.data.materials.new("Obsidian")
mat_floor.use_nodes = True
bsdf = mat_floor.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.04, 0.04, 0.07, 1)
bsdf.inputs["Roughness"].default_value = 0.22
bsdf.inputs["Metallic"].default_value = 0.15

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(mat_floor)

mat_glow = bpy.data.materials.new("Glow")
mat_glow.use_nodes = True
gbsdf = mat_glow.node_tree.nodes["Principled BSDF"]
gbsdf.inputs["Base Color"].default_value = (0.1, 0.8, 0.9, 1)
gbsdf.inputs["Emission Color"].default_value = (0.15, 0.85, 1.0, 1)
gbsdf.inputs["Emission Strength"].default_value = 12.0

mat_stone = bpy.data.materials.new("Stone")
mat_stone.use_nodes = True
sbsdf = mat_stone.node_tree.nodes["Principled BSDF"]
sbsdf.inputs["Base Color"].default_value = (0.18, 0.19, 0.22, 1)
sbsdf.inputs["Roughness"].default_value = 0.65

for i in range(40):
    a = i * 0.45
    r = 3.0 + (i % 6) * 1.4
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(a) * r, math.sin(a) * r, 0.5 + (i % 4)))
    bpy.context.active_object.data.materials.append(mat_glow if i % 5 == 0 else mat_stone)

bpy.ops.object.light_add(type="SUN", location=(5, -5, 10))
bpy.context.active_object.data.energy = 3.0
for x, y, col in [(-4, 2, (1.0, 0.45, 0.15)), (4, 2, (0.2, 0.75, 1.0))]:
    bpy.ops.object.light_add(type="POINT", location=(x, y, 3.0))
    bpy.context.active_object.data.energy = 260.0
    bpy.context.active_object.data.color = col

bpy.ops.object.camera_add(location=(0, -11, 4.2), rotation=(1.28, 0, 0))
scene.camera = bpy.context.active_object

if mode.startswith("cycles"):
    spp = 8 if mode == "cycles8" else 6
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = spp
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.06 if spp == 8 else 0.08
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.transmission_bounces = 0
    scene.cycles.volume_bounces = 0
else:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_raytracing = True

scene.render.image_settings.file_format = "PNG"
scene.render.filepath = f"/tmp/bench_{mode}.png"
t0 = time.time()
bpy.ops.render.render(write_still=True)
dt = time.time() - t0
print(f"=== BENCH [{mode}]: {dt:.2f} sec/frame (1920x1080) ===", flush=True)

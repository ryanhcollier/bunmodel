"""
Render all 8 reference expressions from /Users/collier/bun/_comfybun/assets/expressions/
using the upgraded 41-bone + 5-shape-key bunbun_meshy_rig.blend (does NOT overwrite or add keyframes).
"""
import os
import math
import bpy

RENDER_DIR = "/Users/collier/bun/_comfybun/blender/renders/meshy_all_8_exp_v2"
os.makedirs(RENDER_DIR, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
except Exception:
    scene.cycles.device = "CPU"

scene.cycles.samples = 28
scene.cycles.use_denoising = True
scene.render.resolution_x = 512
scene.render.resolution_y = 512

cam = bpy.data.objects["Bunbun_9x16_Camera"]
cam.location = (0.0, -4.85, -0.05)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam

arm = bpy.data.objects["Bunbun_Rig"]
head = bpy.data.objects["Bunbun_Head"]
pbs = arm.pose.bones
kbs = head.data.shape_keys.key_blocks


def reset_pose():
    arm.rotation_euler = (0.0, 0.0, 0.0)
    for kb in kbs:
        if kb.name != "Basis":
            kb.value = 0.0
    for pb in pbs:
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)


def render_pose(name):
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(RENDER_DIR, f"{name}.png")
    bpy.ops.render.render(write_still=True)


# 1. Mouth Closed (Clean sealed neutral mouth using mouthClose + gentle lip lift!)
reset_pose()
kbs["mouthClose"].value = 1.0
pbs["Jaw"].rotation_euler = (math.radians(-6), 0, 0)
pbs["Lip_Lower_C"].location = (0, 0.025, 0)
pbs["Lip_Lower_L"].location = (0, 0.020, 0)
pbs["Lip_Lower_R"].location = (0, 0.020, 0)
render_pose("01_mouth_closed")

# 2. Singing AA (Wide open singing jaw, arched brows, lifted upper orbital rim, plump chin!)
reset_pose()
pbs["Jaw"].rotation_euler = (math.radians(34), 0, 0)
pbs["Chin"].location = (0, -0.035, 0)
for s in ("L", "R"):
    pbs[f"Brow_Inner_{s}"].location = (0, 0.065, 0)
    pbs[f"Brow_Mid_{s}"].location = (0, 0.075, 0)
    pbs[f"Brow_Outer_{s}"].location = (0, 0.055, 0)
    pbs[f"Orbital_Upper_{s}"].location = (0, 0.035, 0)
    pbs[f"Lip_Upper_{s}"].location = (0, 0.020, 0)
render_pose("02_singing_aa")

# 3. Singing OO (Tight symmetric circular O-mouth with pursed upper & lower lips!)
reset_pose()
kbs["mouthFunnel"].value = 1.0
pbs["Jaw"].rotation_euler = (math.radians(10), 0, 0)
pbs["Mouth_Corner_L"].location = ( 0.065, -0.015, -0.035)
pbs["Mouth_Corner_R"].location = (-0.065, -0.015, -0.035)
pbs["Lip_Upper_C"].location = (0, -0.015, -0.035)
pbs["Lip_Lower_C"].location = (0,  0.030, -0.035)
for s in ("L", "R"):
    pbs[f"Brow_Inner_{s}"].location = (0, 0.035, 0)
    pbs[f"Brow_Mid_{s}"].location = (0, 0.040, 0)
render_pose("03_singing_oo")

# 4. Singing EE (Wide joyful smile, lifted cheeks & lower orbital bags, bright teeth!)
reset_pose()
kbs["mouthWideEE"].value = 1.0
pbs["Jaw"].rotation_euler = (math.radians(14), 0, 0)
pbs["Mouth_Corner_L"].location = (-0.055, 0.065, 0.02)
pbs["Mouth_Corner_R"].location = ( 0.055, 0.065, 0.02)
for s in ("L", "R"):
    pbs[f"Cheek_{s}"].location = (0, 0.060, 0)
    pbs[f"Orbital_Lower_{s}"].location = (0, 0.042, 0)
    pbs[f"Eyelid_Lower_{s}"].rotation_euler = (math.radians(-26), 0, 0)
    pbs[f"Lip_Upper_{s}"].location = (0, 0.025, 0)
    pbs[f"Brow_Mid_{s}"].location = (0, 0.045, 0)
render_pose("04_singing_ee")

# 5. Singing FF/VV (Lower lip tucked neatly under NewTeeth, expressive brows!)
reset_pose()
kbs["mouthF_V"].value = 1.0
pbs["Jaw"].rotation_euler = (math.radians(-2), 0, 0)
pbs["Lip_Lower_C"].location = (0, 0.030, 0.045)
pbs["Lip_Upper_C"].location = (0, 0.020, 0)
for s in ("L", "R"):
    pbs[f"Brow_Inner_{s}"].location = (0, 0.050, 0)
    pbs[f"Brow_Mid_{s}"].location = (0, 0.040, 0)
    pbs[f"Orbital_Lower_{s}"].location = (0, 0.022, 0)
render_pose("05_singing_ff_vv")

# 6. Intense Belt Squint (Orbital skin pinched tight > < + sealed eyelids + wide belting mouth!)
reset_pose()
kbs["eyeSquintBelt"].value = 1.0
pbs["Jaw"].rotation_euler = (math.radians(38), 0, 0)
pbs["Chin"].location = (0, -0.040, 0)
for s, sx in (("L", -1.0), ("R", 1.0)):
    pbs[f"Eyelid_Upper_{s}"].rotation_euler = (math.radians(78), 0, math.radians(sx * -10))
    pbs[f"Eyelid_Lower_{s}"].rotation_euler = (math.radians(-86), 0, math.radians(sx * 10))
    pbs[f"Orbital_Upper_{s}"].location = (0, -0.045, 0)
    pbs[f"Orbital_Lower_{s}"].location = (0,  0.055, 0)
    pbs[f"Orbital_Inner_{s}"].location = (sx * -0.020, -0.025, 0)
    pbs[f"Brow_Inner_{s}"].location = (0, -0.075, 0)
    pbs[f"Brow_Mid_{s}"].location = (0, -0.055, 0)
    pbs[f"Cheek_{s}"].location = (0, 0.065, 0)
    pbs[f"Lip_Upper_{s}"].location = (0, 0.028, 0)
render_pose("06_intense_belt")

# 7. Soft Soulful Croon (Dreamy drooped upper eyelids + drooped upper orbital skin + gentle croon mouth!)
reset_pose()
kbs["mouthFunnel"].value = 0.45
pbs["Jaw"].rotation_euler = (math.radians(14), 0, 0)
for s in ("L", "R"):
    pbs[f"Eyelid_Upper_{s}"].rotation_euler = (math.radians(48), 0, 0)
    pbs[f"Eyelid_Lower_{s}"].rotation_euler = (math.radians(-24), 0, 0)
    pbs[f"Orbital_Upper_{s}"].location = (0, -0.035, 0)
    pbs[f"Orbital_Lower_{s}"].location = (0,  0.022, 0)
    pbs[f"Brow_Inner_{s}"].location = (0,  0.055, 0)
    pbs[f"Brow_Outer_{s}"].location = (0, -0.025, 0)
render_pose("07_soulful_croon")

# 8. Confident Smirk (Closed mouth, furrowed left orbital/brow + half-lidded left eye, raised right brow & smirk corner!)
reset_pose()
kbs["mouthClose"].value = 0.92
pbs["Jaw"].rotation_euler = (math.radians(-6), 0, 0)
pbs["Brow_Inner_L"].location = (0, -0.075, 0)
pbs["Brow_Mid_L"].location = (0, -0.055, 0)
pbs["Orbital_Upper_L"].location = (0, -0.042, 0)
pbs["Orbital_Lower_L"].location = (0,  0.028, 0)
pbs["Eyelid_Upper_L"].rotation_euler = (math.radians(52), 0, 0)
pbs["Brow_Mid_R"].location = (0,  0.072, 0)
pbs["Brow_Outer_R"].location = (0,  0.058, 0)
pbs["Orbital_Upper_R"].location = (0,  0.032, 0)
pbs["Mouth_Corner_R"].location = (0.045, 0.075, 0)
pbs["Lip_Upper_R"].location = (0.015, 0.032, 0)
pbs["Lip_Lower_R"].location = (0.015, 0.035, 0)
pbs["Cheek_R"].location = (0, 0.062, 0)
pbs["Ear_R_02"].rotation_euler = (math.radians(18), 0, math.radians(-8))
pbs["Ear_R_03"].rotation_euler = (math.radians(42), 0, math.radians(-14))
render_pose("08_smirk")

print("Rendered all 8 expressions with 41-bone facial/orbital rig!")

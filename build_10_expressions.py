"""
Duplicates bunbun_meshy_rig_v0.2.50.blend into bunbun_10_expressions_v0.2.50.blend
and keys a 240-frame (10.0s @ 24 fps) animated timeline showcasing 10 completely
different facial expressions (1.0s per expression: 16f hold + 8f smooth transition),
plus bespoke 3-point cinematic lighting setups tailored to accentuate each expression.
Camera stays locked straight-on from the front.
"""
import math
import bpy
from mathutils import Vector, Matrix

OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.50.blend"
FPS = 24
HOLD_FRAMES = 16   # ~0.67s hold + 8f (~0.33s) transition = exact 1.0s (24f) per expression
TRANS_FRAMES = 8

AIM_TARGET = Vector((0.0, -0.20, -0.20))


def deg(x):
    return math.radians(x)


def aim_euler_continuous(loc, prev_euler=None):
    """Compute XYZ Euler rotation aiming local -Z at AIM_TARGET, unwrapped continuously from prev_euler."""
    direction = AIM_TARGET - Vector(loc)
    quat = direction.to_track_quat("-Z", "Y")
    eul = quat.to_euler("XYZ")
    if prev_euler is not None:
        eul = eul.copy()
        for idx in range(3):
            diff = eul[idx] - prev_euler[idx]
            while diff > math.pi:
                eul[idx] -= 2.0 * math.pi
                diff -= 2.0 * math.pi
            while diff < -math.pi:
                eul[idx] += 2.0 * math.pi
                diff += 2.0 * math.pi
    return eul


def smooth_fcurves(action):
    if not action:
        return
    fcurves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcurves.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        fcurves.extend(action.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def main():
    scene = bpy.context.scene
    rig = bpy.data.objects["Bunbun_Rig"]
    head = bpy.data.objects["Bunbun_Head"]
    sks = head.data.shape_keys.key_blocks

    light_names = ["Key_Softbox_UL", "Fill_Softbox_R", "Rim_Backlight"]
    lights = {name: bpy.data.objects[name] for name in light_names}

    # Clear existing animation & markers
    if rig.animation_data:
        rig.animation_data_clear()
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data_clear()
    for lo in lights.values():
        if lo.animation_data:
            lo.animation_data_clear()
        if lo.data.animation_data:
            lo.data.animation_data_clear()
    scene.timeline_markers.clear()

    # Keep camera locked straight-on from the front
    cam = bpy.data.objects.get("Bunbun_9x16_Camera")
    if cam:
        if cam.animation_data:
            cam.animation_data_clear()
        cam.parent = None
        cam.matrix_parent_inverse.identity()
        cam.location = (0.0, -7.2, 0.0)
        cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        scene.camera = cam

    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 240  # 10 expressions * 24 frames = 10.0s (1s per expression)

    ear_r_03_rest = (deg(58.0), deg(-10.0), deg(-62.0))
    pbs = rig.pose.bones

    def ear_world_deg(bname, wx=0.0, wy=0.0, wz=0.0):
        """Convert desired world-space Euler (wx, wy, wz) degrees into exact local Euler degrees for an ear bone."""
        b = rig.data.bones[bname]
        m = b.matrix_local.to_3x3()
        rw = Matrix.Rotation(deg(wz), 3, "Z") @ Matrix.Rotation(deg(wy), 3, "Y") @ Matrix.Rotation(deg(wx), 3, "X")
        rl = m.inverted() @ rw @ m
        e = rl.to_euler("XYZ")
        return (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))

    def ear_pose_dict(l01, l02, l03, r01, r02, r03, override_r03_rest=False):
        """Build bone rotation dict for both ears from world-space (wx, wy, wz) degree tuples."""
        d = {
            "Ear_L_01": ear_world_deg("Ear_L_01", *l01),
            "Ear_L_02": ear_world_deg("Ear_L_02", *l02),
            "Ear_L_03": ear_world_deg("Ear_L_03", *l03),
            "Ear_R_01": ear_world_deg("Ear_R_01", *r01),
            "Ear_R_02": ear_world_deg("Ear_R_02", *r02),
        }
        r3_local = ear_world_deg("Ear_R_03", *r03)
        if override_r03_rest:
            # Subtract ear_r_03_rest so apply_and_key lands on exact r3_local (unbends flopped tip!)
            d["Ear_R_03"] = (
                r3_local[0] - math.degrees(ear_r_03_rest[0]),
                r3_local[1] - math.degrees(ear_r_03_rest[1]),
                r3_local[2] - math.degrees(ear_r_03_rest[2]),
            )
        else:
            d["Ear_R_03"] = r3_local
        return d

    key_bones = [
        "Head", "Jaw", "Ear_L_01", "Ear_L_02", "Ear_L_03", "Ear_R_01", "Ear_R_02", "Ear_R_03",
        "Eye_L", "Eye_R", "Eyelid_Upper_L", "Eyelid_Upper_R",
        "Brow_Inner_L", "Brow_Mid_L", "Brow_Outer_L",
        "Brow_Inner_R", "Brow_Mid_R", "Brow_Outer_R",
        "Orbital_Upper_L", "Orbital_Lower_L", "Orbital_Upper_R", "Orbital_Lower_R",
        "Mouth_Corner_L", "Mouth_Corner_R", "Cheek_L", "Cheek_R",
        "Lip_Upper_C", "Lip_Lower_C", "Nose",
    ]

    # Bespoke 3-point lighting rigs per expression:
    # Each entry: light_name -> (loc, energy, size, (r, g, b))
    LIGHT_SETUPS = {
        # 1. Neutral Calm — Classic Butterfly / Paramount Studio
        "01_Neutral": {
            "Key_Softbox_UL": ((0.0, -2.2, 3.2), 360.0, 2.2, (1.0, 0.97, 0.95)),
            "Fill_Softbox_R": ((4.0, -2.2, 0.7), 140.0, 2.6, (0.90, 0.94, 1.0)),
            "Rim_Backlight":  ((0.8, 2.6, 1.8), 260.0, 1.8, (1.0, 0.95, 0.98)),
        },
        # 2. Joyful Wide Grin — High-Key Broad Beauty (bright, warm, sparkling catchlights)
        "02_Joyful_Grin": {
            "Key_Softbox_UL": ((-1.4, -3.2, 1.6), 440.0, 2.8, (1.0, 0.98, 0.92)),
            "Fill_Softbox_R": ((2.8, -3.0, 0.9), 260.0, 3.0, (0.98, 0.98, 1.0)),
            "Rim_Backlight":  ((0.0, 2.5, 2.4), 320.0, 2.2, (1.0, 0.96, 0.92)),
        },
        # 3. Shocked / Surprised — Hard Frontal Flash / Deer-in-Headlights
        "03_Shocked": {
            "Key_Softbox_UL": ((0.0, -3.6, 0.3), 500.0, 0.85, (0.96, 0.98, 1.0)),
            "Fill_Softbox_R": ((4.5, -1.8, 0.5), 65.0, 2.5, (0.86, 0.92, 1.0)),
            "Rim_Backlight":  ((0.0, 2.8, 2.6), 360.0, 1.2, (0.92, 0.96, 1.0)),
        },
        # 4. Tired & Sleepy — Low-Key Late-Night Side-Window / Moonlight
        "04_Tired_Sleepy": {
            "Key_Softbox_UL": ((-3.8, -1.6, 1.4), 250.0, 2.8, (0.80, 0.87, 1.0)),
            "Fill_Softbox_R": ((4.6, -2.0, -0.6), 45.0, 3.0, (0.74, 0.82, 0.98)),
            "Rim_Backlight":  ((2.0, 2.2, -0.4), 200.0, 2.2, (1.0, 0.86, 0.72)),
        },
        # 5. Confident Smirk — Classic 45-deg Rembrandt Chiaroscuro
        "05_Confident_Smirk": {
            "Key_Softbox_UL": ((-2.6, -2.4, 2.2), 460.0, 1.35, (1.0, 0.94, 0.86)),
            "Fill_Softbox_R": ((3.8, -2.2, 0.4), 80.0, 2.4, (0.84, 0.91, 1.0)),
            "Rim_Backlight":  ((2.2, 2.2, 1.4), 350.0, 1.3, (0.92, 0.96, 1.0)),
        },
        # 6. Angry / Grumpy Scowl — Dramatic Under-Lit + Deep Brow-Shadow Split
        "06_Angry_Scowl": {
            "Key_Softbox_UL": ((-0.9, -3.0, -1.8), 380.0, 1.25, (1.0, 0.80, 0.72)),
            "Fill_Softbox_R": ((2.2, -1.2, 3.3), 260.0, 1.15, (0.80, 0.88, 1.0)),
            "Rim_Backlight":  ((0.0, 2.6, 2.2), 420.0, 1.4, (1.0, 0.76, 0.74)),
        },
        # 7. Sad / Pleading — Soft Top-Down Melancholy Overcast
        "07_Sad_Pleading": {
            "Key_Softbox_UL": ((0.0, -1.2, 4.0), 330.0, 3.0, (0.82, 0.89, 1.0)),
            "Fill_Softbox_R": ((3.8, -2.4, -0.5), 95.0, 3.2, (0.80, 0.87, 0.98)),
            "Rim_Backlight":  ((-1.6, 2.6, 2.0), 210.0, 2.4, (0.88, 0.93, 1.0)),
        },
        # 8. Intense Singing Belt — Concert Stage Overhead Spotlight + Dual Kickers
        "08_Intense_Belt": {
            "Key_Softbox_UL": ((1.6, -2.4, 3.4), 560.0, 1.0, (1.0, 0.92, 0.82)),
            "Fill_Softbox_R": ((-2.8, 1.6, 1.6), 360.0, 1.2, (0.76, 0.88, 1.0)),
            "Rim_Backlight":  ((2.6, 2.0, 2.2), 480.0, 1.2, (1.0, 0.88, 0.76)),
        },
        # 9. Goofy Buck-Tooth Bite — Playful Side-Split Comic Cross-Light
        "09_BuckTooth_Bite": {
            "Key_Softbox_UL": ((2.8, -2.6, 1.2), 430.0, 1.5, (1.0, 0.96, 0.88)),
            "Fill_Softbox_R": ((-3.2, -2.6, -0.4), 175.0, 2.4, (0.88, 0.95, 1.0)),
            "Rim_Backlight":  ((-2.0, 2.4, 1.8), 310.0, 1.5, (1.0, 0.92, 0.96)),
        },
        # 10. Kissy Pucker / Ooh — Soft Clamshell Beauty-Dish Romantic Glow
        "10_Kissy_Pucker": {
            "Key_Softbox_UL": ((0.0, -3.2, 1.4), 390.0, 3.0, (1.0, 0.94, 0.93)),
            "Fill_Softbox_R": ((2.4, -2.8, -1.0), 215.0, 3.2, (1.0, 0.95, 0.92)),
            "Rim_Backlight":  ((0.0, 2.4, 2.4), 350.0, 2.4, (1.0, 0.90, 0.95)),
        },
    }

    prev_light_eulers = {name: None for name in light_names}

    def reset_pose():
        for pb in pbs:
            pb.location = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)
            pb.rotation_euler = ear_r_03_rest if pb.name == "Ear_R_03" else (0.0, 0.0, 0.0)
        for kb in sks:
            if kb.name != "Basis":
                kb.value = 0.0

    def apply_and_key(frame, exp_name, bones=None, locs=None, shapes=None, scales=None):
        scene.frame_set(frame)
        reset_pose()
        if bones:
            for bname, (rx, ry, rz) in bones.items():
                pb = pbs.get(bname)
                if pb:
                    if bname == "Ear_R_03":
                        pb.rotation_euler = (ear_r_03_rest[0] + deg(rx), ear_r_03_rest[1] + deg(ry), ear_r_03_rest[2] + deg(rz))
                    else:
                        pb.rotation_euler = (deg(rx), deg(ry), deg(rz))
        if locs:
            for bname, loc in locs.items():
                pb = pbs.get(bname)
                if pb:
                    pb.location = loc
        if scales:
            for bname, sc in scales.items():
                pb = pbs.get(bname)
                if pb:
                    pb.scale = sc
        if shapes:
            for sname, val in shapes.items():
                kb = sks.get(sname)
                if kb:
                    kb.value = val

        for bname in key_bones:
            pb = pbs.get(bname)
            if pb:
                pb.keyframe_insert(data_path="rotation_euler", frame=frame)
                pb.keyframe_insert(data_path="location", frame=frame)
                if bname.startswith("Ear_"):
                    pb.keyframe_insert(data_path="scale", frame=frame)
        for kb in sks:
            if kb.name != "Basis":
                kb.keyframe_insert(data_path="value", frame=frame)

        # Apply & key the 3-point cinematic lighting setup for this expression
        lsetup = LIGHT_SETUPS[exp_name]
        for lname, (lloc, lenergy, lsize, lcol) in lsetup.items():
            lo = lights[lname]
            lo.location = lloc
            eul = aim_euler_continuous(lloc, prev_light_eulers[lname])
            prev_light_eulers[lname] = eul.copy()
            lo.rotation_euler = eul
            lo.data.energy = lenergy
            lo.data.size = lsize
            lo.data.color = lcol

            lo.keyframe_insert(data_path="location", frame=frame)
            lo.keyframe_insert(data_path="rotation_euler", frame=frame)
            lo.data.keyframe_insert(data_path="energy", frame=frame)
            lo.data.keyframe_insert(data_path="size", frame=frame)
            lo.data.keyframe_insert(data_path="color", frame=frame)

    # 10 Completely Different Facial Expressions
    EXPRESSIONS = [
        # 1. Neutral Calm
        ("01_Neutral",
         {"Head": (0, 0, 0)},
         {},
         {}),

        # 2. Joyful Wide Grin (gleaming uniform white teeth + excited pointed ears!)
        ("02_Joyful_Grin",
         {"Head": (-4.0, 3.0, 4.0), "Jaw": (22.0, 0, 0),
          **ear_pose_dict((-6, 16, 0), (-4, 8, 0), (0, 2, 0),
                          (-6, -16, 0), (-4, -8, 0), (0, -2, 0),
                          override_r03_rest=True)},
         {"Brow_Inner_L": (0, 0.026, 0), "Brow_Mid_L": (0, 0.032, 0), "Brow_Outer_L": (0, 0.024, 0),
          "Brow_Inner_R": (0, 0.026, 0), "Brow_Mid_R": (0, 0.032, 0), "Brow_Outer_R": (0, 0.024, 0),
          "Cheek_L": (0, 0.042, 0.018), "Cheek_R": (0, 0.042, 0.018),
          "Orbital_Lower_L": (0, 0.028, 0), "Orbital_Lower_R": (0, 0.028, 0),
          "Mouth_Corner_L": (-0.028, 0.036, 0), "Mouth_Corner_R": (0.028, 0.036, 0),
          "Lip_Upper_C": (0, 0.018, 0)},
         {"mouthWideEE": 0.95, "viseme_AA_AH": 0.35}),

        # 3. Shocked / Surprised (both ears bolt upright & pointed!)
        ("03_Shocked",
         {"Head": (-7.0, -2.0, -3.0), "Jaw": (29.0, 0, 0),
          **ear_pose_dict((-8, 22, 0), (-6, 10, 0), (-2, 4, 0),
                          (-8, -22, 0), (-6, -10, 0), (-2, -4, 0),
                          override_r03_rest=True),
          "Eye_L": (4, 0, 0), "Eye_R": (4, 0, 0)},
         {"Brow_Inner_L": (0, 0.052, 0), "Brow_Mid_L": (0, 0.056, 0), "Brow_Outer_L": (0, 0.044, 0),
          "Brow_Inner_R": (0, 0.052, 0), "Brow_Mid_R": (0, 0.056, 0), "Brow_Outer_R": (0, 0.044, 0),
          "Orbital_Upper_L": (0, 0.024, 0), "Orbital_Upper_R": (0, 0.024, 0),
          "Lip_Upper_C": (0, 0.016, 0)},
         {"viseme_OH_AW": 0.95, "mouthFunnel": 0.45}),

        # 4. Tired & Sleepy (both ears heavily drooped down!)
        ("04_Tired_Sleepy",
         {"Head": (9.0, -7.0, -4.0), "Jaw": (8.5, 0, 0),
          "Eyelid_Upper_L": (128, 0, 0), "Eyelid_Upper_R": (124, 0, 0),
          "Eye_L": (-7, 0, 3), "Eye_R": (-7, 0, 3),
          **ear_pose_dict((16, -38, 0), (18, -30, 0), (16, -24, 0),
                          (16, 38, 0), (18, 30, 0), (16, 24, 0),
                          override_r03_rest=True)},
         {"Brow_Inner_L": (0, 0.012, 0), "Brow_Mid_L": (0, -0.014, 0), "Brow_Outer_L": (0, -0.026, 0),
          "Brow_Inner_R": (0, 0.012, 0), "Brow_Mid_R": (0, -0.014, 0), "Brow_Outer_R": (0, -0.026, 0),
          "Orbital_Upper_L": (0, -0.014, 0), "Orbital_Upper_R": (0, -0.014, 0),
          "Mouth_Corner_L": (0, -0.014, 0), "Mouth_Corner_R": (0, -0.014, 0)},
         {"mouthFunnel": 0.25}),

        # 5. Confident Smirk
        ("05_Confident_Smirk",
         {"Head": (-2.5, 8.5, 8.0), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (106, 0, 0), "Eyelid_Upper_R": (0, 0, 0),
          "Eye_L": (0, 0, -7), "Eye_R": (0, 0, -7),
          "Ear_L_01": (6, 0, -4), "Ear_R_01": (-8, 0, -5)},
         {"Brow_Inner_L": (0, -0.032, 0), "Brow_Mid_L": (0, -0.024, 0), "Brow_Outer_L": (0, -0.012, 0),
          "Brow_Inner_R": (0, 0.022, 0), "Brow_Mid_R": (0, 0.046, 0), "Brow_Outer_R": (0, 0.038, 0),
          "Orbital_Upper_L": (0, -0.020, 0), "Orbital_Upper_R": (0, 0.018, 0),
          "Mouth_Corner_R": (0.026, 0.040, 0.012), "Cheek_R": (0, 0.034, 0.012),
          "Mouth_Corner_L": (0, -0.010, 0)},
         {"viseme_M_B_P_Press": 0.35}),

        # 6. Angry / Grumpy Scowl (dramatic V-angled brows + aligned angled eyelids)
        ("06_Angry_Scowl",
         {"Head": (7.5, 0.0, -3.0), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (86, 28, 0), "Eyelid_Upper_R": (86, -28, 0),
          "Eye_L": (5, 0, 2), "Eye_R": (5, 0, 2),
          "Ear_L_01": (18, -8, -12), "Ear_L_02": (10, 0, 0),
          "Ear_R_01": (18, 8, 12), "Ear_R_02": (10, 0, 0)},
         {"Brow_Inner_L": (0, -0.056, 0), "Brow_Mid_L": (0, -0.022, 0), "Brow_Outer_L": (0, 0.024, 0),
          "Brow_Inner_R": (0, -0.056, 0), "Brow_Mid_R": (0, -0.022, 0), "Brow_Outer_R": (0, 0.024, 0),
          "Orbital_Upper_L": (0, -0.018, 0), "Orbital_Upper_R": (0, -0.018, 0),
          "Orbital_Lower_L": (0, 0.024, 0), "Orbital_Lower_R": (0, 0.024, 0),
          "Nose": (0, 0.026, 0),
          "Mouth_Corner_L": (0.008, -0.028, 0), "Mouth_Corner_R": (-0.008, -0.028, 0)},
         {"browAngryScowl": 1.0, "viseme_M_B_P_Press": 0.90, "mouthClose": 0.50}),

        # 7. Sad / Pleading Puppy-Dog (sympathetic droopy ears)
        ("07_Sad_Pleading",
         {"Head": (9.5, -8.5, -6.0), "Jaw": (5.5, 0, 0),
          "Eyelid_Upper_L": (108, 0, 0), "Eyelid_Upper_R": (108, 0, 0),
          "Eye_L": (4, 0, 4), "Eye_R": (4, 0, 4),
          **ear_pose_dict((12, -28, 0), (14, -22, 0), (12, -18, 0),
                          (12, 28, 0), (14, 22, 0), (12, 18, 0),
                          override_r03_rest=True)},
         {"Brow_Inner_L": (0, 0.050, 0), "Brow_Mid_L": (0, 0.012, 0), "Brow_Outer_L": (0, -0.036, 0),
          "Brow_Inner_R": (0, 0.050, 0), "Brow_Mid_R": (0, 0.012, 0), "Brow_Outer_R": (0, -0.036, 0),
          "Mouth_Corner_L": (0.006, -0.032, 0), "Mouth_Corner_R": (-0.006, -0.032, 0)},
         {"mouthFunnel": 0.30, "viseme_SH_CH_R": 0.25}),

        # 8. Intense Singing Belt (squeezed-shut eyes + huge open mouth + straightly elongated ears!)
        ("08_Intense_Belt",
         {"Head": (-11.0, -2.5, -3.5), "Jaw": (33.0, 0, 0),
          "Eyelid_Upper_L": (158, 0, 0), "Eyelid_Upper_R": (158, 0, 0),
          **ear_pose_dict((-10, 18, 0), (-6, 10, 0), (-2, 4, 0),
                          (-10, -18, 0), (-6, -10, 0), (-2, -4, 0),
                          override_r03_rest=True)},
         {"Brow_Inner_L": (0, -0.034, 0), "Brow_Mid_L": (0, -0.026, 0), "Brow_Outer_L": (0, -0.016, 0),
          "Brow_Inner_R": (0, -0.034, 0), "Brow_Mid_R": (0, -0.026, 0), "Brow_Outer_R": (0, -0.016, 0),
          "Orbital_Upper_L": (0, -0.024, 0), "Orbital_Upper_R": (0, -0.024, 0),
          "Orbital_Lower_L": (0, 0.032, 0), "Orbital_Lower_R": (0, 0.032, 0),
          "Cheek_L": (0, 0.040, 0.016), "Cheek_R": (0, 0.040, 0.016),
          "Nose": (0, 0.022, 0), "Lip_Upper_C": (0, 0.020, 0)},
         {"eyeSquintBelt": 1.0, "viseme_AA_AH": 1.0}),

        # 9. Goofy Buck-Tooth Bite (FF/VV)
        ("09_BuckTooth_Bite",
         {"Head": (3.0, 9.0, -5.0), "Jaw": (9.5, 0, 0),
          "Eye_L": (2, 0, 10), "Eye_R": (2, 0, 10),
          "Ear_L_01": (-8, 0, 5), "Ear_R_01": (8, 0, 6)},
         {"Brow_Inner_L": (0, 0.028, 0), "Brow_Mid_L": (0, 0.024, 0), "Brow_Outer_L": (0, -0.012, 0),
          "Brow_Inner_R": (0, 0.028, 0), "Brow_Mid_R": (0, 0.024, 0), "Brow_Outer_R": (0, -0.012, 0),
          "Lip_Upper_C": (0, 0.024, 0),
          "Mouth_Corner_L": (-0.014, 0.016, 0), "Mouth_Corner_R": (0.014, 0.016, 0)},
         {"mouthF_V": 1.0}),

        # 10. Kissy Pucker / Ooh (crisp circular "o" pucker matched 1:1 to bunbun_exp_03_singing_oo.png!)
        ("10_Kissy_Pucker",
         {"Head": (1.5, -2.5, 2.0), "Jaw": (5.0, 0, 0),
          "Eyelid_Upper_L": (0, 0, 0), "Eyelid_Upper_R": (0, 0, 0),
          "Eye_L": (2, 0, 0), "Eye_R": (2, 0, 0),
          "Ear_L_01": (-3, 0, 2), "Ear_R_01": (-3, 0, -2)},
         {"Brow_Inner_L": (0, 0.026, 0), "Brow_Mid_L": (0, 0.028, 0), "Brow_Outer_L": (0, 0.012, 0),
          "Brow_Inner_R": (0, 0.026, 0), "Brow_Mid_R": (0, 0.028, 0), "Brow_Outer_R": (0, 0.012, 0),
          "Mouth_Corner_L": (0.032, 0.004, -0.018), "Mouth_Corner_R": (-0.032, 0.004, -0.018),
          "Lip_Upper_C": (0, -0.006, -0.014), "Lip_Lower_C": (0, -0.006, -0.016)},
         {"mouthFunnel": 1.0}),
    ]

    # Key each expression for 16f hold + 8f smooth transition (exact 1.0s per expression @ 24fps)
    BELT_EAR_SCALES = {
        "Ear_L_01": (0.97, 1.07, 0.97), "Ear_L_02": (0.97, 1.07, 0.97), "Ear_L_03": (0.97, 1.06, 0.97),
        "Ear_R_01": (0.97, 1.07, 0.97), "Ear_R_02": (0.97, 1.07, 0.97), "Ear_R_03": (0.97, 1.06, 0.97),
    }

    for i, (name, bones, locs, shapes) in enumerate(EXPRESSIONS):
        f_start = i * (HOLD_FRAMES + TRANS_FRAMES) + 1
        f_end = f_start + HOLD_FRAMES - 1
        sc = BELT_EAR_SCALES if name == "08_Intense_Belt" else None

        scene.timeline_markers.new(name, frame=f_start)

        apply_and_key(f_start, name, bones=bones, locs=locs, shapes=shapes, scales=sc)
        if i == 0:
            apply_and_key(6, name, bones=bones, locs=locs, shapes=shapes, scales=sc)
            apply_and_key(8, name, bones={**bones, "Eyelid_Upper_L": (158, 0, 0), "Eyelid_Upper_R": (158, 0, 0)}, locs=locs, shapes=shapes, scales=sc)
            apply_and_key(11, name, bones=bones, locs=locs, shapes=shapes, scales=sc)
        apply_and_key(f_end, name, bones=bones, locs=locs, shapes=shapes, scales=sc)

    # Loop cleanly back to 01_Neutral at frame 240
    apply_and_key(240, EXPRESSIONS[0][0], bones=EXPRESSIONS[0][1], locs=EXPRESSIONS[0][2], shapes=EXPRESSIONS[0][3])

    # Apply AUTO_CLAMPED Bezier handles on all F-curves (rig, shape keys, and all 3 lights!)
    if rig.animation_data:
        smooth_fcurves(rig.animation_data.action)
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        smooth_fcurves(head.data.shape_keys.animation_data.action)
    for lo in lights.values():
        if lo.animation_data:
            smooth_fcurves(lo.animation_data.action)
        if lo.data.animation_data:
            smooth_fcurves(lo.data.animation_data.action)

    scene.frame_set(1)
    bpy.context.view_layer.update()

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Created 240-frame (10s) 10-expression + 3-point lighting project -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

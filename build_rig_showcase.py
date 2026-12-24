"""
Builds the full 408-frame (17.0s @ 24 fps) Rig Showcase Reel inside
/Users/collier/bun/_comfybun/blender/bunbun_expressions_v0.2.54.blend (scene: `expressions`):
- Frames 1-48   (2.0s): Looking straight at camera, rolling both ears in a front-to-back wave
- Frames 49-72  (1.0s): Big cheeky wink to camera
- Frames 73-360 (12.0s): 12 completely varied expressions (super mad -> overjoyed, 1s each)
                         with tailored expressive ear posing on every single expression
- Frames 361-408 (2.0s): Anticipation squash -> quick hop/pop 360 deg spin with overshoot
                         easing & ear follow-through -> bouncy landing settle
Keeps camera locked straight-on and all 3 lights completely static (0 keyframes).
"""
import math
import bpy
from mathutils import Matrix

BLEND_PATH = "/Users/collier/bun/_comfybun/blender/bunbun_expressions_v0.2.54.blend"
FPS = 24


def deg(x):
    return math.radians(x)


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease_in_out_cubic(t):
    t = clamp(t, 0.0, 1.0)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_out_back(t, s=1.45):
    t = clamp(t, 0.0, 1.0)
    u = t - 1.0
    return 1.0 + (s + 1.0) * (u ** 3) + s * (u ** 2)


def find_obj(scene, prefix):
    for o in scene.objects:
        if o.name == prefix:
            return o
    for o in scene.objects:
        if o.name.startswith(prefix):
            return o
    return None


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
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.data.scenes["expressions"]
    for w in bpy.context.window_manager.windows:
        w.scene = scene

    rig = find_obj(scene, "Bunbun_Rig")
    head = find_obj(scene, "Bunbun_Head")
    cam = find_obj(scene, "Bunbun_9x16_Camera")
    sks = head.data.shape_keys.key_blocks

    # Clear rig & shape-key actions (preserving shape-key Drivers like upperMuzzleScrunch!)
    if rig.animation_data:
        rig.animation_data.action = None
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data.action = None

    # Keep all 3 lights 100% static (0 keyframes)
    for o in scene.objects:
        if o.type == "LIGHT":
            if o.animation_data:
                o.animation_data_clear()
            if o.data.animation_data:
                o.data.animation_data_clear()

    # Clear old VSE audio strips & timeline markers
    if scene.sequence_editor:
        seq_coll = scene.sequence_editor.strips if hasattr(scene.sequence_editor, "strips") else scene.sequence_editor.sequences
        for sq in list(seq_coll):
            if sq.type == "SOUND":
                seq_coll.remove(sq)
    scene.timeline_markers.clear()

    # Lock camera straight-on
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
    scene.frame_end = 408  # 17.0s @ 24 fps

    ear_r_03_rest = (deg(58.0), deg(-10.0), deg(-62.0))
    pbs = rig.pose.bones

    key_bones = [
        "Head", "Jaw", "Ear_L_01", "Ear_L_02", "Ear_L_03", "Ear_R_01", "Ear_R_02", "Ear_R_03",
        "Eye_L", "Eye_R", "Eyelid_Upper_L", "Eyelid_Upper_R",
        "Brow_Inner_L", "Brow_Mid_L", "Brow_Outer_L",
        "Brow_Inner_R", "Brow_Mid_R", "Brow_Outer_R",
        "Orbital_Upper_L", "Orbital_Lower_L", "Orbital_Upper_R", "Orbital_Lower_R",
        "Mouth_Corner_L", "Mouth_Corner_R", "Cheek_L", "Cheek_R",
        "Lip_Upper_C", "Lip_Lower_C", "Nose",
    ]

    # Shape keys that are animated directly (skip Basis & driver-controlled upperMuzzleScrunch)
    anim_sk_names = [
        kb.name for kb in sks
        if kb.name not in ("Basis", "upperMuzzleScrunch")
    ]

    def ear_world_deg(bname, wx=0.0, wy=0.0, wz=0.0):
        b = rig.data.bones[bname]
        m = b.matrix_local.to_3x3()
        rw = Matrix.Rotation(deg(wz), 3, "Z") @ Matrix.Rotation(deg(wy), 3, "Y") @ Matrix.Rotation(deg(wx), 3, "X")
        rl = m.inverted() @ rw @ m
        e = rl.to_euler("XYZ")
        return (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))

    def ear_pose(l01, l02, l03, r01, r02, r03, unbend_r03=True):
        d = {
            "Ear_L_01": ear_world_deg("Ear_L_01", *l01),
            "Ear_L_02": ear_world_deg("Ear_L_02", *l02),
            "Ear_L_03": ear_world_deg("Ear_L_03", *l03),
            "Ear_R_01": ear_world_deg("Ear_R_01", *r01),
            "Ear_R_02": ear_world_deg("Ear_R_02", *r02),
        }
        r3 = ear_world_deg("Ear_R_03", *r03)
        if unbend_r03:
            d["Ear_R_03"] = (
                r3[0] - math.degrees(ear_r_03_rest[0]),
                r3[1] - math.degrees(ear_r_03_rest[1]),
                r3[2] - math.degrees(ear_r_03_rest[2]),
            )
        else:
            d["Ear_R_03"] = r3
        return d

    def reset_pose():
        for pb in pbs:
            pb.location = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)
            pb.rotation_euler = ear_r_03_rest if pb.name == "Ear_R_03" else (0.0, 0.0, 0.0)
        for sname in anim_sk_names:
            sks[sname].value = 0.0

    def apply_and_key(frame, bones=None, locs=None, scales=None, shapes=None, raw_head_rot=None):
        scene.frame_set(frame)
        reset_pose()
        if bones:
            for bname, (rx, ry, rz) in bones.items():
                pb = pbs.get(bname)
                if pb:
                    if bname == "Ear_R_03":
                        pb.rotation_euler = (
                            ear_r_03_rest[0] + deg(rx),
                            ear_r_03_rest[1] + deg(ry),
                            ear_r_03_rest[2] + deg(rz),
                        )
                    else:
                        pb.rotation_euler = (deg(rx), deg(ry), deg(rz))
        if raw_head_rot is not None:
            pbs["Head"].rotation_euler = tuple(deg(a) for a in raw_head_rot)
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
                if sname in sks and sname != "upperMuzzleScrunch":
                    sks[sname].value = val

        for bname in key_bones:
            pb = pbs.get(bname)
            if pb:
                pb.keyframe_insert(data_path="rotation_euler", frame=frame)
                pb.keyframe_insert(data_path="location", frame=frame)
                if bname == "Head" or bname.startswith("Ear_"):
                    pb.keyframe_insert(data_path="scale", frame=frame)
        for sname in anim_sk_names:
            sks[sname].keyframe_insert(data_path="value", frame=frame)

    # =========================================================================
    # ACT 1 (Frames 1-48, 2.0s): Straight at camera + Front-to-Back Ear Wave!
    # =========================================================================
    scene.timeline_markers.new("00_Ear_Wave_Intro", frame=1)
    for f in range(1, 49, 2):
        t = (f - 1) / 47.0  # 0 -> 1 over 2 seconds
        # Smooth ramp-in & ramp-out envelope so wave starts/ends gracefully
        env = smoothstep(t / 0.14) * smoothstep((1.0 - t) / 0.14)
        # 2 full front-to-back wave cycles over 2 seconds (1 Hz)
        phase = 2.0 * math.pi * 2.0 * t
        # Front (+X) to Back (-X) traveling wave down 01 -> 02 -> 03 with 75-deg lag per joint!
        wx1 = env * 28.0 * math.sin(phase)
        wx2 = env * 34.0 * math.sin(phase - 1.25)
        wx3 = env * 38.0 * math.sin(phase - 2.50)
        # Subtle sympathetic lateral sway
        wy1 = env * 6.0 * math.cos(phase)
        wy2 = env * 8.0 * math.cos(phase - 1.25)
        wy3 = env * 10.0 * math.cos(phase - 2.50)

        ep = ear_pose(
            (wx1, wy1, 0), (wx2, wy2, 0), (wx3, wy3, 0),
            (wx1, -wy1, 0), (wx2, -wy2, 0), (wx3, -wy3, 0),
            unbend_r03=True,
        )
        apply_and_key(
            f,
            bones={"Head": (0, 0, 0), **ep},
            locs={"Mouth_Corner_L": (-0.008, 0.010, 0), "Mouth_Corner_R": (0.008, 0.010, 0)},
        )

    # =========================================================================
    # ACT 2 (Frames 49-72, 1.0s): Big Cheeky Wink to Camera!
    # =========================================================================
    scene.timeline_markers.new("00_Big_Wink", frame=49)
    # 49: Quick setup before wink
    apply_and_key(
        49,
        bones={"Head": (0, 0, 0), **ear_pose((0, 4, 0), (0, 2, 0), (0, 0, 0), (0, -4, 0), (0, -2, 0), (0, 0, 0), unbend_r03=False)},
        locs={"Mouth_Corner_L": (-0.010, 0.012, 0), "Mouth_Corner_R": (0.010, 0.012, 0)},
    )
    # 54-64: Hold BIG cheeky wink (balanced squeeze: top drops down & cheek/nose rise up while keeping closed eyelid clearly visible!)
    wink_bones = {
        "Head": (-3.0, 6.5, 5.5),
        "Eyelid_Upper_L": (154, 0, 0), "Eyelid_Upper_R": (0, 0, 0),
        "Eye_L": (0, 0, -2), "Eye_R": (2, 0, -3),
        "Nose": (-5.0, 0.0, -4.5),
        **ear_pose((12, -22, 0), (10, -14, 0), (6, -8, 0),
                   (-6, -12, 0), (-4, -6, 0), (0, 0, 0), unbend_r03=False),
    }
    wink_locs = {
        "Brow_Inner_L": (0, -0.024, 0), "Brow_Mid_L": (0, -0.026, 0), "Brow_Outer_L": (0, -0.020, 0),
        "Orbital_Upper_L": (0, -0.018, 0),
        "Brow_Inner_R": (0, 0.032, 0), "Brow_Mid_R": (0, 0.042, 0), "Brow_Outer_R": (0, 0.034, 0),
        "Orbital_Lower_L": (0, 0.032, 0), "Cheek_L": (0, 0.036, 0.014),
        "Nose": (0, 0.008, 0.020),
        "Mouth_Corner_L": (-0.026, 0.040, 0.010), "Mouth_Corner_R": (0.016, 0.020, 0),
    }
    apply_and_key(54, bones=wink_bones, locs=wink_locs, shapes={"winkSqueeze_L": 0.50, "mouthWideEE": 0.28})
    apply_and_key(64, bones=wink_bones, locs=wink_locs, shapes={"winkSqueeze_L": 0.50, "mouthWideEE": 0.28})
    # 70: Pop open cleanly into expressions
    apply_and_key(
        70,
        bones={"Head": (0, 0, 0), **ear_pose((0, 6, 0), (0, 3, 0), (0, 0, 0), (0, -6, 0), (0, -3, 0), (0, 0, 0), unbend_r03=True)},
    )

    # =========================================================================
    # ACT 3 (Frames 73-360, 12.0s): 12 Varied Expressions (1.0s each: 16f hold + 8f trans)
    # =========================================================================
    ELONG_SCALES = {
        "Ear_L_01": (0.97, 1.07, 0.97), "Ear_L_02": (0.97, 1.07, 0.97), "Ear_L_03": (0.97, 1.06, 0.97),
        "Ear_R_01": (0.97, 1.07, 0.97), "Ear_R_02": (0.97, 1.07, 0.97), "Ear_R_03": (0.97, 1.06, 0.97),
    }

    EXPRESSIONS = [
        # 1. Overjoyed / Ecstatic Laugh (ears bolt upright & pointed!)
        ("01_Overjoyed",
         {"Head": (-5.0, 3.5, 4.0), "Jaw": (26.0, 0, 0),
          **ear_pose((-8, 18, 0), (-5, 9, 0), (-2, 3, 0),
                     (-8, -18, 0), (-5, -9, 0), (-2, -3, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, 0.034, 0), "Brow_Mid_L": (0, 0.042, 0), "Brow_Outer_L": (0, 0.030, 0),
          "Brow_Inner_R": (0, 0.034, 0), "Brow_Mid_R": (0, 0.042, 0), "Brow_Outer_R": (0, 0.030, 0),
          "Cheek_L": (0, 0.048, 0.020), "Cheek_R": (0, 0.048, 0.020),
          "Orbital_Lower_L": (0, 0.034, 0), "Orbital_Lower_R": (0, 0.034, 0),
          "Mouth_Corner_L": (-0.032, 0.042, 0), "Mouth_Corner_R": (0.032, 0.042, 0),
          "Lip_Upper_C": (0, 0.020, 0)},
         None,
         {"mouthWideEE": 1.0, "viseme_AA_AH": 0.45}),

        # 2. Super Mad / Furious (dramatic V-angled brows + aligned angled lids + ears pinned back!)
        ("02_Super_Mad",
         {"Head": (9.5, 0.0, -3.5), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (86, 28, 0), "Eyelid_Upper_R": (86, -28, 0),
          "Eye_L": (6, 0, 2), "Eye_R": (6, 0, 2),
          **ear_pose((-26, -24, -10), (-18, -14, -6), (-10, -8, 0),
                     (-26, 24, 10), (-18, 14, 6), (-10, 8, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, -0.058, 0), "Brow_Mid_L": (0, -0.024, 0), "Brow_Outer_L": (0, 0.026, 0),
          "Brow_Inner_R": (0, -0.058, 0), "Brow_Mid_R": (0, -0.024, 0), "Brow_Outer_R": (0, 0.026, 0),
          "Orbital_Upper_L": (0, -0.020, 0), "Orbital_Upper_R": (0, -0.020, 0),
          "Orbital_Lower_L": (0, 0.026, 0), "Orbital_Lower_R": (0, 0.026, 0),
          "Nose": (0, 0.018, 0.014),
          "Mouth_Corner_L": (0.010, -0.034, 0), "Mouth_Corner_R": (-0.010, -0.034, 0)},
         None,
         {"browAngryScowl": 1.0, "viseme_M_B_P_Press": 0.95, "mouthClose": 0.55}),

        # 3. Mind-Blown Shock (ears bolt upright & stretched tall!)
        ("03_Shocked",
         {"Head": (-8.0, -2.0, -3.0), "Jaw": (31.0, 0, 0),
          "Eye_L": (4, 0, 0), "Eye_R": (4, 0, 0),
          **ear_pose((-10, 22, 0), (-6, 10, 0), (-2, 4, 0),
                     (-10, -22, 0), (-6, -10, 0), (-2, -4, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, 0.056, 0), "Brow_Mid_L": (0, 0.060, 0), "Brow_Outer_L": (0, 0.048, 0),
          "Brow_Inner_R": (0, 0.056, 0), "Brow_Mid_R": (0, 0.060, 0), "Brow_Outer_R": (0, 0.048, 0),
          "Orbital_Upper_L": (0, 0.026, 0), "Orbital_Upper_R": (0, 0.026, 0),
          "Lip_Upper_C": (0, 0.016, 0)},
         ELONG_SCALES,
         {"viseme_OH_AW": 1.0, "mouthFunnel": 0.42}),

        # 4. Exhausted / Sleepy (both ears heavily drooped down!)
        ("04_Sleepy_Tired",
         {"Head": (10.0, -7.5, -4.0), "Jaw": (9.0, 0, 0),
          "Eyelid_Upper_L": (130, 0, 0), "Eyelid_Upper_R": (126, 0, 0),
          "Eye_L": (-7, 0, 3), "Eye_R": (-7, 0, 3),
          **ear_pose((18, -40, 0), (18, -32, 0), (16, -24, 0),
                     (18, 40, 0), (18, 32, 0), (16, 24, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, 0.014, 0), "Brow_Mid_L": (0, -0.016, 0), "Brow_Outer_L": (0, -0.028, 0),
          "Brow_Inner_R": (0, 0.014, 0), "Brow_Mid_R": (0, -0.016, 0), "Brow_Outer_R": (0, -0.028, 0),
          "Orbital_Upper_L": (0, -0.014, 0), "Orbital_Upper_R": (0, -0.014, 0),
          "Mouth_Corner_L": (0, -0.016, 0), "Mouth_Corner_R": (0, -0.016, 0)},
         None,
         {"mouthFunnel": 0.25}),

        # 5. Sly Confident Smirk (asymmetric cocky ears!)
        ("05_Sly_Smirk",
         {"Head": (-2.5, 9.0, 8.5), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (108, 0, 0), "Eyelid_Upper_R": (0, 0, 0),
          "Eye_L": (0, 0, -8), "Eye_R": (0, 0, -8),
          **ear_pose((6, -12, 0), (4, -8, 0), (0, 0, 0),
                     (-8, -14, 0), (-4, -6, 0), (0, 0, 0), unbend_r03=False)},
         {"Brow_Inner_L": (0, -0.034, 0), "Brow_Mid_L": (0, -0.026, 0), "Brow_Outer_L": (0, -0.012, 0),
          "Brow_Inner_R": (0, 0.024, 0), "Brow_Mid_R": (0, 0.048, 0), "Brow_Outer_R": (0, 0.040, 0),
          "Orbital_Upper_L": (0, -0.020, 0), "Orbital_Upper_R": (0, 0.020, 0),
          "Mouth_Corner_R": (0.028, 0.042, 0.012), "Cheek_R": (0, 0.036, 0.014),
          "Mouth_Corner_L": (0, -0.010, 0)},
         None,
         {"viseme_M_B_P_Press": 0.35}),

        # 6. Heartbroken / Pleading Puppy-Dog (sympathetic droopy ears!)
        ("06_Pleading_Sad",
         {"Head": (10.0, -9.0, -6.5), "Jaw": (5.5, 0, 0),
          "Eyelid_Upper_L": (106, -14, 0), "Eyelid_Upper_R": (106, 14, 0),
          "Eye_L": (5, 0, 4), "Eye_R": (5, 0, 4),
          **ear_pose((14, -30, 0), (14, -22, 0), (12, -16, 0),
                     (14, 30, 0), (14, 22, 0), (12, 16, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, 0.054, 0), "Brow_Mid_L": (0, 0.014, 0), "Brow_Outer_L": (0, -0.038, 0),
          "Brow_Inner_R": (0, 0.054, 0), "Brow_Mid_R": (0, 0.014, 0), "Brow_Outer_R": (0, -0.038, 0),
          "Mouth_Corner_L": (0.008, -0.034, 0), "Mouth_Corner_R": (-0.008, -0.034, 0)},
         None,
         {"mouthFunnel": 0.28, "viseme_SH_CH_R": 0.25}),

        # 7. Intense Singing Belt (squeezed shut eyes + huge mouth + straightly elongated ears!)
        ("07_Intense_Belt",
         {"Head": (-11.5, -2.5, -3.5), "Jaw": (33.0, 0, 0),
          "Eyelid_Upper_L": (158, 0, 0), "Eyelid_Upper_R": (158, 0, 0),
          **ear_pose((-10, 18, 0), (-6, 10, 0), (-2, 4, 0),
                     (-10, -18, 0), (-6, -10, 0), (-2, -4, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, -0.036, 0), "Brow_Mid_L": (0, -0.026, 0), "Brow_Outer_L": (0, -0.016, 0),
          "Brow_Inner_R": (0, -0.036, 0), "Brow_Mid_R": (0, -0.026, 0), "Brow_Outer_R": (0, -0.016, 0),
          "Orbital_Upper_L": (0, -0.024, 0), "Orbital_Upper_R": (0, -0.024, 0),
          "Orbital_Lower_L": (0, 0.034, 0), "Orbital_Lower_R": (0, 0.034, 0),
          "Cheek_L": (0, 0.042, 0.016), "Cheek_R": (0, 0.042, 0.016),
          "Lip_Upper_C": (0, 0.020, 0)},
         ELONG_SCALES,
         {"eyeSquintBelt": 1.0, "viseme_AA_AH": 1.0}),

        # 8. Cheeky Buck-Tooth Bite (one ear perked straight up, one tilted playfully!)
        ("08_Goofy_BuckTooth",
         {"Head": (3.5, 9.5, -5.5), "Jaw": (9.5, 0, 0),
          "Eye_L": (2, 0, 11), "Eye_R": (2, 0, 11),
          **ear_pose((-6, 18, 0), (-4, 10, 0), (0, 4, 0),
                     (10, 26, 0), (10, 18, 0), (8, 12, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, 0.030, 0), "Brow_Mid_L": (0, 0.026, 0), "Brow_Outer_L": (0, -0.012, 0),
          "Brow_Inner_R": (0, 0.030, 0), "Brow_Mid_R": (0, 0.026, 0), "Brow_Outer_R": (0, -0.012, 0),
          "Lip_Upper_C": (0, 0.024, 0),
          "Mouth_Corner_L": (-0.014, 0.018, 0), "Mouth_Corner_R": (0.014, 0.018, 0)},
         None,
         {"mouthF_V": 1.0}),

        # 9. Sweet Kissy Pucker / Ooh (crisp circular "o" pucker + curious perked ears!)
        ("09_Kissy_Pucker",
         {"Head": (1.5, -3.0, 2.0), "Jaw": (5.0, 0, 0),
          "Eyelid_Upper_L": (0, 0, 0), "Eyelid_Upper_R": (0, 0, 0),
          "Eye_L": (2, 0, 0), "Eye_R": (2, 0, 0),
          **ear_pose((-4, 10, 0), (-2, 5, 0), (0, 0, 0),
                     (-4, -10, 0), (-2, -5, 0), (0, 0, 0), unbend_r03=False)},
         {"Brow_Inner_L": (0, 0.026, 0), "Brow_Mid_L": (0, 0.028, 0), "Brow_Outer_L": (0, 0.012, 0),
          "Brow_Inner_R": (0, 0.026, 0), "Brow_Mid_R": (0, 0.028, 0), "Brow_Outer_R": (0, 0.012, 0),
          "Mouth_Corner_L": (0.032, 0.004, -0.018), "Mouth_Corner_R": (-0.032, 0.004, -0.018),
          "Lip_Upper_C": (0, -0.006, -0.014), "Lip_Lower_C": (0, -0.006, -0.016)},
         None,
         {"mouthFunnel": 1.0}),

        # 10. Suspicious Side-Eye (flat narrowed lids, hard glance right, skeptical split ears!)
        ("10_Suspicious",
         {"Head": (3.0, -6.5, -10.0), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (108, 6, 0), "Eyelid_Upper_R": (108, -6, 0),
          "Eye_L": (0, 0, 14), "Eye_R": (0, 0, 14),
          **ear_pose((-14, -10, 0), (-8, -6, 0), (0, 0, 0),
                     (6, -14, 0), (6, -6, 0), (0, 0, 0), unbend_r03=False)},
         {"Brow_Inner_L": (0, -0.036, 0), "Brow_Mid_L": (0, -0.024, 0), "Brow_Outer_L": (0, 0.006, 0),
          "Brow_Inner_R": (0, -0.018, 0), "Brow_Mid_R": (0, 0.014, 0), "Brow_Outer_R": (0, 0.022, 0),
          "Orbital_Lower_L": (0, 0.024, 0), "Orbital_Lower_R": (0, 0.024, 0),
          "Mouth_Corner_L": (0.012, -0.016, 0), "Mouth_Corner_R": (-0.016, -0.008, 0)},
         None,
         {"browAngryScowl": 0.45, "viseme_M_B_P_Press": 0.70, "mouthClose": 0.40}),

        # 11. Disgusted / Cringe (recoiling head, scrunched nose/lip grimace, ears pinned back!)
        ("11_Disgusted_Cringe",
         {"Head": (-6.0, -8.0, 7.5), "Jaw": (13.0, 0, 0),
          "Eyelid_Upper_L": (118, 18, 0), "Eyelid_Upper_R": (104, -14, 0),
          "Eye_L": (-4, 0, -6), "Eye_R": (-4, 0, -6),
          **ear_pose((-22, -26, -8), (-16, -18, 0), (-10, -10, 0),
                     (-22, 26, 8), (-16, 18, 0), (-10, 10, 0), unbend_r03=True)},
         {"Brow_Inner_L": (0, -0.044, 0), "Brow_Mid_L": (0, -0.028, 0), "Brow_Outer_L": (0, -0.010, 0),
          "Brow_Inner_R": (0, -0.040, 0), "Brow_Mid_R": (0, -0.020, 0), "Brow_Outer_R": (0, 0.010, 0),
          "Orbital_Lower_L": (0, 0.034, 0), "Orbital_Lower_R": (0, 0.032, 0),
          "Cheek_L": (0, 0.040, 0.014), "Cheek_R": (0, 0.040, 0.014),
          "Nose": (0, 0.018, 0.036), "Lip_Upper_C": (0, 0.028, 0),
          "Mouth_Corner_L": (-0.016, -0.024, 0), "Mouth_Corner_R": (0.016, -0.024, 0)},
         None,
         {"browAngryScowl": 0.65, "mouthWideEE": 0.55, "viseme_SH_CH_R": 0.40}),

        # 12. Pure Bliss / Content (happy closed eyes, warm gentle smile, softly relaxed V ears!)
        ("12_Pure_Bliss",
         {"Head": (-3.5, 6.0, 3.0), "Jaw": (0.0, 0, 0),
          "Eyelid_Upper_L": (158, 0, 0), "Eyelid_Upper_R": (158, 0, 0),
          **ear_pose((4, -10, 0), (4, -6, 0), (2, -4, 0),
                     (4, 10, 0), (4, 6, 0), (2, 4, 0), unbend_r03=False)},
         {"Brow_Inner_L": (0, 0.024, 0), "Brow_Mid_L": (0, 0.028, 0), "Brow_Outer_L": (0, 0.016, 0),
          "Brow_Inner_R": (0, 0.024, 0), "Brow_Mid_R": (0, 0.028, 0), "Brow_Outer_R": (0, 0.016, 0),
          "Orbital_Lower_L": (0, 0.028, 0), "Orbital_Lower_R": (0, 0.028, 0),
          "Cheek_L": (0, 0.038, 0.016), "Cheek_R": (0, 0.038, 0.016),
          "Mouth_Corner_L": (-0.024, 0.034, 0), "Mouth_Corner_R": (0.024, 0.034, 0)},
         None,
         {"mouthWideEE": 0.30}),
    ]

    for i, (name, bones, locs, scales, shapes) in enumerate(EXPRESSIONS):
        f_start = 73 + i * 24
        f_end = f_start + 15  # 16f hold + 8f transition = exact 24f (1.0s)
        scene.timeline_markers.new(name, frame=f_start)
        apply_and_key(f_start, bones=bones, locs=locs, scales=scales, shapes=shapes)
        apply_and_key(f_end, bones=bones, locs=locs, scales=scales, shapes=shapes)

    # =========================================================================
    # ACT 4 (Frames 361-408, 2.0s): Quick Hop / Pop 360-Deg Spin with Animation Easing!
    # =========================================================================
    scene.timeline_markers.new("13_Hop_Pop_360_Spin", frame=361)

    joy_locs = {
        "Brow_Inner_L": (0, 0.032, 0), "Brow_Mid_L": (0, 0.038, 0), "Brow_Outer_L": (0, 0.026, 0),
        "Brow_Inner_R": (0, 0.032, 0), "Brow_Mid_R": (0, 0.038, 0), "Brow_Outer_R": (0, 0.026, 0),
        "Cheek_L": (0, 0.044, 0.018), "Cheek_R": (0, 0.044, 0.018),
        "Orbital_Lower_L": (0, 0.028, 0), "Orbital_Lower_R": (0, 0.028, 0),
        "Mouth_Corner_L": (-0.028, 0.038, 0), "Mouth_Corner_R": (0.028, 0.038, 0),
    }

    # Note: Head bone local Y points UP (+Z world), local Z points FRONT (-Y world), local X points RIGHT (+X world)
    # Wait: let's verify Head local axes! Head has head=(0,0,-0.5) tail=(0,0,0.2) -> local Y = +Z world, so:
    # - loc.y moves UP/DOWN in world Z!
    # - rot.y spins around world Z (360-deg turntable spin)!
    # Let's check rig.data.bones['Head'].matrix_local to be 100% certain of spin/hop axis!
    hb = rig.data.bones["Head"]
    hm = hb.matrix_local.to_3x3()
    # Find which local axis aligns with world +Z
    z_col = [abs(hm[2][c]) for c in range(3)]
    up_axis = z_col.index(max(z_col))
    up_sign = 1.0 if hm[2][up_axis] >= 0 else -1.0

    def head_hop_loc(dz):
        v = [0.0, 0.0, 0.0]
        v[up_axis] = dz * up_sign
        return tuple(v)

    def head_hop_scale(horiz, vert):
        s = [horiz, horiz, horiz]
        s[up_axis] = vert
        return tuple(s)

    def head_spin_rot(pitch_deg, spin_deg, roll_deg):
        # Build exact world rotation (pitch around X, roll around Y, spin around Z) -> local Head Euler
        rw = Matrix.Rotation(deg(spin_deg), 3, "Z") @ Matrix.Rotation(deg(roll_deg), 3, "Y") @ Matrix.Rotation(deg(pitch_deg), 3, "X")
        rl = hm.inverted() @ rw @ hm
        e = rl.to_euler("XYZ")
        return (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))

    # Key every frame across the 48-frame hop/pop 360 spin with clean, grounded plush weight (zero rubbery scale squish!)
    prev_head_eul = None
    for f in range(361, 409):
        if f <= 368:
            # Subtle anticipation dip & wind-up (f361 -> f368)
            u = ease_in_out_cubic((f - 361) / 7.0)
            dz = -0.13 * u
            spin = -14.0 * u
            pitch = 8.0 * u
            jaw = 4.0 * u
            ep = ear_pose((10 * u, -16 * u, 0), (12 * u, -12 * u, 0), (8 * u, -8 * u, 0),
                          (10 * u, 16 * u, 0), (12 * u, 12 * u, 0), (8 * u, 8 * u, 0), unbend_r03=True)
        elif f <= 394:
            # Crisp Hop + Pop 360° Spin (f368 -> f394, 26f)
            u = (f - 368) / 26.0
            arc = math.sin(u * math.pi)
            dz = -0.13 * (1.0 - smoothstep(u / 0.15)) + 0.42 * (arc ** 0.88)
            # Snappy 360° spin with smooth ease_out_back overshoot (~368° then settles to 360°)
            spin = -14.0 + 374.0 * ease_out_back(u, s=1.05)
            pitch = 8.0 * (1.0 - u) - 6.0 * arc
            jaw = 22.0 * arc
            ear_lift = 16.0 * arc
            ear_trail = -14.0 * math.sin(u * math.pi)
            ep = ear_pose((-8 * arc, ear_lift, ear_trail), (-6 * arc, ear_lift * 0.6, ear_trail * 1.2), (-2, 4, ear_trail * 1.4),
                          (-8 * arc, -ear_lift, ear_trail), (-6 * arc, -ear_lift * 0.6, ear_trail * 1.2), (-2, -4, ear_trail * 1.4),
                          unbend_r03=True)
        else:
            # Grounded, plush landing cushion & ear follow-through settle (f394 -> f408, 14f)
            u = (f - 394) / 14.0
            # Gentle cushion dip peaking at f396 (-0.055m) then smoothly settling to 0.0 (no rubbery bounce!)
            cushion = -math.sin(u * math.pi) * math.exp(-3.0 * u)
            dz = 0.08 * cushion
            spin = 360.0
            pitch = -3.5 * cushion
            jaw = 8.0 * (1.0 - smoothstep(u))
            flop = 14.0 * math.sin(u * math.pi * 1.4) * math.exp(-2.8 * u)
            ep = ear_pose((flop, -flop, 0), (flop * 1.15, -flop * 0.75, 0), (flop * 0.9, -flop * 0.5, 0),
                          (flop, flop, 0), (flop * 1.15, flop * 0.75, 0), (flop * 0.9, flop * 0.5, 0),
                          unbend_r03=False)

        # Unwrap Head rotation smoothly so 360° spin never flips backwards!
        h_rot = list(head_spin_rot(pitch, spin, 0.0))
        if prev_head_eul is not None:
            for k in range(3):
                while h_rot[k] - prev_head_eul[k] > 180.0:
                    h_rot[k] -= 360.0
                while h_rot[k] - prev_head_eul[k] < -180.0:
                    h_rot[k] += 360.0
        prev_head_eul = list(h_rot)

        apply_and_key(
            f,
            bones={"Jaw": (jaw, 0, 0), **ep},
            locs={"Head": head_hop_loc(dz), **joy_locs},
            scales={"Head": (1.0, 1.0, 1.0)},
            shapes={"mouthWideEE": 0.75 * clamp(jaw / 20.0 + 0.25)},
            raw_head_rot=tuple(h_rot),
        )

    # Apply AUTO_CLAMPED Bezier handles across all curves
    if rig.animation_data:
        smooth_fcurves(rig.animation_data.action)
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        smooth_fcurves(head.data.shape_keys.animation_data.action)

    scene.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Built 408-frame (17.0s) Rig Showcase Reel -> {BLEND_PATH}")


if __name__ == "__main__":
    main()

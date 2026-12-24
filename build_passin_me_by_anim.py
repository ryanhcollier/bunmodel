"""
Updates /Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.54.blend
for the 474-frame (19.75s @ 24 fps) 90s rap-video cut of The Pharcyde - "Passin' Me By":
- Frames 1-209   (0.00-8.67s): Pure music intro — 100% CLOSED MOUTH, head-nod groove + ear bounce
- Frames 210-474 (8.71-19.75s): Crisp 11-viseme lip-sync to the exact 4 bars:
    1) "Now in my younger days, I used to sport a shag"
    2) "When I went to school, I carried lunch in my bag"
    3) "With an apple for my teacher 'cause I knew I'd get a kiss"
    4) "Always got mad when the class was dismissed"
- Dynamic 90s rap-video camera choreography: 6 punchy music-video shots with hard cuts,
  low-angle hero push-ins, 3/4 Dutch-angle orbits, tight close-ups, and an extreme close-up!
- Keeps 10,000 pink hair, purple background, static studio lights (0 keyframes),
  and synced VSE audio (clip_a-mAK3uB2_0_016_100.wav).
"""
import json
import math
import os
import bpy
from mathutils import Vector, Matrix

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.55.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.55.blend"
AUDIO_PATH = "/Users/collier/bun/_comfybun/assets/driving/clip_a-mAK3uB2_0_016_100.wav"
TRACK_JSON = "/Users/collier/.gemini/antigravity/brain/eea4d793-774d-471c-8b5e-1c8e4fb9e4e2/scratch/passin_me_by_track.json"
N_FRAMES = 474
FPS = 24.0


def deg(x):
    return math.radians(x)


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_vec(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def pulse(t, t0, t1, fade=0.25):
    if t < t0 or t > t1:
        return 0.0
    if t < t0 + fade:
        return smoothstep((t - t0) / fade)
    if t > t1 - fade:
        return smoothstep((t1 - t) / fade)
    return 1.0


def find_obj(scene, prefix):
    for o in scene.objects:
        if o.name == prefix:
            return o
    for o in scene.objects:
        if o.name.startswith(prefix):
            return o
    return None


def cam_aim_euler(loc, target, roll_deg=0.0):
    """Compute camera XYZ Euler looking at target with optional Dutch roll (deg)."""
    direction = Vector(target) - Vector(loc)
    quat = direction.to_track_quat("-Z", "Y")
    # Apply Dutch roll around camera's local Z (viewing) axis
    roll_q = Matrix.Rotation(deg(roll_deg), 3, "Z").to_quaternion()
    return (quat @ roll_q).to_euler("XYZ")


# Exact 4-bar lyric phoneme schedule starting strictly at Frame 210 (t = 8.71s -> 19.75s):
# (f0, f1, jaw, oo, ee, fv, close, tdns, oh, aa, sh, mbp, lth)
LYRIC_VISEMES = [
    # Bar 1 (f210-276): "Now in my younger days, I used to sport a shag"
    (210, 217, 24.0, 0.25, 0.00, 0.00, 0.00, 0.20, 0.70, 0.85, 0.00, 0.00, 0.00),  # Now
    (217, 222, 11.0, 0.00, 0.50, 0.00, 0.00, 0.70, 0.00, 0.00, 0.00, 0.00, 0.00),  # in
    (222, 225,  0.0, 0.00, 0.00, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00),  # m-
    (225, 230, 20.0, 0.00, 0.20, 0.00, 0.00, 0.00, 0.20, 0.80, 0.00, 0.00, 0.00),  # -y
    (230, 236, 17.0, 0.15, 0.15, 0.00, 0.00, 0.30, 0.35, 0.55, 0.45, 0.00, 0.00),  # younger
    (236, 242, 19.0, 0.00, 0.65, 0.00, 0.00, 0.55, 0.00, 0.45, 0.00, 0.00, 0.00),  # days
    (242, 246,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00),  # breath
    (246, 251, 20.0, 0.00, 0.25, 0.00, 0.00, 0.00, 0.20, 0.80, 0.00, 0.00, 0.00),  # I
    (251, 257, 10.0, 0.85, 0.00, 0.00, 0.00, 0.45, 0.20, 0.00, 0.25, 0.00, 0.00),  # used
    (257, 262,  8.5, 0.90, 0.00, 0.00, 0.00, 0.60, 0.15, 0.00, 0.00, 0.00, 0.00),  # to
    (262, 268, 18.0, 0.20, 0.00, 0.00, 0.00, 0.35, 0.85, 0.20, 0.30, 0.40, 0.00),  # sport
    (268, 271, 12.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.25, 0.55, 0.00, 0.00, 0.00),  # a
    (271, 277, 23.0, 0.00, 0.40, 0.00, 0.00, 0.00, 0.00, 0.85, 0.90, 0.00, 0.00),  # shag

    # Bar 2 (f277-342): "When I went to school, I carried lunch in my bag"
    (277, 282, 12.0, 0.65, 0.25, 0.00, 0.00, 0.45, 0.00, 0.00, 0.00, 0.00, 0.00),  # When
    (282, 287, 18.0, 0.00, 0.25, 0.00, 0.00, 0.00, 0.20, 0.75, 0.00, 0.00, 0.00),  # I
    (287, 293, 14.0, 0.55, 0.30, 0.00, 0.00, 0.70, 0.00, 0.00, 0.00, 0.00, 0.00),  # went
    (293, 299,  8.5, 0.90, 0.00, 0.00, 0.00, 0.55, 0.15, 0.00, 0.00, 0.00, 0.00),  # to
    (299, 312, 11.0, 0.95, 0.00, 0.00, 0.00, 0.40, 0.25, 0.00, 0.00, 0.00, 0.50),  # schooool
    (312, 319,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00),  # breath
    (319, 323, 18.0, 0.00, 0.25, 0.00, 0.00, 0.00, 0.20, 0.75, 0.00, 0.00, 0.00),  # I
    (323, 329, 19.0, 0.00, 0.55, 0.00, 0.00, 0.35, 0.00, 0.65, 0.35, 0.00, 0.00),  # carried
    (329, 334, 16.0, 0.00, 0.00, 0.00, 0.00, 0.25, 0.35, 0.50, 0.90, 0.00, 0.75),  # lunch
    (334, 337, 10.0, 0.00, 0.45, 0.00, 0.00, 0.65, 0.00, 0.00, 0.00, 0.00, 0.00),  # in
    (337, 340,  0.0, 0.00, 0.00, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00),  # my (b/m)
    (340, 346, 25.0, 0.00, 0.35, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00, 0.40, 0.00),  # baaag

    # Bar 3 (f346-402): "With an apple for my teacher 'cause I knew I'd get a kiss"
    (346, 351, 11.0, 0.55, 0.35, 0.00, 0.00, 0.20, 0.00, 0.00, 0.00, 0.00, 0.85),  # With an
    (351, 357, 21.0, 0.00, 0.30, 0.00, 0.25, 0.00, 0.00, 0.85, 0.00, 0.70, 0.40),  # apple
    (357, 361, 12.0, 0.15, 0.00, 0.90, 0.00, 0.00, 0.55, 0.00, 0.25, 0.00, 0.00),  # for
    (361, 364,  0.0, 0.00, 0.00, 0.00, 0.50, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00),  # my
    (364, 371, 17.0, 0.00, 0.85, 0.00, 0.00, 0.60, 0.00, 0.15, 0.85, 0.00, 0.00),  # teacher
    (371, 375, 13.0, 0.00, 0.15, 0.00, 0.00, 0.55, 0.30, 0.45, 0.00, 0.00, 0.00),  # 'cause
    (375, 379, 17.0, 0.00, 0.25, 0.00, 0.00, 0.00, 0.15, 0.70, 0.00, 0.00, 0.00),  # I
    (379, 385,  9.5, 0.92, 0.00, 0.00, 0.00, 0.45, 0.15, 0.00, 0.00, 0.00, 0.00),  # knew
    (385, 390, 18.0, 0.00, 0.35, 0.00, 0.00, 0.45, 0.00, 0.65, 0.00, 0.00, 0.00),  # I'd get
    (390, 393, 12.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.20, 0.50, 0.00, 0.00, 0.00),  # a
    (393, 401, 14.0, 0.00, 0.80, 0.00, 0.00, 0.90, 0.00, 0.00, 0.00, 0.00, 0.00),  # kissss
    (401, 404,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00),  # breath

    # Bar 4 (f404-474): "Always got mad when the class was dismissed"
    (404, 413, 22.0, 0.15, 0.45, 0.00, 0.00, 0.35, 0.85, 0.35, 0.00, 0.00, 0.55),  # Always
    (413, 421, 21.0, 0.10, 0.00, 0.00, 0.00, 0.45, 0.85, 0.45, 0.00, 0.00, 0.00),  # got
    (421, 424,  0.0, 0.00, 0.00, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00),  # m-
    (424, 437, 26.0, 0.00, 0.35, 0.00, 0.00, 0.35, 0.00, 0.95, 0.00, 0.00, 0.00),  # -aaaad
    (437, 444,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00),  # pause
    (444, 450, 12.0, 0.55, 0.25, 0.00, 0.00, 0.45, 0.00, 0.00, 0.00, 0.00, 0.00),  # when
    (450, 454, 10.0, 0.00, 0.15, 0.00, 0.00, 0.25, 0.00, 0.00, 0.00, 0.00, 0.85),  # the
    (454, 461, 23.0, 0.00, 0.35, 0.00, 0.00, 0.55, 0.00, 0.85, 0.00, 0.00, 0.50),  # class
    (461, 465, 13.0, 0.50, 0.00, 0.00, 0.00, 0.45, 0.35, 0.25, 0.00, 0.00, 0.00),  # was
    (465, 474, 15.0, 0.00, 0.78, 0.00, 0.25, 0.92, 0.00, 0.00, 0.00, 0.55, 0.00),  # dismissed
]


def sample_lyric_viseme(f):
    if f < 210:
        return [0.0] * 11
    blend_f = 2.0
    for i, seg in enumerate(LYRIC_VISEMES):
        f0, f1 = seg[0], seg[1]
        if f0 <= f <= f1:
            vals = list(seg[2:])
            if i > 0 and (f - f0) < blend_f:
                prev_vals = list(LYRIC_VISEMES[i - 1][2:])
                w = smoothstep((f - f0) / blend_f)
                vals = [p * (1.0 - w) + c * w for p, c in zip(prev_vals, vals)]
            elif i + 1 < len(LYRIC_VISEMES) and (f1 - f) < blend_f:
                next_vals = list(LYRIC_VISEMES[i + 1][2:])
                w = smoothstep((f1 - f) / blend_f)
                vals = [n * (1.0 - w) + c * w for n, c in zip(next_vals, vals)]
            return vals
    return [0.0] * 11


# 6 Dynamic 90s Rap-Video Camera Shots (hard cuts between shots, smooth dolly/orbit inside each shot!)
# (f0, f1, loc0, loc1, targ0, targ1, roll0, roll1, lens0, lens1)
CAMERA_SHOTS = [
    # Shot 1 (f1-105): Low-Angle Hero Intro Push-In (classic 90s Hype Williams intro)
    (1, 105,
     (0.0, -7.8, -1.25), (0.0, -6.2, -0.55),
     (0.0, -0.20, -0.15), (0.0, -0.20, -0.20),
     -4.0, 2.0, 42.0, 48.0),

    # Shot 2 (f106-209): Edgy Dutch-Angle Right 3/4 Orbit building into the verse drop!
    (106, 209,
     (2.6, -5.0, -0.75), (1.3, -4.3, -0.25),
     (0.0, -0.25, -0.22), (0.0, -0.25, -0.22),
     -8.5, -5.0, 50.0, 54.0),

    # Shot 3 (f210-276): Punchy Close-Up Push-In on Bar 1 ("Now in my younger days...")
    (210, 276,
     (-0.85, -4.15, -0.18), (-0.30, -3.55, -0.12),
     (0.0, -0.25, -0.24), (0.0, -0.25, -0.26),
     4.5, 2.0, 54.0, 58.0),

    # Shot 4 (f277-342): Low-Angle Left-to-Center Sweep on Bar 2 ("When I went to school...")
    (277, 342,
     (-2.45, -4.55, -1.15), (1.15, -4.65, -0.85),
     (0.0, -0.20, -0.18), (0.0, -0.20, -0.18),
     9.0, -4.5, 44.0, 46.0),

    # Shot 5 (f343-404): Intimate Extreme Close-Up (ECU) on Bar 3 ("apple for my teacher / get a kiss")
    (343, 404,
     (0.45, -3.20, -0.22), (-0.25, -3.05, -0.28),
     (0.0, -0.30, -0.32), (0.0, -0.30, -0.34),
     -3.5, 3.0, 62.0, 65.0),

    # Shot 6 (f405-474): Bold Confrontational Low-Angle Dutch Push-Out on Bar 4 ("Always got mad...")
    (405, 474,
     (0.0, -3.55, -1.15), (0.35, -5.40, -0.75),
     (0.0, -0.22, -0.20), (0.0, -0.22, -0.20),
     -10.0, -6.0, 42.0, 46.0),
]


def main():
    with open(TRACK_JSON, "r") as f:
        track = json.load(f)
    frames = track["frames"][:N_FRAMES]

    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    scene = bpy.data.scenes[0]
    scene.name = "passin_me_by"
    for w in bpy.context.window_manager.windows:
        w.scene = scene

    rig = find_obj(scene, "Bunbun_Rig")
    head = find_obj(scene, "Bunbun_Head")
    cam = find_obj(scene, "Bunbun_9x16_Camera")
    sks = head.data.shape_keys.key_blocks

    # Clear rig & shape-key actions (preserve upperMuzzleScrunch Driver!)
    if rig.animation_data:
        rig.animation_data.action = None
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data.action = None
    if cam:
        if cam.animation_data:
            cam.animation_data_clear()
        if cam.data.animation_data:
            cam.data.animation_data_clear()
        cam.parent = None
        cam.matrix_parent_inverse.identity()
        scene.camera = cam

    # Keep all 3 lights static (0 keyframes)
    for o in scene.objects:
        if o.type == "LIGHT":
            if o.animation_data:
                o.animation_data_clear()
            if o.data.animation_data:
                o.data.animation_data_clear()

    scene.render.fps = int(FPS)
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = N_FRAMES

    # Embed Passin' Me By audio in Sequencer
    if os.path.exists(AUDIO_PATH):
        if not scene.sequence_editor:
            scene.sequence_editor_create()
        seq_coll = scene.sequence_editor.strips if hasattr(scene.sequence_editor, "strips") else scene.sequence_editor.sequences
        for sq in list(seq_coll):
            if sq.type == "SOUND":
                seq_coll.remove(sq)
        seq_coll.new_sound("Passin_Me_By_016_100", AUDIO_PATH, channel=1, frame_start=1)
        scene.sync_mode = "AUDIO_SYNC"
        scene.use_audio_scrub = True

    # Timeline markers for intro, camera cuts, and all 4 bars
    scene.timeline_markers.clear()
    for mf, mname in [
        (1,   "Intro_LowHero"),
        (106, "Intro_DutchOrbit"),
        (210, "Bar1_Younger_Days"),
        (277, "Bar2_Went_To_School"),
        (343, "Bar3_Apple_Get_A_Kiss"),
        (405, "Bar4_Always_Got_Mad"),
    ]:
        scene.timeline_markers.new(mname, frame=mf)

    ear_r_03_rest = (deg(58.0), deg(-10.0), deg(-62.0))
    pbs = rig.pose.bones
    for pb in pbs:
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
        pb.rotation_euler = ear_r_03_rest if pb.name == "Ear_R_03" else (0.0, 0.0, 0.0)
    for kb in sks:
        if kb.name not in ("Basis", "upperMuzzleScrunch"):
            kb.value = 0.0

    blinks = [2.2, 5.8, 8.3, 12.6, 16.5]
    prev_pitch = prev_yaw = prev_roll = 0.0
    ear_lag_x = ear_lag_y = ear_lag_z = 0.0

    # Keyframe dynamic rap-video camera shots
    for (f0, f1, loc0, loc1, targ0, targ1, r0, r1, lens0, lens1) in CAMERA_SHOTS:
        n_span = max(1, f1 - f0)
        for f in range(f0, f1 + 1):
            u = smoothstep((f - f0) / float(n_span))
            loc = lerp_vec(loc0, loc1, u)
            targ = lerp_vec(targ0, targ1, u)
            roll = lerp(r0, r1, u)
            lens = lerp(lens0, lens1, u)

            cam.location = loc
            cam.rotation_euler = cam_aim_euler(loc, targ, roll_deg=roll)
            cam.data.lens = lens
            cam.keyframe_insert(data_path="location", frame=f)
            cam.keyframe_insert(data_path="rotation_euler", frame=f)
            cam.data.keyframe_insert(data_path="lens", frame=f)

    # Set CONSTANT interpolation at the last frame of each shot before a hard cut so cuts are 1-frame crisp!
    cut_end_frames = {s[1] for s in CAMERA_SHOTS[:-1]}
    def crisp_cam_cuts(action):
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
                if int(round(kp.co.x)) in cut_end_frames:
                    kp.interpolation = "CONSTANT"
                else:
                    kp.interpolation = "LINEAR"
            fc.update()

    if cam and cam.animation_data:
        crisp_cam_cuts(cam.animation_data.action)
    if cam and cam.data.animation_data:
        crisp_cam_cuts(cam.data.animation_data.action)

    # Keyframe Bunbun's 474-frame performance (strictly closed mouth f1-209, 4-bar lip-sync f210-474)
    for idx in range(N_FRAMES):
        f = idx + 1
        t = idx / FPS
        kick = frames[idx]["kick"]
        speech_env = frames[idx]["speech"]

        # Emotional story pulses timed to the exact 4 bars
        w_intro = 1.0 if f < 210 else 0.0
        w_kiss  = pulse(t, 15.2, 16.9, 0.25)   # Bar 3: "'cause I knew I'd get a kiss"
        w_mad   = pulse(t, 16.95, 18.25, 0.20) # Bar 4: punchy flash on "Always got mad" (f408-439), then relaxes!

        # 1. Mouth & 11-viseme lip-sync (STRICTLY ZERO before frame 210!)
        if f < 210:
            jaw = oo = ee = fv = m_close = tdns = oh = aa = sh = mbp = lth = 0.0
            lip_up = cx = cy = 0.0
        else:
            jaw, oo, ee, fv, m_close, tdns, oh, aa, sh, mbp, lth = sample_lyric_viseme(f)
            # Modulate gently with real-time vocal envelope so breaths stay crisp
            mod = 0.72 + 0.38 * clamp(speech_env * 1.25)
            jaw = min(28.0, jaw * mod)
            if jaw < 1.2:
                jaw = 0.0
            lip_up = 0.015 * clamp(jaw / 24.0) + 0.008 * ee
            cx = 0.018 * ee - 0.016 * oo + 0.018 * w_kiss
            cy = 0.014 * ee + 0.024 * w_kiss - 0.020 * w_mad

        pbs["Jaw"].rotation_euler = (deg(jaw), 0.0, 0.0)
        pbs["Jaw"].keyframe_insert(data_path="rotation_euler", frame=f)

        pbs["Lip_Upper_C"].location = (0.0, lip_up, 0.0)
        pbs["Mouth_Corner_L"].location = (-cx, cy * (1.0 - 0.35 * w_kiss), 0.0)
        pbs["Mouth_Corner_R"].location = (cx + 0.014 * w_kiss, cy + 0.016 * w_kiss, 0.0)
        pbs["Cheek_L"].location = (0.0, max(0.0, 0.018 * ee + 0.014 * w_mad), 0.010 * ee)
        pbs["Cheek_R"].location = (0.0, max(0.0, 0.018 * ee + 0.032 * w_kiss + 0.014 * w_mad), 0.010 * ee)
        pbs["Nose"].location = (0.0, 0.006 * (1.0 - w_intro), 0.014 * w_mad)
        for bname in ("Lip_Upper_C", "Mouth_Corner_L", "Mouth_Corner_R", "Cheek_L", "Cheek_R", "Nose"):
            pbs[bname].keyframe_insert(data_path="location", frame=f)

        for kname, val in (
            ("mouthFunnel", oo),
            ("mouthWideEE", ee),
            ("mouthF_V", fv),
            ("mouthClose", m_close),
            ("viseme_T_D_N_S", tdns),
            ("viseme_OH_AW", oh),
            ("viseme_AA_AH", aa),
            ("viseme_SH_CH_R", sh),
            ("viseme_M_B_P_Press", mbp),
            ("viseme_L_TH_Tip", lth),
            ("browAngryScowl", 0.85 * w_mad),
            ("winkSqueeze_L", 0.0),
            ("eyeSquintBelt", 0.0),
        ):
            if kname in sks:
                sks[kname].value = clamp(val)
                sks[kname].keyframe_insert(data_path="value", frame=f)

        # 2. Boom-bap head-nod groove + rap swagger
        beat_nod = 7.5 * kick + 2.5 * math.sin(2.0 * math.pi * 1.49 * t)
        story_yaw = 9.0 * math.sin(2.0 * math.pi * 0.17 * t + 0.4) + 7.5 * w_kiss - 4.0 * w_mad
        story_roll = 6.0 * math.sin(2.0 * math.pi * 0.22 * t - 0.5) + 4.5 * w_kiss
        pitch = 1.5 + beat_nod + 6.5 * w_mad

        pbs["Head"].rotation_euler = (deg(pitch), deg(-story_roll), deg(-story_yaw))
        pbs["Head"].keyframe_insert(data_path="rotation_euler", frame=f)

        # 3. Dynamic 3-tier floppy ear bounce following the boom-bap groove
        dpitch = pitch - prev_pitch
        dyaw = story_yaw - prev_yaw
        droll = story_roll - prev_roll
        prev_pitch, prev_yaw, prev_roll = pitch, story_yaw, story_roll

        ear_lag_x = 0.76 * ear_lag_x + 0.24 * (-dpitch * 2.6)
        ear_lag_y = 0.76 * ear_lag_y + 0.24 * (-dyaw * 1.8)
        ear_lag_z = 0.76 * ear_lag_z + 0.24 * (droll * 1.6)

        for side in ("L", "R"):
            pbs[f"Ear_{side}_01"].rotation_euler = (deg(3.0 + ear_lag_x * 0.9), deg(ear_lag_y * 0.7), deg(ear_lag_z * 0.6))
            pbs[f"Ear_{side}_02"].rotation_euler = (deg(2.5 + ear_lag_x * 1.2), deg(ear_lag_y * 0.9), deg(ear_lag_z * 0.8))
            pbs[f"Ear_{side}_01"].keyframe_insert(data_path="rotation_euler", frame=f)
            pbs[f"Ear_{side}_02"].keyframe_insert(data_path="rotation_euler", frame=f)

        pbs["Ear_L_03"].rotation_euler = (deg(ear_lag_x * 1.4), deg(ear_lag_y * 1.1), deg(ear_lag_z * 1.0))
        pbs["Ear_R_03"].rotation_euler = (
            ear_r_03_rest[0] + deg(ear_lag_x * 1.3),
            ear_r_03_rest[1] + deg(ear_lag_y * 1.0),
            ear_r_03_rest[2] + deg(ear_lag_z * 0.9),
        )
        pbs["Ear_L_03"].keyframe_insert(data_path="rotation_euler", frame=f)
        pbs["Ear_R_03"].keyframe_insert(data_path="rotation_euler", frame=f)

        # 4. Smooth eyelids + quick 4-frame blinks + angled mad lids on Bar 4
        blink_lid = 0.0
        for bt in blinks:
            dt = t - bt
            if -0.065 <= dt < 0.0:
                blink_lid = max(blink_lid, 156.0 * smoothstep((dt + 0.065) / 0.065))
            elif 0.0 <= dt <= 0.095:
                blink_lid = max(blink_lid, 156.0 * smoothstep(1.0 - dt / 0.095))

        lid_l = max(blink_lid, 86.0 * w_mad, 92.0 * w_kiss)
        lid_r = max(blink_lid, 86.0 * w_mad)
        roll_l = 26.0 * w_mad
        roll_r = -26.0 * w_mad

        pbs["Eyelid_Upper_L"].rotation_euler = (deg(lid_l), deg(roll_l), 0.0)
        pbs["Eyelid_Upper_R"].rotation_euler = (deg(lid_r), deg(roll_r), 0.0)
        pbs["Eyelid_Upper_L"].keyframe_insert(data_path="rotation_euler", frame=f)
        pbs["Eyelid_Upper_R"].keyframe_insert(data_path="rotation_euler", frame=f)

        # 5. Expressive gaze & brows
        gaze_ud = -1.5 + 5.0 * w_mad
        gaze_lr = -story_yaw * 0.45 - 6.0 * w_kiss
        for bname in ("Eye_L", "Eye_R"):
            pbs[bname].rotation_euler = (deg(gaze_ud), 0.0, deg(gaze_lr))
            pbs[bname].keyframe_insert(data_path="rotation_euler", frame=f)

        b_groove = 0.014 * kick + (0.016 * clamp(jaw / 22.0) if f >= 210 else 0.0)
        pbs["Brow_Inner_L"].location = (0.0, b_groove - 0.052 * w_mad - 0.022 * w_kiss, 0.0)
        pbs["Brow_Mid_L"].location   = (0.0, b_groove - 0.024 * w_mad - 0.016 * w_kiss, 0.0)
        pbs["Brow_Outer_L"].location = (0.0, 0.022 * w_mad, 0.0)
        pbs["Brow_Inner_R"].location = (0.0, b_groove - 0.052 * w_mad + 0.024 * w_kiss, 0.0)
        pbs["Brow_Mid_R"].location   = (0.0, b_groove - 0.024 * w_mad + 0.040 * w_kiss, 0.0)
        pbs["Brow_Outer_R"].location = (0.0, 0.022 * w_mad + 0.032 * w_kiss, 0.0)
        pbs["Orbital_Upper_L"].location = (0.0, -0.018 * w_mad - 0.014 * w_kiss, 0.0)
        pbs["Orbital_Upper_R"].location = (0.0, -0.018 * w_mad + 0.014 * w_kiss, 0.0)
        pbs["Orbital_Lower_L"].location = (0.0, 0.014 * ee + 0.022 * w_mad, 0.0)
        pbs["Orbital_Lower_R"].location = (0.0, 0.014 * ee + 0.022 * w_mad, 0.0)
        for bname in ("Brow_Inner_L", "Brow_Mid_L", "Brow_Outer_L",
                      "Brow_Inner_R", "Brow_Mid_R", "Brow_Outer_R",
                      "Orbital_Upper_L", "Orbital_Upper_R", "Orbital_Lower_L", "Orbital_Lower_R"):
            pbs[bname].keyframe_insert(data_path="location", frame=f)

    scene.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Built {N_FRAMES}-frame Passin' Me By rap-video cut (closed until f210 + 6 dynamic camera shots) -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

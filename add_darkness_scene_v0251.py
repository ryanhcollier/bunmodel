"""
Duplicates the current 10-expression Scene inside bunbun_darkness_v0.2.50.blend into a new
Full Copy scene named `darkness`, builds the complete 21-second (504 frames @ 24 fps)
lip-sync + emotional ballad 3-point lighting animation for the Darkness song
("Is the darkness ours to take? / Bathed in lightness, bathed in heat") using the latest
v0.2.50 rig & model (uniform white teeth, rebuilt circular mouthFunnel, browAngryScowl,
straight-back palate, relaxed wide curved jawbone), and saves bunbun_darkness_v0.2.51.blend.
"""
import math
import os
import bpy
from mathutils import Vector, Matrix

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.50.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.51.blend"
AUDIO_PATH = "/Users/collier/bun/_comfybun/assets/driving/clip_C8RllKVvfR4_100_121.wav"
FPS = 24.0
N_FRAMES = 504  # 21.0 seconds @ 24 fps
AIM_TARGET = Vector((0.0, -0.20, -0.20))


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


def aim_euler_continuous(loc, prev_euler=None):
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


# Extended 11-viseme syllable timeline:
# (t0, t1, jaw_deg, funnel, wide_ee, fv, m_close, tdns, oh_aw, aa_ah, sh_r, mbp, l_th, lip_up, cx, cy)
VISEMES = [
    # Solo piano intro (0.00 - 3.34s)
    (0.00, 3.34,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),

    # Phrase 1: "Is the darkness" (3.34 - 6.22s)
    (3.34, 3.80, 14.0, 0.00, 0.45, 0.00, 0.00, 0.45, 0.00, 0.00, 0.00, 0.00, 0.00, 0.007,  0.010,  0.005),  # Is
    (3.80, 4.16, 11.0, 0.00, 0.15, 0.00, 0.00, 0.30, 0.00, 0.00, 0.00, 0.00, 0.85, 0.006,  0.004,  0.002),  # the
    (4.16, 4.30,  4.0, 0.00, 0.00, 0.00, 0.15, 0.85, 0.00, 0.00, 0.00, 0.00, 0.00, 0.002,  0.002,  0.000),  # d-
    (4.30, 5.18, 28.0, 0.08, 0.00, 0.00, 0.00, 0.00, 0.45, 0.90, 0.15, 0.00, 0.00, 0.016,  0.006,  0.008),  # -aaaark-
    (5.18, 5.34,  6.0, 0.00, 0.10, 0.00, 0.00, 0.85, 0.00, 0.00, 0.00, 0.00, 0.00, 0.004,  0.006,  0.002),  # -n-
    (5.34, 5.96, 14.0, 0.00, 0.48, 0.00, 0.00, 0.65, 0.00, 0.00, 0.00, 0.00, 0.00, 0.007,  0.012,  0.005),  # -ess
    (5.96, 6.24,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),  # close

    # Piano pause (6.24 - 7.78s)
    (6.24, 7.78,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),

    # Phrase 2: "ours to take?" (7.78 - 10.22s)
    (7.78, 8.34, 26.0, 0.15, 0.00, 0.00, 0.00, 0.00, 0.85, 0.55, 0.00, 0.00, 0.00, 0.014,  0.002,  0.006),  # ou-
    (8.34, 8.70, 17.0, 0.45, 0.00, 0.00, 0.00, 0.25, 0.35, 0.00, 0.80, 0.00, 0.00, 0.008, -0.006,  0.002),  # -rs
    (8.70, 8.95,  8.5, 0.90, 0.00, 0.00, 0.00, 0.35, 0.15, 0.00, 0.15, 0.00, 0.00, 0.003, -0.014,  0.000),  # to (crisp circular oo!)
    # Frame 217 = 9.00s: crisp intentional closure starting the "t" in "to take"!
    (8.95, 9.16,  2.5, 0.00, 0.00, 0.00, 0.35, 0.95, 0.00, 0.00, 0.00, 0.00, 0.00, 0.002,  0.004,  0.000),  # t- (f216-f220)
    (9.16, 9.94, 28.0, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.80, 0.00, 0.00, 0.00, 0.016,  0.016,  0.010),  # -aaaake?
    (9.94, 10.22, 0.0, 0.00, 0.00, 0.00, 0.00, 0.20, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),  # close

    # Piano interlude (10.22 - 12.38s)
    (10.22, 12.38, 0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),

    # Phrase 3: "Bathed in lightness" (12.38 - 15.52s)
    (12.38, 12.56, 0.0, 0.00, 0.00, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00, 0.000, -0.002, -0.002),  # B-
    (12.56, 13.18, 26.0, 0.00, 0.48, 0.00, 0.00, 0.00, 0.00, 0.85, 0.00, 0.00, 0.00, 0.015,  0.014,  0.009),  # -aaath-
    (13.18, 13.38,  8.0, 0.00, 0.20, 0.00, 0.00, 0.45, 0.00, 0.00, 0.00, 0.00, 0.90, 0.006,  0.006,  0.002),  # -thed
    (13.38, 13.68, 13.0, 0.00, 0.45, 0.00, 0.00, 0.65, 0.00, 0.00, 0.00, 0.00, 0.00, 0.007,  0.010,  0.004),  # in
    (13.68, 13.84,  7.0, 0.00, 0.15, 0.00, 0.00, 0.30, 0.00, 0.00, 0.00, 0.00, 0.90, 0.005,  0.004,  0.002),  # l-
    (13.84, 14.52, 29.0, 0.05, 0.25, 0.00, 0.00, 0.00, 0.20, 0.95, 0.00, 0.00, 0.00, 0.017,  0.010,  0.008),  # -iiiight-
    (14.52, 14.70,  4.0, 0.00, 0.00, 0.00, 0.20, 0.90, 0.00, 0.00, 0.00, 0.00, 0.00, 0.002,  0.004,  0.000),  # -t/n-
    (14.70, 15.30, 15.0, 0.00, 0.48, 0.00, 0.00, 0.65, 0.00, 0.00, 0.00, 0.00, 0.00, 0.007,  0.012,  0.005),  # -ess
    (15.30, 15.56,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),  # close

    # Short piano breath (15.56 - 16.50s)
    (15.56, 16.50,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),

    # Phrase 4: "bathed in heat" (16.50 - 19.76s)
    (16.50, 16.66,  0.0, 0.00, 0.00, 0.00, 0.55, 0.00, 0.00, 0.00, 0.00, 0.95, 0.00, 0.000, -0.002, -0.002),  # b-
    (16.66, 17.56, 25.0, 0.00, 0.48, 0.00, 0.00, 0.00, 0.00, 0.80, 0.00, 0.00, 0.00, 0.014,  0.014,  0.008),  # -aaath-
    (17.56, 17.78,  8.0, 0.00, 0.20, 0.00, 0.00, 0.45, 0.00, 0.00, 0.00, 0.00, 0.90, 0.006,  0.006,  0.002),  # -thed
    (17.78, 18.22, 13.0, 0.00, 0.45, 0.00, 0.00, 0.65, 0.00, 0.00, 0.00, 0.00, 0.00, 0.007,  0.010,  0.004),  # in
    (18.22, 19.38, 23.0, 0.00, 0.92, 0.00, 0.00, 0.00, 0.00, 0.25, 0.00, 0.00, 0.00, 0.015,  0.022,  0.014),  # heeeeea-
    (19.38, 19.56,  4.0, 0.00, 0.15, 0.00, 0.20, 0.90, 0.00, 0.00, 0.00, 0.00, 0.00, 0.002,  0.004,  0.000),  # -t
    (19.56, 19.84,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),  # close

    # Final piano ring-out (19.84 - 21.05s)
    (19.84, 21.05,  0.0, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.000,  0.000,  0.000),
]


def sample_viseme_raw(t):
    blend_win = 0.085
    for i, seg in enumerate(VISEMES):
        t0, t1 = seg[0], seg[1]
        if t0 <= t <= t1:
            vals = list(seg[2:])
            if i > 0 and (t - t0) < blend_win:
                prev_vals = list(VISEMES[i - 1][2:])
                w = smoothstep((t - t0) / blend_win)
                vals = [p * (1.0 - w) + c * w for p, c in zip(prev_vals, vals)]
            elif i + 1 < len(VISEMES) and (t1 - t) < blend_win:
                next_vals = list(VISEMES[i + 1][2:])
                w = smoothstep((t1 - t) / blend_win)
                vals = [n * (1.0 - w) + c * w for n, c in zip(next_vals, vals)]
            return vals
    return [0.0] * 14


def smooth_series(series, radius=2):
    n = len(series)
    if radius <= 0 or n < 3:
        return series
    weights = [math.exp(-0.5 * (k / (radius * 0.65)) ** 2) for k in range(-radius, radius + 1)]
    wsum = sum(weights)
    weights = [w / wsum for w in weights]
    out = []
    for i in range(n):
        acc = [0.0] * len(series[0])
        for k, w in zip(range(-radius, radius + 1), weights):
            j = max(0, min(n - 1, i + k))
            for d in range(len(acc)):
                acc[d] += series[j][d] * w
        out.append(acc)
    return out


def find_obj_in_scene(scene, prefix):
    # Prefer exact match, then prefix match
    for o in scene.objects:
        if o.name == prefix:
            return o
    for o in scene.objects:
        if o.name.startswith(prefix):
            return o
    return None


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)

    # Remove existing 'darkness' scene if re-running
    if "darkness" in bpy.data.scenes:
        bpy.data.scenes.remove(bpy.data.scenes["darkness"])

    # Make sure 'Scene' is active before duplicating
    orig_scene = bpy.data.scenes[0]
    bpy.context.window.scene = orig_scene

    # Duplicate as FULL_COPY so Scene (10 expressions) stays 100% intact
    bpy.ops.scene.new(type="FULL_COPY")
    scene = bpy.context.scene
    scene.name = "darkness"

    rig = find_obj_in_scene(scene, "Bunbun_Rig")
    head = find_obj_in_scene(scene, "Bunbun_Head")
    cam = find_obj_in_scene(scene, "Bunbun_9x16_Camera")
    key_l = find_obj_in_scene(scene, "Key_Softbox_UL")
    fill_l = find_obj_in_scene(scene, "Fill_Softbox_R")
    rim_l = find_obj_in_scene(scene, "Rim_Backlight")

    sks = head.data.shape_keys.key_blocks

    # Clear inherited 10-expression animation data on darkness scene objects
    if rig.animation_data:
        rig.animation_data_clear()
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data_clear()
    for lo in (key_l, fill_l, rim_l):
        if lo:
            if lo.animation_data:
                lo.animation_data_clear()
            if lo.data.animation_data:
                lo.data.animation_data_clear()
    scene.timeline_markers.clear()

    # Configure timeline & straight-on camera
    scene.render.fps = int(FPS)
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = N_FRAMES

    if cam:
        if cam.animation_data:
            cam.animation_data_clear()
        cam.parent = None
        cam.matrix_parent_inverse.identity()
        cam.location = (0.0, -7.2, 0.0)
        cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        scene.camera = cam

    # Embed Darkness song audio in Sequencer
    if os.path.exists(AUDIO_PATH):
        if not scene.sequence_editor:
            scene.sequence_editor_create()
        seq_coll = scene.sequence_editor.strips if hasattr(scene.sequence_editor, "strips") else scene.sequence_editor.sequences
        for sq in list(seq_coll):
            if sq.type == "SOUND":
                seq_coll.remove(sq)
        seq_coll.new_sound("Darkness_100_121", AUDIO_PATH, channel=1, frame_start=1)
        scene.sync_mode = "AUDIO_SYNC"
        scene.use_audio_scrub = True

    # Add readable lyric markers
    for mframe, mname in [
        (1, "Piano_Intro"),
        (81, "Is_the_darkness"),
        (187, "ours_to_take"),
        (217, "T_take"),
        (298, "Bathed_in_lightness"),
        (397, "bathed_in_heat"),
        (477, "Piano_Outro"),
    ]:
        scene.timeline_markers.new(mname, frame=mframe)

    ear_r_03_rest = (deg(58.0), deg(-10.0), deg(-62.0))
    pbs = rig.pose.bones
    for pb in pbs:
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
        pb.rotation_euler = ear_r_03_rest if pb.name == "Ear_R_03" else (0.0, 0.0, 0.0)
    for kb in sks:
        if kb.name != "Basis":
            kb.value = 0.0

    # Pre-sample and gently smooth visemes
    raw_vis = [sample_viseme_raw((f - 1) / FPS) for f in range(1, N_FRAMES + 1)]
    smooth_vis = smooth_series(raw_vis, radius=1)

    blinks = [1.80, 6.85, 11.20, 15.95, 20.05]

    raw_lid_base = []
    for f in range(1, N_FRAMES + 1):
        t = (f - 1) / FPS
        soar = 0.0
        for s0, s1, peak in [(3.8, 6.0, 1.0), (7.6, 10.2, 1.05), (12.3, 15.4, 1.0), (16.4, 19.6, 0.95)]:
            if s0 <= t <= s1:
                mid = 0.5 * (s0 + s1)
                half = 0.5 * (s1 - s0)
                u = 1.0 - abs(t - mid) / half
                soar = max(soar, peak * smoothstep(u * 1.25))
        lid_val = 124.0 * smoothstep(soar)
        raw_lid_base.append([lid_val, soar])

    smooth_lid = smooth_series(raw_lid_base, radius=6)

    prev_pitch = prev_yaw = prev_roll = 0.0
    ear_lag_x = ear_lag_y = ear_lag_z = 0.0
    prev_light_eulers = {"key": None, "fill": None, "rim": None}

    # Quiet ballad lighting vs soaring vocal lighting
    QUIET_LIGHT = {
        "key":  ((-2.4, -2.2, 2.6), 270.0, 2.2, (0.86, 0.91, 1.0)),
        "fill": ((4.0, -2.0, 0.4),   70.0, 2.8, (0.78, 0.85, 1.0)),
        "rim":  ((1.4, 2.5, 1.8),   240.0, 1.8, (0.94, 0.92, 1.0)),
    }
    SOAR_LIGHT = {
        "key":  ((0.8, -2.4, 3.2),  480.0, 1.35, (1.0, 0.93, 0.84)),
        "fill": ((-2.6, 1.4, 1.4),  220.0, 1.8,  (0.78, 0.89, 1.0)),
        "rim":  ((2.2, 2.2, 2.2),   420.0, 1.35, (1.0, 0.90, 0.80)),
    }

    for idx in range(N_FRAMES):
        f = idx + 1
        t = idx / FPS

        # 1. Full 11-viseme syllable articulation
        jaw_deg, funnel, wide_ee, fv, m_close, tdns, oh_aw, aa_ah, sh_r, mbp, l_th, lip_up, cx, cy = smooth_vis[idx]
        if jaw_deg < 0.8:
            jaw_deg = 0.0

        pbs["Jaw"].rotation_euler = (deg(min(32.0, jaw_deg)), 0.0, 0.0)
        pbs["Jaw"].keyframe_insert(data_path="rotation_euler", frame=f)

        pbs["Lip_Upper_C"].location = (0.0, lip_up * 1.35, 0.0)
        pbs["Mouth_Corner_L"].location = (-cx * 1.45, cy * 1.50, 0.0)
        pbs["Mouth_Corner_R"].location = (cx * 1.45, cy * 1.50, 0.0)
        pbs["Cheek_L"].location = (0.0, max(0.0, cy * 1.8 + wide_ee * 0.020), wide_ee * 0.012)
        pbs["Cheek_R"].location = (0.0, max(0.0, cy * 1.8 + wide_ee * 0.020), wide_ee * 0.012)
        pbs["Nose"].location = (0.0, 0.008 * clamp(jaw_deg / 28.0) + 0.007 * wide_ee, 0.0)
        for bname in ("Lip_Upper_C", "Mouth_Corner_L", "Mouth_Corner_R", "Cheek_L", "Cheek_R", "Nose"):
            pbs[bname].keyframe_insert(data_path="location", frame=f)

        for kname, val in (
            ("mouthFunnel", funnel),
            ("mouthWideEE", wide_ee),
            ("mouthF_V", fv),
            ("mouthClose", m_close),
            ("viseme_T_D_N_S", tdns),
            ("viseme_OH_AW", oh_aw),
            ("viseme_AA_AH", aa_ah),
            ("viseme_SH_CH_R", sh_r),
            ("viseme_M_B_P_Press", mbp),
            ("viseme_L_TH_Tip", l_th),
            ("browAngryScowl", 0.0),
        ):
            if kname in sks:
                sks[kname].value = clamp(val)
                sks[kname].keyframe_insert(data_path="value", frame=f)

        # 2. Emotional head arcs
        lid_base, soar = smooth_lid[idx]
        end_settle = 1.0 - 0.65 * smoothstep((t - 18.0) / 3.0) if t > 18.0 else 1.0

        piano_sway = 2.0 * math.sin(2.0 * math.pi * 0.35 * t) * end_settle
        slow_yaw = 10.0 * math.sin(2.0 * math.pi * 0.095 * t + 0.5) * end_settle
        slow_roll = 7.0 * math.sin(2.0 * math.pi * 0.13 * t - 0.4) * end_settle

        pitch = 3.5 + piano_sway - 13.0 * soar
        yaw = slow_yaw
        roll = slow_roll - 4.0 * soar

        pbs["Head"].rotation_euler = (deg(pitch), deg(-roll), deg(-yaw))
        pbs["Head"].keyframe_insert(data_path="rotation_euler", frame=f)

        # 3. Secondary 3-tier floppy ear physics (gentle droop at rest, lift & elongate subtly on soaring belts!)
        dpitch = pitch - prev_pitch
        dyaw = yaw - prev_yaw
        droll = roll - prev_roll
        prev_pitch, prev_yaw, prev_roll = pitch, yaw, roll

        ear_lag_x = 0.82 * ear_lag_x + 0.18 * (-dpitch * 2.2)
        ear_lag_y = 0.82 * ear_lag_y + 0.18 * (-dyaw * 1.8)
        ear_lag_z = 0.82 * ear_lag_z + 0.18 * (droll * 1.6)

        for side in ("L", "R"):
            pbs[f"Ear_{side}_01"].rotation_euler = (deg(4.5 + ear_lag_x * 0.9), deg(ear_lag_y * 0.7), deg(ear_lag_z * 0.6))
            pbs[f"Ear_{side}_02"].rotation_euler = (deg(3.5 + ear_lag_x * 1.2), deg(ear_lag_y * 0.9), deg(ear_lag_z * 0.8))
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

        # 4. Silky-smooth eyelids + quick crisp blinks
        blink_lid = 0.0
        for bt in blinks:
            dt = t - bt
            if -0.065 <= dt < 0.0:
                blink_lid = max(blink_lid, 158.0 * smoothstep((dt + 0.065) / 0.065))
            elif 0.0 <= dt <= 0.095:
                blink_lid = max(blink_lid, 158.0 * smoothstep(1.0 - dt / 0.095))

        lid_deg = max(lid_base, blink_lid)
        pbs["Eyelid_Upper_L"].rotation_euler = (deg(lid_deg), 0.0, 0.0)
        pbs["Eyelid_Upper_R"].rotation_euler = (deg(lid_deg * 0.99), 0.0, 0.0)
        pbs["Eyelid_Upper_L"].keyframe_insert(data_path="rotation_euler", frame=f)
        pbs["Eyelid_Upper_R"].keyframe_insert(data_path="rotation_euler", frame=f)

        if "eyeSquintBelt" in sks:
            sks["eyeSquintBelt"].value = clamp(soar * 0.45)
            sks["eyeSquintBelt"].keyframe_insert(data_path="value", frame=f)

        # 5. Gaze & expressive brows
        gaze_ud = -3.5 + 8.0 * soar + 2.0 * math.sin(2.0 * math.pi * 0.20 * t) * end_settle
        gaze_lr = -slow_yaw * 0.50
        for bname in ("Eye_L", "Eye_R"):
            pbs[bname].rotation_euler = (deg(gaze_ud), 0.0, deg(gaze_lr))
            pbs[bname].keyframe_insert(data_path="rotation_euler", frame=f)

        sing_amt = clamp(jaw_deg / 24.0)
        b_in = 0.014 + 0.040 * max(soar, sing_amt * 0.75)
        b_mid = 0.007 + 0.020 * soar - 0.007 * (1.0 - soar)
        b_out = -0.020 + 0.009 * soar
        for side, asym in (("L", 1.0), ("R", 1.10)):
            pbs[f"Brow_Inner_{side}"].location = (0.0, b_in * asym, 0.0)
            pbs[f"Brow_Mid_{side}"].location = (0.0, b_mid * asym, 0.0)
            pbs[f"Brow_Outer_{side}"].location = (0.0, b_out, 0.0)
            pbs[f"Orbital_Upper_{side}"].location = (0.0, -0.008 * soar, 0.0)
            pbs[f"Orbital_Lower_{side}"].location = (0.0, 0.018 * soar + 0.012 * wide_ee, 0.0)
            for bname in (f"Brow_Inner_{side}", f"Brow_Mid_{side}", f"Brow_Outer_{side}",
                          f"Orbital_Upper_{side}", f"Orbital_Lower_{side}"):
                pbs[bname].keyframe_insert(data_path="location", frame=f)

        # 6. Emotional ballad 3-point lighting swell (keyed every 4 frames for silky smooth curves)
        if f == 1 or f == N_FRAMES or f % 4 == 0:
            w = smoothstep(soar)
            for lkey, lo in (("key", key_l), ("fill", fill_l), ("rim", rim_l)):
                if not lo:
                    continue
                q_loc, q_en, q_sz, q_col = QUIET_LIGHT[lkey]
                s_loc, s_en, s_sz, s_col = SOAR_LIGHT[lkey]
                loc = lerp_vec(q_loc, s_loc, w)
                lo.location = loc
                eul = aim_euler_continuous(loc, prev_light_eulers[lkey])
                prev_light_eulers[lkey] = eul.copy()
                lo.rotation_euler = eul
                lo.data.energy = lerp(q_en, s_en, w)
                lo.data.size = lerp(q_sz, s_sz, w)
                lo.data.color = lerp_vec(q_col, s_col, w)
                lo.keyframe_insert(data_path="location", frame=f)
                lo.keyframe_insert(data_path="rotation_euler", frame=f)
                lo.data.keyframe_insert(data_path="energy", frame=f)
                lo.data.keyframe_insert(data_path="size", frame=f)
                lo.data.keyframe_insert(data_path="color", frame=f)

    scene.frame_set(1)
    bpy.context.view_layer.update()

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Duplicated Scene -> 'darkness' (504f lip-sync + ballad lighting + audio) -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

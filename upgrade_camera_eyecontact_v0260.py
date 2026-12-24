"""
v0.2.60: Updates Head, Eye_L, Eye_R, and secondary ear physics in bunbun_passin_me_by_v0.2.59.blend
so Bunbun's head and eyes actively track the moving handheld camera across all 474 frames
(looking down at floor shots, turning into side orbits, looking up into high overhead shots,
locked straight into the lens as if rapping directly to the cameraman), with 3 brief, natural
look-away / head-move storytelling beats!
Preserves all lip-sync visemes, camera shots, DOF, white room, infinite ceiling, audio & fur.

Saves: /Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.60.blend
"""
import json
import math
import bpy
from mathutils import Vector

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.59.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.60.blend"
TRACK_JSON = "/Users/collier/.gemini/antigravity/brain/eea4d793-774d-471c-8b5e-1c8e4fb9e4e2/scratch/passin_me_by_track.json"
N_FRAMES = 474
FPS = 24.0


def deg(x):
    return math.radians(x)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def pulse_f(f, f0, f1, fade=6.0):
    if f < f0 or f > f1:
        return 0.0
    if f < f0 + fade:
        return smoothstep((f - f0) / fade)
    if f > f1 - fade:
        return smoothstep((f1 - f) / fade)
    return 1.0


def main():
    with open(TRACK_JSON, "r") as f:
        track = json.load(f)
    frames = track["frames"][:N_FRAMES]

    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    scene = bpy.data.scenes["passin_me_by"]
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    cam = next(o for o in scene.objects if o.type == "CAMERA")
    pbs = rig.pose.bones

    head_origin = Vector((0.0, -0.25, -0.25))
    ear_r_03_rest = (deg(58.0), deg(-10.0), deg(-62.0))

    # First pass: read exact camera world position on all 474 frames
    cam_angles = []
    for f in range(1, N_FRAMES + 1):
        scene.frame_set(f)
        cpos = cam.matrix_world.translation
        d = cpos - head_origin
        horiz = max(1e-4, math.hypot(d.x, d.y))
        # In Bunbun's rig:
        #   Camera at +X (viewer right) -> Bunbun turns head RIGHT -> Head.rot.z = -cam_yaw_deg?
        #   Let's verify sign: Head local axes: +Y = up (+Z world), +X = right (+X world), +Z = front (-Y world)?
        #   Wait: in build_passin_me_by_anim.py:
        #     pbs["Head"].rotation_euler = (deg(pitch), deg(-story_roll), deg(-story_yaw))
        #     where +pitch = nods DOWN toward floor, -pitch = tilts UP toward ceiling!
        #     And +Z rotation on Head turns character's nose toward viewer's RIGHT (+X) or LEFT (-X)?
        #     Let's compute exact angle using rig's actual Head & Eye_L bone matrices!
        yaw_deg = math.degrees(math.atan2(d.x, -d.y))       # +deg = camera at +X (viewer right), -deg = camera at -X (viewer left)
        pitch_deg = math.degrees(math.atan2(d.z, horiz))    # +deg = camera HIGH above, -deg = camera LOW on floor
        cam_angles.append((yaw_deg, pitch_deg))

    # Verify sign of Head & Eye_L Z/X rotations directly from bone rest matrices:
    hb_m = rig.data.bones["Head"].matrix_local.to_3x3()
    eb_m = rig.data.bones["Eye_L"].matrix_local.to_3x3()
    # Head local Y = world +Z? Check col 1 & col 2
    # Standard right-hand rule around world +Z: +angle rotates front (-Y) toward +X (viewer's right)!
    # So to point front (-Y) toward camera at +X (yaw_deg > 0):
    #   need +yaw_deg around world +Z!
    # Check which local axis of Head/Eye_L aligns with world +Z and world +X:
    h_z_world = hb_m.transposed() @ Vector((0, 0, 1))
    h_x_world = hb_m.transposed() @ Vector((1, 0, 0))
    e_z_world = eb_m.transposed() @ Vector((0, 0, 1))
    e_x_world = eb_m.transposed() @ Vector((1, 0, 0))
    print("Head local for world +Z:", tuple(round(v, 2) for v in h_z_world), "world +X:", tuple(round(v, 2) for v in h_x_world))
    print("Eye  local for world +Z:", tuple(round(v, 2) for v in e_z_world), "world +X:", tuple(round(v, 2) for v in e_x_world))

    # On world +X: +angle pitches front (-Y) UP (+Z) or DOWN (-Z)?
    # Right-hand rule around +X: Y -> Z, so -Y -> -Z (DOWN)!
    # Therefore:
    #   +rot_X around world +X pitches nose DOWN (toward floor, pitch_deg < 0)
    #   -rot_X around world +X pitches nose UP (toward ceiling, pitch_deg > 0)
    #   +rot_Z around world +Z turns nose toward +X (viewer's right, yaw_deg > 0)!

    # Smoothly track head (with snappy 3-frame ease on hard cuts) + lock eyes onto lens!
    sm_head_yaw = cam_angles[0][0] * 0.72
    sm_head_pitch = -cam_angles[0][1] * 0.58

    prev_pitch = prev_yaw = prev_roll = 0.0
    ear_lag_x = ear_lag_y = ear_lag_z = 0.0

    # Cut start frames (snap head immediately 60% of the way on hard cuts so he's already engaging the new camera!)
    cut_starts = {86, 156, 210, 277, 343, 405}

    for idx in range(N_FRAMES):
        f = idx + 1
        t = idx / FPS
        kick = frames[idx]["kick"]
        cam_yaw, cam_pitch = cam_angles[idx]

        # Occasional natural look-away / head-move beats (3 brief, cool storytelling moments!)
        la1 = pulse_f(f, 122, 146, fade=5.0)  # Intro side-orbit: cool brief glance away
        la2 = pulse_f(f, 298, 320, fade=5.0)  # Bar 2 ("carried lunch"): quick playful side glance
        la3 = pulse_f(f, 448, 464, fade=4.0)  # Bar 4 ("class was dismissed"): dismissive glance away then back!

        look_away_yaw = -20.0 * la1 + 22.0 * la2 - 18.0 * la3
        look_away_pitch = 4.0 * la1 - 5.0 * la2 + 3.0 * la3

        # Target Head angles pointing ~75% toward camera (clamped to natural neck limits)
        targ_head_yaw = clamp(cam_yaw * 0.75 + look_away_yaw * 0.38, -42.0, 42.0)
        targ_head_pitch = clamp(-cam_pitch * 0.58 + look_away_pitch * 0.4, -26.0, 26.0)

        # On hard camera cuts, snap briskly so he's already locked on the new lens; smooth inside shots
        alpha = 0.65 if f in cut_starts else 0.38
        sm_head_yaw = (1.0 - alpha) * sm_head_yaw + alpha * targ_head_yaw
        sm_head_pitch = (1.0 - alpha) * sm_head_pitch + alpha * targ_head_pitch

        # Add lively boom-bap kick head nod + subtle hip-hop swagger roll
        w_mad = pulse_f(f, 408, 439, fade=5.0)
        beat_nod = 6.5 * kick + 1.8 * math.sin(2.0 * math.pi * 1.49 * t)
        head_pitch = clamp(sm_head_pitch + beat_nod + 4.5 * w_mad, -30.0, 32.0)
        head_yaw = sm_head_yaw
        head_roll = 4.5 * math.sin(2.0 * math.pi * 0.24 * t - 0.5) - 0.14 * cam_yaw

        # Apply Head rotation using exact world-axis mapping (Head local X=world +X, local Y=world +Z, local Z=world -Y)
        # Wait: let's check h_z_world & h_x_world dynamically!
        # Usually Head bone is vertical (+Y local = +Z world, +X local = +X world, +Z local = -Y world)
        if abs(h_z_world.y) > 0.8:
            # Head local Y = world +Z (yaw!), local X = world +X (pitch!), local Z = world -Y (roll!)
            pbs["Head"].rotation_euler = (deg(head_pitch), deg(head_yaw), deg(-head_roll))
        else:
            # Fallback if Z-up bone
            pbs["Head"].rotation_euler = (deg(head_pitch), deg(-head_roll), deg(head_yaw))
        pbs["Head"].keyframe_insert(data_path="rotation_euler", frame=f)

        # Residual angle for Eyes so pupils lock DEAD-ON into the camera lens!
        rem_yaw = clamp((cam_yaw - head_yaw) + look_away_yaw, -24.0, 24.0)
        rem_pitch = clamp((-cam_pitch - head_pitch) + look_away_pitch, -16.0, 16.0)

        # Eye_L/Eye_R: check local axis mapping!
        # Earlier we saw Eye_L rotation_euler = (deg(gaze_ud), 0, deg(gaze_lr)):
        # +X = look UP or DOWN? Let's map cleanly via e_x_world & e_z_world!
        # For Eye_L/R, +rot around world +X pitches cornea DOWN (-Z), +rot around world +Z turns cornea RIGHT (+X)
        ex_sign = 1.0 if e_x_world.x >= 0 else -1.0
        if abs(e_z_world.z) > 0.8:
            ez_sign = 1.0 if e_z_world.z >= 0 else -1.0
            eye_eul = (deg(rem_pitch * ex_sign), 0.0, deg(rem_yaw * ez_sign))
        else:
            ey_sign = 1.0 if e_z_world.y >= 0 else -1.0
            eye_eul = (deg(rem_pitch * ex_sign), deg(rem_yaw * ey_sign), 0.0)

        for bname in ("Eye_L", "Eye_R"):
            pbs[bname].rotation_euler = eye_eul
            pbs[bname].keyframe_insert(data_path="rotation_euler", frame=f)

        # Update dynamic 3-tier ear bounce from the new camera-tracking head motion!
        dpitch = head_pitch - prev_pitch
        dyaw = head_yaw - prev_yaw
        droll = head_roll - prev_roll
        # Damp cut-frame derivative spikes so ears don't whip crazily on 1-frame camera cuts
        if f in cut_starts:
            dpitch *= 0.25
            dyaw *= 0.25
            droll *= 0.25
        prev_pitch, prev_yaw, prev_roll = head_pitch, head_yaw, head_roll

        ear_lag_x = 0.76 * ear_lag_x + 0.24 * clamp(-dpitch * 2.4, -22.0, 22.0)
        ear_lag_y = 0.76 * ear_lag_y + 0.24 * clamp(-dyaw * 1.5, -20.0, 20.0)
        ear_lag_z = 0.76 * ear_lag_z + 0.24 * clamp(droll * 1.5, -16.0, 16.0)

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

    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Updated Head & Eyes to actively track handheld camera -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

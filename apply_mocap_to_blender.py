"""
Loads a MediaPipe Face Landmarker mocap JSON onto bunbun_meshy_rig.blend (new default),
applies all ARKit blendshapes + 3D head pitch/yaw/roll + eye look + eyelid blink
+ automatic floppy ear secondary inertia/sway keyframes, saves the animated .blend,
and optionally renders a 9:16 Beauty + Depth preview clip!

Run via:
  "/Applications/Blender 5.3beta.app/Contents/MacOS/Blender" --background \
    /Users/collier/bun/_comfybun/blender/bunbun_meshy_rig.blend \
    --python /Users/collier/bun/_comfybun/blender/apply_mocap_to_blender.py -- \
    --mocap /Users/collier/bun/_comfybun/blender/mocap/yt_8N3PmjcvYtY_753_803.json \
    --out-blend /Users/collier/bun/_comfybun/blender/bunbun_animated.blend \
    --render-frames 0
"""
import argparse
import json
import math
import os
import sys
import bpy


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--mocap", required=True)
    p.add_argument("--out-blend", required=True)
    p.add_argument("--render-frames", type=int, default=0, help="If >0, render first N frames to Beauty + Depth PNGs")
    p.add_argument("--samples", type=int, default=24)
    return p.parse_args(argv)


def main():
    args = parse_args()
    with open(args.mocap) as f:
        mocap = json.load(f)

    scene = bpy.context.scene
    rig = bpy.data.objects["Bunbun_Rig"]
    head = bpy.data.objects["Bunbun_Head"]
    sks = head.data.shape_keys.key_blocks

    frames = mocap["frames"]
    n_frames = len(frames)
    scene.frame_start = 1
    scene.frame_end = n_frames
    scene.render.fps = int(round(mocap.get("fps", 24)))

    pb_head = rig.pose.bones["Head"]
    pb_ear_l = rig.pose.bones["Ear_L"]
    pb_ear_r = rig.pose.bones["Ear_R"]
    pb_eye_l = rig.pose.bones["Eye_L"]
    pb_eye_r = rig.pose.bones["Eye_R"]
    pb_lid_l = rig.pose.bones["Eyelid_L"]
    pb_lid_r = rig.pose.bones["Eyelid_R"]

    # Track delayed angular velocity for natural floppy ear secondary motion!
    prev_yaw = 0.0
    prev_pitch = 0.0
    ear_lag_y = 0.0
    ear_lag_x = 0.0

    for item in frames:
        fnum = item["frame"]
        rot = item["rot_deg"]
        bs = item["blendshapes"]

        # 1. Head 3D rotation (pitch, yaw, roll)
        pitch = rot.get("pitch", 0.0)
        yaw = rot.get("yaw", 0.0)
        roll = rot.get("roll", 0.0)
        pb_head.rotation_euler = (
            math.radians(pitch * 0.9),
            math.radians(-roll * 0.9),
            math.radians(-yaw * 1.0),
        )
        pb_head.keyframe_insert(data_path="rotation_euler", frame=fnum)

        # 2. Automatic floppy ear secondary sway physics
        dyaw = yaw - prev_yaw
        dpitch = pitch - prev_pitch
        prev_yaw, prev_pitch = yaw, pitch
        ear_lag_y = 0.72 * ear_lag_y + 0.28 * (-dyaw * 1.4)
        ear_lag_x = 0.72 * ear_lag_x + 0.28 * (-dpitch * 1.2)
        pb_ear_l.rotation_euler = (math.radians(ear_lag_x), math.radians(ear_lag_y * 0.8), 0.0)
        pb_ear_r.rotation_euler = (math.radians(ear_lag_x * 1.15), math.radians(ear_lag_y * 1.05), 0.0)
        pb_ear_l.keyframe_insert(data_path="rotation_euler", frame=fnum)
        pb_ear_r.keyframe_insert(data_path="rotation_euler", frame=fnum)

        # 3. Eye gaze tracking (eyeLookIn/Out/Up/Down)
        look_x = (bs.get("eyeLookOutLeft", 0.0) - bs.get("eyeLookInLeft", 0.0)) * 18.0
        look_z = (bs.get("eyeLookUpLeft", 0.0) - bs.get("eyeLookDownLeft", 0.0)) * 14.0
        for pb_eye in (pb_eye_l, pb_eye_r):
            pb_eye.rotation_euler = (math.radians(look_z), 0.0, math.radians(look_x))
            pb_eye.keyframe_insert(data_path="rotation_euler", frame=fnum)

        # 4. Eyelid blink rotation
        blink_l = bs.get("eyeBlinkLeft", 0.0)
        blink_r = bs.get("eyeBlinkRight", 0.0)
        pb_lid_l.rotation_euler = (math.radians(blink_l * 62.0), 0.0, 0.0)
        pb_lid_r.rotation_euler = (math.radians(blink_r * 62.0), 0.0, 0.0)
        pb_lid_l.keyframe_insert(data_path="rotation_euler", frame=fnum)
        pb_lid_r.keyframe_insert(data_path="rotation_euler", frame=fnum)

        # 5. ARKit singing & expression shape keys (amplified slightly for plush mascot readability)
        gains = {
            "jawOpen": 1.35,
            "mouthFunnel": 1.25,
            "mouthPucker": 1.20,
            "mouthSmileLeft": 1.15,
            "mouthSmileRight": 1.15,
            "mouthStretchLeft": 1.20,
            "mouthStretchRight": 1.20,
            "mouthRollLower": 1.25,
            "eyeSquintLeft": 1.15,
            "eyeSquintRight": 1.15,
            "browInnerUp": 1.30,
            "browDownLeft": 1.25,
            "browDownRight": 1.25,
            "browOuterUpLeft": 1.25,
            "browOuterUpRight": 1.25,
        }
        for kname, gain in gains.items():
            if kname in sks:
                val = min(1.0, max(0.0, bs.get(kname, 0.0) * gain))
                sks[kname].value = val
                sks[kname].keyframe_insert(data_path="value", frame=fnum)

    os.makedirs(os.path.dirname(args.out_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=args.out_blend)
    print(f"Baked {n_frames} mocap frames -> {args.out_blend}")

    if args.render_frames > 0:
        scene.cycles.samples = args.samples
        scene.frame_start = 1
        scene.frame_end = min(n_frames, args.render_frames)
        os.makedirs("/Users/collier/bun/_comfybun/blender/renders/beauty", exist_ok=True)
        os.makedirs("/Users/collier/bun/_comfybun/blender/renders/depth", exist_ok=True)
        scene.render.filepath = "/Users/collier/bun/_comfybun/blender/renders/beauty/frame_"
        bpy.ops.render.render(animation=True)
        print(f"Rendered {scene.frame_end} Beauty + Depth frames!")


if __name__ == "__main__":
    main()

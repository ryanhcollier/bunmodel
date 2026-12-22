#!/usr/bin/env python3
"""
Extract 52 ARKit blendshapes + 3D head pose (pitch, yaw, roll) from any reference video
using Google MediaPipe Face Landmarker, and save as a smoothed mocap JSON for Blender.

Usage:
  /Users/collier/Documents/Misc/ComfyUI/.venv/bin/python extract_mediapipe_mocap.py \
      --video /Users/collier/bun/_comfybun/assets/driving_yt_8N3PmjcvYtY_753_803.mp4 \
      --out /Users/collier/bun/_comfybun/blender/mocap/yt_8N3PmjcvYtY_753_803.json \
      --fps 24 --max-frames 0
"""
import argparse
import json
import math
import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision


def rotation_matrix_to_euler_deg(R):
    """Extract pitch (X), yaw (Y), roll (Z) in degrees from 3x3 rotation matrix."""
    sy = math.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
    singular = sy < 1e-6
    if not singular:
        x = math.atan2(R[2, 1], R[2, 2])
        y = math.atan2(-R[2, 0], sy)
        z = math.atan2(R[1, 0], R[0, 0])
    else:
        x = math.atan2(-R[1, 2], R[1, 1])
        y = math.atan2(-R[2, 0], sy)
        z = 0.0
    return (math.degrees(x), math.degrees(y), math.degrees(z))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--model", default="/Users/collier/bun/_comfybun/blender/models/face_landmarker.task")
    parser.add_argument("--fps", type=float, default=24.0)
    parser.add_argument("--max-frames", type=int, default=0)
    parser.add_argument("--smooth", type=float, default=0.35, help="EMA smoothing (0=none, 0.5=smooth)")
    args = parser.parse_args()

    base_options = mp_python.BaseOptions(model_asset_path=args.model)
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True,
        num_faces=1,
        min_face_detection_confidence=0.35,
        min_face_presence_confidence=0.35,
        min_tracking_confidence=0.35,
    )

    cap = cv2.VideoCapture(args.video)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or args.fps
    total_src = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Video: {args.video} | {src_fps:.2f} fps | {total_src} frames")

    frames_data = []
    prev_bs = None
    prev_rot = np.array([0.0, 0.0, 0.0], dtype=np.float64)
    base_rot = None
    alpha = 1.0 - max(0.0, min(0.95, args.smooth))

    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        idx = 0
        detected = 0
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            if args.max_frames > 0 and idx >= args.max_frames:
                break

            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts_ms = int(round((idx / src_fps) * 1000.0))
            res = landmarker.detect_for_video(mp_img, ts_ms)

            if res.face_blendshapes and len(res.face_blendshapes) > 0:
                detected += 1
                bs = {c.category_name: float(c.score) for c in res.face_blendshapes[0]}
                if prev_bs is None:
                    smoothed_bs = bs
                else:
                    smoothed_bs = {k: alpha * bs[k] + (1.0 - alpha) * prev_bs.get(k, 0.0) for k in bs}
                prev_bs = smoothed_bs

                if res.facial_transformation_matrixes and len(res.facial_transformation_matrixes) > 0:
                    M = np.array(res.facial_transformation_matrixes[0], dtype=np.float64)
                    pitch, yaw, roll = rotation_matrix_to_euler_deg(M[:3, :3])
                    cur_rot = np.array([pitch, yaw, roll], dtype=np.float64)
                    if base_rot is None:
                        base_rot = cur_rot.copy()
                    rel_rot = cur_rot - base_rot
                    prev_rot = alpha * rel_rot + (1.0 - alpha) * prev_rot
                rot_list = [round(float(v), 3) for v in prev_rot]
            else:
                smoothed_bs = prev_bs if prev_bs is not None else {}
                rot_list = [round(float(v), 3) for v in prev_rot]

            frames_data.append({
                "frame": idx + 1,
                "rot_deg": {"pitch": rot_list[0], "yaw": rot_list[1], "roll": rot_list[2]},
                "blendshapes": {k: round(v, 4) for k, v in smoothed_bs.items()},
            })
            idx += 1

    cap.release()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    payload = {
        "video": args.video,
        "fps": round(float(src_fps), 3),
        "frame_count": len(frames_data),
        "detected_frames": detected,
        "frames": frames_data,
    }
    with open(args.out, "w") as f:
        json.dump(payload, f)
    print(f"Saved mocap JSON -> {args.out} ({len(frames_data)} frames, {detected} tracked)")


if __name__ == "__main__":
    main()

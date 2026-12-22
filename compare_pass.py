#!/usr/bin/env python3
"""
Builds a side-by-side visual comparison sheet:
  Top block:  4K Turnaround Photo Refs (000°, 045°, 270°, 180°) vs Blender 3D Renders
  Bottom block: 4K Expression Photo Refs (AA, OO, Intense Belt, Smirk) vs Blender 3D Rig Poses
"""
import sys
from PIL import Image, ImageDraw

pass_dir = sys.argv[1]
out_path = sys.argv[2]

turn_refs = [
    "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_000_front.png",
    "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_045_front_right.png",
    "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_270_left_profile.png",
    "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_180_back.png",
]
turn_bl = [
    f"{pass_dir}/form_000_front.png",
    f"{pass_dir}/form_045_front_right.png",
    f"{pass_dir}/form_270_left_profile.png",
    f"{pass_dir}/form_180_back.png",
]
exp_refs = [
    "/Users/collier/bun/_comfybun/assets/expressions/bunbun_exp_02_singing_aa.png",
    "/Users/collier/bun/_comfybun/assets/expressions/bunbun_exp_03_singing_oo.png",
    "/Users/collier/bun/_comfybun/assets/expressions/bunbun_exp_06_intense_belt.png",
    "/Users/collier/bun/_comfybun/assets/expressions/bunbun_exp_08_smirk.png",
]
exp_bl = [
    f"{pass_dir}/exp_02_singing_aa.png",
    f"{pass_dir}/exp_03_singing_oo.png",
    f"{pass_dir}/exp_06_intense_belt.png",
    f"{pass_dir}/exp_08_smirk.png",
]

S = 448
grid = Image.new("RGB", (S * 4, S * 4), (40, 48, 60))
rows = [turn_refs, turn_bl, exp_refs, exp_bl]
for r, paths in enumerate(rows):
    for c, p in enumerate(paths):
        try:
            im = Image.open(p).convert("RGB").resize((S, S), Image.LANCZOS)
            grid.paste(im, (c * S, r * S))
        except Exception as e:
            print(f"Missing {p}: {e}")

grid.save(out_path)
print("Saved comparison sheet ->", out_path)

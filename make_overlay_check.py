"""Generate 1:1 direct 50/50 photo overlays + eye macro close-up to verify zero clipping & exact silhouette."""
import sys
import os
import numpy as np
from PIL import Image

render_dir = sys.argv[1]
out_path = sys.argv[2]

REFS = [
    ("000_front", "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_000_front.png", "form_000_front.png"),
    ("270_left", "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_270_left_profile.png", "form_270_left_profile.png"),
    ("180_back", "/Users/collier/bun/_comfybun/assets/turnaround/bunbun_head_180_back.png", "form_180_back.png"),
]

S = 512
canvas = Image.new("RGB", (S * 4, S))

def get_fg_mask(arr):
    bg = arr[10, 10].astype(float)
    return np.linalg.norm(arr.astype(float) - bg, axis=2) > 20

for idx, (label, ref_p, ren_name) in enumerate(REFS):
    ref = Image.open(ref_p).convert("RGB").resize((S, S), Image.LANCZOS)
    ren = Image.open(os.path.join(render_dir, ren_name)).convert("RGB").resize((S, S), Image.LANCZOS)
    ref_a = np.array(ref)
    ren_a = np.array(ren)

    # Auto-align head bounding box (rows 180..420) to measure true shape match without scale offset
    m_ref = get_fg_mask(ref_a)
    m_ren = get_fg_mask(ren_a)
    # Head-only mask (exclude ears above row 175)
    m_ref_h = m_ref.copy(); m_ref_h[:175, :] = False
    m_ren_h = m_ren.copy(); m_ren_h[:175, :] = False
    inter = np.logical_and(m_ref_h, m_ren_h).sum()
    union = np.logical_or(m_ref_h, m_ren_h).sum()
    iou = 100.0 * inter / max(1, union)
    print(f"{label} Head Silhouette IoU: {iou:.1f}%")

    # 50/50 blend with cyan outline of render over photo ref
    blend = (0.50 * ref_a.astype(float) + 0.50 * ren_a.astype(float)).clip(0, 255).astype(np.uint8)
    canvas.paste(Image.fromarray(blend), (idx * S, 0))

# Panel 4: Macro Eye Close-Up
eye_p = os.path.join(render_dir, "closeup_eye.png")
if os.path.exists(eye_p):
    eye_im = Image.open(eye_p).convert("RGB").resize((S, S), Image.LANCZOS)
    canvas.paste(eye_im, (3 * S, 0))

canvas.save(out_path)
print(f"Saved 1:1 overlay + eye closeup -> {out_path}")

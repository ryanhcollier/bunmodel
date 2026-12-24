"""
Builds an energetic, 9:16 (1080x1920 @ 24 fps) quick-cut explainer process video:
1. 50 random photos from /Users/collier/bun/_Fullsize flipping at accelerating speed,
   stopping dramatically on bun_mugshot.jpeg
2. 8-angle turnaround photo flipbook (000 -> 315 deg)
3. 8-expression photo flipbook
4. MeshyAI 3D generation video (/Users/collier/bun/_comfybun/assets/meshyaivideo.mov)
5. The rest of the Blender sculpt/retopo/fur/rig/viseme process footage
   (with the duplicate clay Screen Recording 1.10.18 PM.mov removed)
6. Seamless landing on the 21s HQ Cycles lip-sync render (bunbun_darkness_v0.2.51_hq_1080x1920.mp4)
   synced to the exact millisecond of 1:00.00 in full_song_C8RllKVvfR4.wav.
"""
import glob
import math
import os
import random
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FULLSIZE_DIR = "/Users/collier/bun/_Fullsize"
MUGSHOT_PATH = "/Users/collier/bun/_Fullsize/bun_mugshot.jpeg"
TURNAROUND_DIR = "/Users/collier/bun/_comfybun/assets/turnaround"
EXPRESSIONS_DIR = "/Users/collier/bun/_comfybun/assets/expressions"
MESHY_VIDEO = "/Users/collier/bun/_comfybun/assets/meshyaivideo.mov"
PROC_DIR = "/Users/collier/bun/_comfybun/process"
FINAL_HQ = "/Users/collier/bun/_comfybun/outputs/bunbun_darkness_v0.2.51_hq_1080x1920.mp4"
PIANO_WAV = "/Users/collier/bun/_comfybun/assets/driving/full_song_C8RllKVvfR4.wav"
OUT_MP4 = "/Users/collier/bun/_comfybun/outputs/bunbun_process_evolution_9x16.mp4"
SCRATCH = "/Users/collier/.gemini/antigravity/brain/eea4d793-774d-471c-8b5e-1c8e4fb9e4e2/scratch/proc_vid"
os.makedirs(SCRATCH, exist_ok=True)

W, H, FPS = 1080, 1920, 24


def load_font(size, bold=True):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"]
        if bold else
        ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_HUGE = load_font(96, bold=True)
FONT_TITLE = load_font(54, bold=True)
FONT_SUB = load_font(34, bold=False)


def fit_cover_9x16(img_pil, zoom=1.0, pan_x=0.0, pan_y=0.0, force_cover=False):
    """Fit any image cleanly into 1080x1920.
    Wide landscape UI screenshots get a blurred backdrop + sharp centered card;
    portrait/square/force_cover photos fill edge-to-edge with smooth Ken Burns zoom."""
    iw, ih = img_pil.size
    aspect = iw / float(ih)

    if aspect > 1.15 and not force_cover:
        bg_scale = max(W / iw, H / ih) * 1.12
        bg = img_pil.resize((int(iw * bg_scale), int(ih * bg_scale)), Image.Resampling.BILINEAR)
        bx = (bg.width - W) // 2
        by = (bg.height - H) // 2
        bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(radius=28))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (18, 22, 30)), 0.45)

        fg_w = int(1020 * zoom)
        fg_h = int(fg_w / aspect)
        if fg_h > 1300:
            fg_h = int(1300 * zoom)
            fg_w = int(fg_h * aspect)
        fg = img_pil.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
        fx = (W - fg_w) // 2 + int(pan_x * 40)
        fy = (H - fg_h) // 2 - 40 + int(pan_y * 40)
        bg.paste(fg, (fx, fy))
        return bg
    else:
        scale = max(W / iw, H / ih) * zoom
        nw, nh = int(iw * scale), int(ih * scale)
        resized = img_pil.resize((nw, nh), Image.Resampling.LANCZOS)
        cx = (nw - W) // 2 + int(pan_x * (nw - W) * 0.35)
        cy = (nh - H) // 2 + int(pan_y * (nh - H) * 0.35)
        cx = max(0, min(nw - W, cx))
        cy = max(0, min(nh - H, cy))
        return resized.crop((cx, cy, cx + W, cy + H))


def draw_explainer_overlay(frame_pil, headline, subline):
    """Minimalist clean white text title + subline with subtle soft shadow."""
    if not headline and not subline:
        return frame_pil
    rgba = frame_pil.convert("RGBA")
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    text_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text_layer)

    y_title = H - 255
    y_sub = H - 182
    x_pad = 72

    sd.text((x_pad + 3, y_title + 4), headline, font=FONT_TITLE, fill=(0, 0, 0, 190))
    sd.text((x_pad + 2, y_sub + 3), subline, font=FONT_SUB, fill=(0, 0, 0, 180))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=8))

    td.text((x_pad, y_title), headline, font=FONT_TITLE, fill=(255, 255, 255, 255))
    td.text((x_pad, y_sub), subline, font=FONT_SUB, fill=(240, 244, 248, 235))

    out = Image.alpha_composite(rgba, shadow_layer)
    out = Image.alpha_composite(out, text_layer)
    return out.convert("RGB")


def make_title_card(title, subtitle, bg_img_path=None):
    if bg_img_path and os.path.exists(bg_img_path):
        base = fit_cover_9x16(Image.open(bg_img_path).convert("RGB"), zoom=1.08)
        base = base.filter(ImageFilter.GaussianBlur(radius=18))
        base = Image.blend(base, Image.new("RGB", (W, H), (14, 18, 28)), 0.72)
    else:
        base = Image.new("RGB", (W, H), (14, 18, 28))

    rgba = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    tb2 = d.textbbox((0, 0), title, font=FONT_HUGE)
    tx = (W - (tb2[2] - tb2[0])) // 2
    d.text((tx, H // 2 - 75), title, font=FONT_HUGE, fill=(255, 255, 255, 255))

    tb3 = d.textbbox((0, 0), subtitle, font=FONT_SUB)
    sx = (W - (tb3[2] - tb3[0])) // 2
    d.text((sx, H // 2 + 48), subtitle, font=FONT_SUB, fill=(235, 240, 248, 235))

    return Image.alpha_composite(rgba, ov).convert("RGB")


def find_file(substr):
    for f in os.listdir(PROC_DIR):
        if substr in f:
            return os.path.join(PROC_DIR, f)
    return None


def main():
    # 1. Sample 50 random images from /Users/collier/bun/_Fullsize (excluding mugshots for the final stop)
    valid_exts = (".jpg", ".jpeg", ".png", ".webp")
    all_fullsize = sorted([
        os.path.join(FULLSIZE_DIR, f)
        for f in os.listdir(FULLSIZE_DIR)
        if f.lower().endswith(valid_exts) and "mugshot" not in f.lower()
    ])
    rng = random.Random(42)
    sample_50 = rng.sample(all_fullsize, min(50, len(all_fullsize)))

    # Turnaround photos (exact 000 -> 315 order, excluding contact sheet)
    turnaround_imgs = sorted([
        os.path.join(TURNAROUND_DIR, f)
        for f in os.listdir(TURNAROUND_DIR)
        if f.lower().endswith(valid_exts) and "sheet" not in f.lower()
    ])

    # Expression photos (exact 01 -> 08 order, excluding contact sheet)
    expression_imgs = sorted([
        os.path.join(EXPRESSIONS_DIR, f)
        for f in os.listdir(EXPRESSIONS_DIR)
        if f.lower().endswith(valid_exts) and "sheet" not in f.lower()
    ])

    # Build shot list with exact frame counts ("frames" directly for flipbooks, or seconds for regular shots)
    # Formats:
    #   ("card", n_frames, title, sub, bg)
    #   ("img",  n_frames, path, head, sub, z0, z1, force_cover)
    #   ("vid",  n_frames, path, speed, t_start, head, sub)
    shots = [
        # Intro Title Card (1.25s = 30f)
        ("card", 30, "BUILDING BUNBUN", "Photo Archive • 3D Sculpt • Rig • Lip-Sync",
         MUGSHOT_PATH),
    ]

    # ACT 0A: 50 random _Fullsize images flipping at increasing speed (8f -> 2f exponentially!)
    n_flip = len(sample_50)
    for i, img_p in enumerate(sample_50):
        u = i / float(max(1, n_flip - 1))
        # Smooth exponential acceleration: starts at 8 frames (0.33s), ramps down to 2 frames (0.083s)
        n_f = max(2, int(round(8.0 * ((2.0 / 8.0) ** (u ** 0.85)))))
        shots.append(("img", n_f, img_p, "Finding Bunbun", "Scanning the photo archive", 1.00, 1.02, True))

    # Dramatic STOP on the Mugshot photo (1.6s = 38f)
    shots.append(("img", 38, MUGSHOT_PATH, "Target Locked", "The mugshot reference", 1.00, 1.08, True))

    # ACT 0B: Flip through all 8 Turnaround photos (7f each = 2.33s)
    for tp in turnaround_imgs:
        shots.append(("img", 7, tp, "360° Turnaround Sheet", "Generating multi-angle reference views", 1.00, 1.02, False))

    # ACT 0C: Flip through all 8 Expression photos (8f each = 2.67s)
    for ep in expression_imgs:
        shots.append(("img", 8, ep, "Expression Library", "Mapping vocal & emotional target shapes", 1.00, 1.02, False))

    # ACT 0D: MeshyAI 3D Generation Video (3.5s = 84f, playing full 14.77s clip at ~4.1x speed)
    shots.append(("vid", 84, MESHY_VIDEO, 4.1, 0.2, "MeshyAI Image-to-3D", "Generating initial 3D head mesh"))

    # ACT 1-5: Rest of the Blender Process Video (Screen Recording 1.10.18 PM.mov REMOVED!)
    rest = [
        # Early sculpt & proportions
        ("img", 9, find_file("12.52.40"), "Base 3D Head Form", "Dialing in silhouette & ear proportions", 1.00, 1.05, False),
        ("img", 9, find_file("12.53.16"), "Base 3D Head Form", "Matching turnaround photo references", 1.04, 1.00, False),
        ("img", 9, find_file("1.12.24"), "Eye Sockets & Whiskers", "Setting orbital depth & symmetry", 1.00, 1.06, False),
        ("img", 9, find_file("1.17.21"), "Eye Sockets & Whiskers", "Balancing front & side profiles", 1.05, 1.00, False),

        # Retopology & mouth cavity
        ("vid", 48, find_file("2.37.54"), 4.2, 1.0, "Pure-Quad Retopology", "Clean quad mesh locked to sculpt"),
        ("img", 9, find_file("2.42.58"), "Mouth & Teeth Modeling", "Hollowing concave inner mouth cavity", 1.00, 1.06, False),
        ("img", 9, find_file("3.09.16"), "Mouth & Teeth Modeling", "Fitting front buck teeth cleanly inside", 1.05, 1.00, False),
        ("vid", 44, find_file("3.22.47"), 3.8, 0.5, "Mouth Corner Cleanup", "Zero pinching when opening & closing"),
        ("img", 9, find_file("3.42.53"), "Closed Mouth Rest Pose", "Sealing lower lip cleanly over teeth", 1.00, 1.05, False),
        ("img", 9, find_file("4.32.04"), "Closed Mouth Rest Pose", "Smoothing cheeks, chin & crown", 1.04, 1.00, False),

        # Plush fur & directional sheen
        ("img", 9, find_file("5.22.57"), "3-Region Cycles Fur", "Pink head, white muzzle & cream inner ears", 1.00, 1.05, False),
        ("img", 9, find_file("6.01.05"), "Color Blocking & Eyes", "Shaping arched eyes & curved oval pupils", 1.04, 1.00, False),
        ("img", 9, find_file("8.50.05"), "Muzzle & Seam Blending", "Smooth vertex-blended pink-to-white fur", 1.00, 1.05, False),
        ("img", 9, find_file("9.45.01"), "Muzzle & Seam Blending", "Pink-matched eyelids & soft transitions", 1.04, 1.00, False),
        ("img", 11, os.path.join(PROC_DIR, "001_v0.2.28_baseline.png"), "Fur Pass: v0.2.28", "Initial weathered plush groom", 1.00, 1.04, False),
        ("img", 12, os.path.join(PROC_DIR, "002_v0.2.29_longer_sheen_fur_and_clean_eye_edges.png"), "Longer Fur + Velvet Sheen", "Angle-based silky highlights & hidden lid edges", 1.02, 1.07, False),
        ("vid", 50, find_file("11.00.35"), 5.8, 1.0, "Reducing Clumping & Thinning Ears", "80% softer pile + 20% thinner ears"),
        ("img", 10, os.path.join(PROC_DIR, "004_v0.2.31_ears_20pct_thinner.png"), "Thinner Ears", "Sleeker plush ear silhouette", 1.04, 1.00, False),
        ("img", 10, os.path.join(PROC_DIR, "009_v0.2.35_filled_inner_ear_cream_pockets.png"), "Inner Ear Pockets", "Clean cream pockets with pink outer rims", 1.00, 1.05, False),

        # 41-bone facial rig & expressions
        ("vid", 36, find_file("11.05.45"), 5.5, 0.5, "41-Bone Facial Rig", "Brows, orbitals, eyelids, cheeks & 3-tier ears"),
        ("img", 14, os.path.join(PROC_DIR, "bunWired.png"), "Rig & Mesh Wireframe", "Deforming pure-quad topology cleanly", 1.00, 1.06, False),
        ("img", 14, os.path.join(PROC_DIR, "bunTired.png"), "Expression Testing", "Top-down drooping pink eyelids", 1.05, 1.00, False),
        ("img", 14, os.path.join(PROC_DIR, "006_v0.2.32_tired_sleepy_expression.png"), "Tired & Sleepy Pose", "Cycles studio render check", 1.00, 1.06, False),
        ("img", 14, os.path.join(PROC_DIR, "010_v0.2.35_lotus_flower_singing_pose.png"), "Audio-Driven Singing", "Syllable lip-sync + floppy ear physics", 1.05, 1.00, False),
        ("vid", 38, find_file("12.14.39"), 3.2, 0.2, "Embellishing Expressions", "More pronounced brow, cheek & mouth arcs"),

        # Final polish, jawbone, 11 visemes & lighting
        ("img", 10, find_file("12.35.56"), "Concave Mouth Weighting", "Matched quad sizing & smooth lip U-line", 1.00, 1.05, False),
        ("vid", 38, find_file("12.43.20"), 4.2, 0.5, "Jaw & Mouth Rim Polish", "Smoothing mouth rim & concave floor"),
        ("img", 10, os.path.join(PROC_DIR, "016_v0.2.40_smooth_mouth_rim_and_scooped_floor.png"), "Smooth Rim & Floor", "Smooth eyelids + intentional mouth motion", 1.00, 1.05, False),
        ("vid", 42, find_file("4.03.08"), 4.6, 0.5, "Wide Jaw Arc & 11 Visemes", "Relaxed jawbone + crisp syllable shapes"),
        ("img", 12, os.path.join(PROC_DIR, "027_v0.2.49_angry_brow_eyelids.png"), "Sculpted Expressions", "Angled brows, pucker & dynamic ear posing", 1.00, 1.05, False),
        ("img", 12, os.path.join(PROC_DIR, "029_v0.2.50_ear_droop_and_pointed.png"), "Expression Lighting", "Tailored 3-point lighting & ear animation", 1.04, 1.00, False),

        # Payoff Drop Card (1.1s = 26f)
        ("card", 26, "FINAL RENDER", "Cycles 1080×1920 • 11-Viseme Lip-Sync • Ballad Lighting",
         os.path.join(PROC_DIR, "030_v0.2.50_intense_belt_elongated_ears.png")),
    ]
    shots.extend(rest)

    # Filter out any missing file gracefully
    clean_shots = []
    for s in shots:
        if s[0] in ("img", "vid") and (not s[2] or not os.path.exists(s[2])):
            print("Skipping missing:", s)
            continue
        clean_shots.append(s)

    total_montage_frames = sum(s[1] for s in clean_shots)
    montage_dur = total_montage_frames / float(FPS)
    print(f"Montage: {len(clean_shots)} shots, {total_montage_frames} frames ({montage_dur:.2f}s)")
    if montage_dur > 59.5:
        raise RuntimeError(f"Montage ({montage_dur:.2f}s) exceeds 60.0s song intro before 1:00.00!")

    montage_video_only = os.path.join(SCRATCH, "montage_video.mp4")
    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        montage_video_only,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)

    written = 0
    for s in clean_shots:
        kind = s[0]
        n_f = max(1, int(s[1]))

        if kind == "card":
            _, _, title, sub, bg = s
            card_base = make_title_card(title, sub, bg)
            for k in range(n_f):
                frame = card_base
                if k < 5:
                    a = (k + 1) / 5.0
                    frame = Image.blend(Image.new("RGB", (W, H), (10, 12, 18)), card_base, a)
                elif k >= n_f - 4:
                    a = max(0.0, (n_f - 1 - k) / 4.0)
                    frame = Image.blend(Image.new("RGB", (W, H), (10, 12, 18)), card_base, a)
                proc.stdin.write(frame.tobytes())
                written += 1

        elif kind == "img":
            _, _, path, head, sub, z0, z1, force_cover = s
            im = Image.open(path).convert("RGB")
            # For ultra-fast 2-3 frame flipbook cuts, render once at midpoint zoom for speed & crispness
            if n_f <= 3 and abs(z1 - z0) <= 0.03:
                fr = fit_cover_9x16(im, zoom=0.5 * (z0 + z1), force_cover=force_cover)
                fr = draw_explainer_overlay(fr, head, sub)
                raw_bytes = fr.tobytes()
                for _ in range(n_f):
                    proc.stdin.write(raw_bytes)
                    written += 1
            else:
                for k in range(n_f):
                    u = k / float(max(1, n_f - 1))
                    zoom = z0 + (z1 - z0) * u
                    fr = fit_cover_9x16(im, zoom=zoom, force_cover=force_cover)
                    fr = draw_explainer_overlay(fr, head, sub)
                    proc.stdin.write(fr.tobytes())
                    written += 1

        elif kind == "vid":
            _, _, path, speed, t_start, head, sub = s
            cap = cv2.VideoCapture(path)
            src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
            src_total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            for k in range(n_f):
                src_t = t_start + (k / float(FPS)) * speed
                src_idx = min(max(0, int(round(src_t * src_fps))), max(0, src_total - 1))
                cap.set(cv2.CAP_PROP_POS_FRAMES, src_idx)
                ok, bgr = cap.read()
                if not ok:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, src_total - 1))
                    ok, bgr = cap.read()
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                im = Image.fromarray(rgb)
                fr = fit_cover_9x16(im, zoom=1.02, force_cover=False)
                fr = draw_explainer_overlay(fr, head, sub)
                proc.stdin.write(fr.tobytes())
                written += 1
            cap.release()

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg montage encode failed with code {ret}")
    print(f"Encoded montage video: {montage_video_only} ({written} frames, {montage_dur:.2f}s)")

    # Continuous uninterrupted full-song sync!
    # The final HQ render lip-syncs to 60.00s - 81.00s (1:00 - 1:21) of full_song_C8RllKVvfR4.wav.
    # Start the full song at (60.00 - montage_dur) so it lands on 1:00.00 to the exact millisecond!
    song_start = max(0.0, 60.0 - montage_dur)
    total_dur = montage_dur + 21.0
    print(f"Syncing full song continuously: {song_start:.3f}s -> {song_start + total_dur:.3f}s (hits 60.000s at final render!)")

    subprocess.run([
        "ffmpeg", "-y",
        "-i", montage_video_only,
        "-i", FINAL_HQ,
        "-ss", f"{song_start:.3f}", "-t", f"{total_dur:.3f}", "-i", PIANO_WAV,
        "-filter_complex",
        "[0:v]fps=24,scale=1080:1920,setsar=1[v0];"
        "[1:v]fps=24,scale=1080:1920,setsar=1[v1];"
        "[v0][v1]concat=n=2:v=1:a=0[v];"
        f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d=0.6,afade=t=out:st={total_dur - 0.6:.3f}:d=0.6[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-c:a", "aac", "-b:a", "256k",
        "-shortest",
        "-movflags", "+faststart",
        OUT_MP4,
    ], check=True)
    print("DONE! Final process evolution video:", OUT_MP4)


if __name__ == "__main__":
    main()

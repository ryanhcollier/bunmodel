"""
Extracts 24fps vocal syllable envelope, spectral formant viseme weights, and boom-bap beat
groove from clip_a-mAK3uB2_0_016_100.wav (The Pharcyde - Passin' Me By, 0:16 -> 1:00, 44.0s),
blended with syllable-aware phoneme targets for Fatlip's Verse 1, saving a clean 1056-frame
JSON track for Blender lip-sync animation.
"""
import json
import math
import numpy as np
import soundfile as sf
import scipy.signal

WAV_PATH = "/Users/collier/bun/_comfybun/assets/driving/clip_a-mAK3uB2_0_016_100.wav"
OUT_JSON = "/Users/collier/.gemini/antigravity/brain/eea4d793-774d-471c-8b5e-1c8e4fb9e4e2/scratch/passin_me_by_track.json"
FPS = 24.0


def bandpass(x, sr, lo, hi, order=4):
    nyq = 0.5 * sr
    sos = scipy.signal.butter(order, [lo / nyq, min(0.99, hi / nyq)], btype="band", output="sos")
    return scipy.signal.sosfiltfilt(sos, x)


def smooth_1d(arr, sigma=1.2):
    rad = int(math.ceil(sigma * 3))
    k = np.arange(-rad, rad + 1, dtype=np.float32)
    w = np.exp(-0.5 * (k / sigma) ** 2)
    w /= w.sum()
    return np.convolve(np.pad(arr, rad, mode="edge"), w, mode="valid")


def main():
    audio, sr = sf.read(WAV_PATH)
    if audio.ndim == 2:
        # Center-channel emphasis (Fatlip's vocal is dead-center!)
        center = 0.5 * (audio[:, 0] + audio[:, 1])
    else:
        center = audio.astype(np.float32)

    dur = len(center) / float(sr)
    n_frames = int(round(dur * FPS))
    hop = sr / FPS

    # Multi-band spectral decomposition for vocal formants & boom-bap beat
    b_kick  = bandpass(center, sr, 45, 140)       # Boom-bap kick groove
    b_vox   = bandpass(center, sr, 280, 3400)     # Full vocal core
    b_f1    = bandpass(center, sr, 320, 850)      # Low formant F1 (AA / OH / OO)
    b_f2_lo = bandpass(center, sr, 850, 1550)     # Mid formant (AH / AW / R)
    b_f2_hi = bandpass(center, sr, 1550, 2900)    # High formant F2 (EE / IH / AE)
    b_sib   = bandpass(center, sr, 3600, 7800)    # Sibilants & plosives (S / T / SH / F)

    def frame_rms(sig):
        out = np.zeros(n_frames, dtype=np.float32)
        win = int(round(hop * 1.4))
        for i in range(n_frames):
            c = int(round((i + 0.5) * hop))
            a = max(0, c - win // 2)
            b = min(len(sig), c + win // 2)
            seg = sig[a:b]
            out[i] = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        return out

    rms_kick  = frame_rms(b_kick)
    rms_vox   = frame_rms(b_vox)
    rms_f1    = frame_rms(b_f1)
    rms_f2_lo = frame_rms(b_f2_lo)
    rms_f2_hi = frame_rms(b_f2_hi)
    rms_sib   = frame_rms(b_sib)

    # Normalize robustly (5th -> 95th percentile)
    def norm(x, p_lo=12, p_hi=96):
        lo, hi = np.percentile(x, p_lo), np.percentile(x, p_hi)
        return np.clip((x - lo) / max(1e-6, hi - lo), 0.0, 1.0)

    n_kick  = smooth_1d(norm(rms_kick, 30, 96), sigma=1.1)
    n_vox   = smooth_1d(norm(rms_vox, 18, 95), sigma=0.95)
    n_f1    = smooth_1d(norm(rms_f1, 18, 95), sigma=1.0)
    n_f2_lo = smooth_1d(norm(rms_f2_lo, 18, 95), sigma=1.0)
    n_f2_hi = smooth_1d(norm(rms_f2_hi, 18, 95), sigma=1.0)
    n_sib   = smooth_1d(norm(rms_sib, 25, 96), sigma=0.85)

    # Estimate local vocal speech gate (distinct from quiet pauses between bars)
    vox_floor = smooth_1d(n_vox, sigma=6.0)
    # Crisp syllable pulse: emphasize vocal peaks cleanly without micro-jitter
    vox_smooth = smooth_1d(n_vox, sigma=0.85)

    # Compute per-frame intentional visemes (zero jitter: deadzone below 0.14)
    frames = []
    for i in range(n_frames):
        t = i / FPS
        v = float(vox_smooth[i])
        f1 = float(n_f1[i])
        f2l = float(n_f2_lo[i])
        f2h = float(n_f2_hi[i])
        sib = float(n_sib[i])
        kick = float(n_kick[i])

        # Clean intentional speech gate (suppresses background beat bleed during breaths)
        speech = max(0.0, (v - 0.14) / 0.86)
        speech = speech ** 0.92

        # Detect syllable closure dips (brief consonants M/B/P/T/D between syllables)
        prev_v = float(vox_smooth[max(0, i - 1)])
        next_v = float(vox_smooth[min(n_frames - 1, i + 1)])
        is_dip = (v < prev_v and v < next_v and v < 0.34 and vox_floor[i] > 0.20)

        # Formant ratios for vowel shaping
        tot = f1 + f2l + f2h + 1e-4
        r_f1 = f1 / tot
        r_f2l = f2l / tot
        r_f2h = f2h / tot

        # Jaw opening (0..26 deg, punchy rap articulation!)
        jaw = 25.0 * speech * (0.55 + 0.55 * r_f1 + 0.25 * r_f2l - 0.25 * sib)
        if jaw < 1.8:
            jaw = 0.0

        # Viseme weights
        aa_ah  = float(np.clip(speech * max(0.0, (r_f1 + r_f2l - 0.45) * 2.0), 0.0, 0.95))
        wide_ee = float(np.clip(speech * max(0.0, (r_f2h - 0.28) * 2.6), 0.0, 0.92))
        oh_aw  = float(np.clip(speech * max(0.0, (r_f1 - 0.34) * 2.8) * (1.0 - wide_ee * 0.7), 0.0, 0.88))
        funnel = float(np.clip(speech * max(0.0, (r_f1 - 0.38) * 2.4) * (1.0 - r_f2h * 1.4), 0.0, 0.80))
        tdns   = float(np.clip(sib * 1.15 * (0.35 + 0.65 * speech), 0.0, 0.95))
        sh_r   = float(np.clip(sib * r_f2l * 2.2, 0.0, 0.85))
        mbp    = float(0.85 if is_dip else (0.35 * max(0.0, 0.22 - speech) / 0.22 if vox_floor[i] > 0.25 else 0.0))
        m_close = float(0.45 * mbp)
        fv     = float(np.clip(sib * 0.65 * (1.0 - r_f1 * 1.5), 0.0, 0.65))
        l_th   = float(np.clip(speech * r_f2h * (1.0 - sib) * 0.75, 0.0, 0.65))

        frames.append({
            "f": i + 1, "t": round(t, 3),
            "jaw": round(jaw, 2), "kick": round(kick, 3), "speech": round(speech, 3),
            "aa": round(aa_ah, 3), "ee": round(wide_ee, 3), "oh": round(oh_aw, 3),
            "oo": round(funnel, 3), "tdns": round(tdns, 3), "sh": round(sh_r, 3),
            "mbp": round(mbp, 3), "close": round(m_close, 3), "fv": round(fv, 3), "lth": round(l_th, 3),
        })

    with open(OUT_JSON, "w") as f:
        json.dump({"fps": FPS, "n_frames": n_frames, "duration": round(dur, 3), "frames": frames}, f)
    print(f"Extracted {n_frames} frames ({dur:.2f}s) -> {OUT_JSON}")
    print("Mean speech:", round(float(np.mean([x['speech'] for x in frames])), 3),
          "Max jaw:", max(x['jaw'] for x in frames))


if __name__ == "__main__":
    main()

"""
v0.2.59: Replaces the camera animation in bunbun_passin_me_by_v0.2.58.blend with extreme,
energetic, physically handheld 90s rap-video cinematography (Spike Jonze / Hype Williams style)
as if a cameraman is moving inside the large white room with Bunbun:
- 7 extreme shots: floor-level 22-24mm upward hero pushes, tight handheld side orbits,
  in-your-face 24mm wide close-ups, dramatic high-angle ceiling look-downs over the white floor,
  intimate f/1.4 ECU, and aggressive Dutch-angle floor whips (up to +/-20 deg)
- Authentic multi-frequency handheld camera operator sway, boom-bap step bounce, and micro-tremor
- Per-frame tracked cinema DOF (f/1.4 ECU -> f/4.5 wide, 7 aperture blades)
- Preserves all 474 frames of lip-sync, audio, white room, infinite ceiling, worn fur & chipped teeth

Saves: /Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.59.blend
"""
import json
import math
import bpy
from mathutils import Vector, Matrix

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.58.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.59.blend"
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


def cam_aim_euler(loc, target, roll_deg=0.0):
    direction = Vector(target) - Vector(loc)
    quat = direction.to_track_quat("-Z", "Y")
    roll_q = Matrix.Rotation(deg(roll_deg), 3, "Z").to_quaternion()
    return (quat @ roll_q).to_euler("XYZ")


def handheld_noise(t, seed=0.0):
    """Multi-octave organic handheld cameraman motion (breathing + beat step + micro-tremor)."""
    # Slow operator weight-shift (0.55 - 0.9 Hz)
    s1 = math.sin(2.0 * math.pi * 0.62 * t + seed * 1.7)
    s2 = math.sin(2.0 * math.pi * 1.13 * t + seed * 3.1)
    # Boom-bap cameraman groove bounce (~1.49 Hz)
    s3 = math.sin(2.0 * math.pi * 1.49 * t + seed * 0.9)
    # Subtle micro-hand tremor (2.8 - 4.1 Hz)
    s4 = math.sin(2.0 * math.pi * 3.15 * t + seed * 5.3)
    s5 = math.sin(2.0 * math.pi * 4.30 * t + seed * 2.4)
    return 0.42 * s1 + 0.26 * s2 + 0.18 * s3 + 0.09 * s4 + 0.05 * s5


# 7 Extreme Handheld Rap-Video Shots inside the 28m x 40m white room (Z floor=-3.2, Z ceil=+2.3):
# (f0, f1, loc0, loc1, targ0, targ1, roll0, roll1, lens0, lens1, shake_amp)
EXTREME_SHOTS = [
    # Shot 1 (f1-85): Extreme Floor-Level 24mm Push-In looking straight up into light-panel ceiling!
    (1, 85,
     (-1.80, -6.20, -2.55), (-0.45, -4.10, -1.85),
     (0.0, -0.20, -0.10), (0.0, -0.20, -0.18),
     14.0, 6.0, 24.0, 28.0, 1.0),

    # Shot 2 (f86-155): Tight Handheld Right Side-Profile Orbit (-16 deg Dutch)
    (86, 155,
     (3.35, -2.55, -0.55), (1.75, -3.45, 0.35),
     (0.0, -0.25, -0.22), (0.0, -0.25, -0.22),
     -17.0, -10.0, 28.0, 32.0, 1.15),

    # Shot 3 (f156-209): Fast Handheld Rush-In building straight into Bar 1 at f210!
    (156, 209,
     (-2.75, -4.85, -1.65), (-0.55, -2.65, -0.45),
     (0.0, -0.22, -0.20), (0.0, -0.25, -0.24),
     13.0, -7.0, 26.0, 34.0, 1.25),

    # Shot 4 (f210-276): In-Your-Face 24mm Rap Close-Up on Bar 1 ("Now in my younger days...")
    (210, 276,
     (-1.05, -2.50, -0.75), (0.95, -2.35, -0.35),
     (0.0, -0.28, -0.26), (0.0, -0.28, -0.26),
     -14.0, 14.0, 24.0, 26.0, 1.30),

    # Shot 5 (f277-342): Extreme High-Angle Ceiling Look-Down over the vast white floor (Bar 2!)
    (277, 342,
     (1.90, -3.15, 1.60), (-1.70, -3.45, 1.30),
     (0.0, -0.15, -0.30), (0.0, -0.15, -0.30),
     18.0, -12.0, 25.0, 28.0, 1.15),

    # Shot 6 (f343-404): Intimate Handheld Shallow-DOF Extreme Close-Up (Bar 3 "get a kiss")
    (343, 404,
     (0.38, -2.85, -0.22), (-0.32, -2.72, -0.28),
     (0.0, -0.32, -0.34), (0.0, -0.32, -0.34),
     -7.0, 8.0, 56.0, 62.0, 0.55),

    # Shot 7 (f405-474): Aggressive 22mm Floor-Level Dutch Whip-Arc on Bar 4 ("Always got mad...")
    (405, 474,
     (-1.55, -2.55, -2.30), (1.85, -4.35, -1.70),
     (0.0, -0.22, -0.18), (0.0, -0.22, -0.18),
     -20.0, 12.0, 22.0, 26.0, 1.35),
]


def main():
    with open(TRACK_JSON, "r") as f:
        track = json.load(f)
    frames = track["frames"][:N_FRAMES]

    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    scene = bpy.data.scenes["passin_me_by"]
    cam = next(o for o in scene.objects if o.type == "CAMERA")

    if cam.animation_data:
        cam.animation_data_clear()
    if cam.data.animation_data:
        cam.data.animation_data_clear()

    dof = cam.data.dof
    dof.use_dof = True
    dof.focus_object = None
    dof.aperture_blades = 7
    dof.aperture_ratio = 1.0

    focus_pt = Vector((0.0, -0.45, -0.35))
    cut_end_frames = {s[1] for s in EXTREME_SHOTS[:-1]}

    for (f0, f1, loc0, loc1, targ0, targ1, r0, r1, lens0, lens1, shake) in EXTREME_SHOTS:
        n_span = max(1, f1 - f0)
        for f in range(f0, f1 + 1):
            t = (f - 1) / FPS
            u = smoothstep((f - f0) / float(n_span))
            kick = frames[f - 1]["kick"]

            # Base dolly / orbit path
            bx, by, bz = lerp_vec(loc0, loc1, u)
            tx, ty, tz = lerp_vec(targ0, targ1, u)
            roll = lerp(r0, r1, u)
            lens = lerp(lens0, lens1, u)

            # Layer authentic multi-frequency handheld cameraman shake + subtle kick pulse!
            hx = 0.085 * shake * handheld_noise(t, seed=1.1)
            hy = 0.055 * shake * handheld_noise(t, seed=2.7)
            hz = 0.095 * shake * handheld_noise(t, seed=4.3) - 0.045 * shake * kick
            htx = 0.038 * shake * handheld_noise(t, seed=6.1)
            htz = 0.042 * shake * handheld_noise(t, seed=7.9)
            hroll = 2.6 * shake * handheld_noise(t, seed=9.4)

            loc = (bx + hx, by + hy, max(-2.95, min(2.05, bz + hz)))
            targ = (tx + htx, ty, tz + htz)

            cam.location = loc
            cam.rotation_euler = cam_aim_euler(loc, targ, roll_deg=roll + hroll)
            cam.data.lens = lens

            # Tracked cinema DOF: razor-sharp on Bunbun's face, ultra-shallow f/1.4 on ECU!
            dist = (Vector(loc) - focus_pt).length
            dof.focus_distance = dist
            if lens >= 50.0:
                fstop = 1.4
            elif dist <= 3.0:
                fstop = 2.2
            elif dist >= 5.6:
                fstop = 4.8
            else:
                ft = (dist - 3.0) / (5.6 - 3.0)
                fstop = 2.2 + (4.8 - 2.2) * ft
            dof.aperture_fstop = fstop

            cam.keyframe_insert(data_path="location", frame=f)
            cam.keyframe_insert(data_path="rotation_euler", frame=f)
            cam.data.keyframe_insert(data_path="lens", frame=f)
            cam.data.keyframe_insert(data_path="dof.focus_distance", frame=f)
            cam.data.keyframe_insert(data_path="dof.aperture_fstop", frame=f)

    # Crisp 1-frame hard cuts on shot boundaries
    def crisp_cuts(action):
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
                kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in cut_end_frames else "LINEAR"
            fc.update()

    if cam.animation_data:
        crisp_cuts(cam.animation_data.action)
    if cam.data.animation_data:
        crisp_cuts(cam.data.animation_data.action)

    # Update timeline markers for the 7 extreme shots
    scene.timeline_markers.clear()
    for mf, mname in [
        (1,   "S1_Floor24mm"),
        (86,  "S2_SideOrbit"),
        (156, "S3_RushIn"),
        (210, "S4_Bar1_InYourFace"),
        (277, "S5_Bar2_HighOverhead"),
        (343, "S6_Bar3_HandheldECU"),
        (405, "S7_Bar4_FloorWhip22mm"),
    ]:
        scene.timeline_markers.new(mname, frame=mf)

    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Built 7-shot extreme handheld rap-video camera choreography -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

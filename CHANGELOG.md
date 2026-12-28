# Changelog

## [2.0.10] - 2026-12-27
### Changed
- **Wrap-Around God Rays & Cinema Compositor**: Pulled `GodRay_Back_Spot` closer (`1.35 m`, `142°`, `28,000 W`, `0.15 m` radius), shifted `Bunbun_Volumetric_Haze` forward (`Y = -0.75`, `Anisotropy = 0.92`), boosted backlit fur/wool rim sheen, switched to `AgX - Medium High Contrast`, added `Bun_GodRay_Comp` (`Fog Glow` halation → `Color Balance` cinema split grade → subtle `Lens Distortion` chromatic aberration → soft optical vignette → animated 4D 35mm film grain), lifted `Fill_Softbox_R` (`204 W`), and enabled light Cycles motion blur (`shutter = 0.35`).
- **Backlight Stability (`GodRay_Back_Spot`)**: Replaced baked Euler rotation keyframes (which caused `±π` gimbal flips at frame 641 and 7 other crossings) with a live `TRACK_TO` (`Track_Bun_Head`) constraint aimed at `Bunbun_Rig -> Head`, keeping the spinning volumetric god-ray backlight locked behind Bun on every frame.
- **Hero Ending Pullback (`f627 → f775`)**: Added a slow 148-frame ease-in-out camera pullback from close-up to centered full-view 9:16 framing (`(0.00, -9.15, 0.05)`, `65 mm`), keeping Bun sharp in focus (`dof.focus_distance` synced) and locking the camera still from `f775` through the end of the timeline.
- **Workspace & Asset Sync**: Reorganized project into `_3dbun` (`scenes/`, `rigs/`), synced `bun_rig_v2.0.10.blend` and `bun_self_care_v2.0.10.blend` with full HQ Cycles 32-sample settings (`1080×1920`, H.264 + AAC).

All notable versions of the **Bun** 3D Head Model & Rig follow [Semantic Versioning](https://semver.org/):
`bun_rig_v<MAJOR>.<MINOR>.<PATCH>.blend`

## [2.0.0] - 2026-12-26
### Major Photorealism, 2-Ply Knitted Ski Mask & Volumetric Stage Release (`bun_rig_v2.0.0.blend` & `bun_self_care_v2.0.0.blend`)
- **Pure-Quad Head, Grounded Tongue & Canine Nose**:
  - Polished animation-standard quad topology with integrated nose mesh, sculpted canine philtrum split & curved comma nostril slits, grounded 3-bone tongue (zero mesh penetration), +20% elongated ears, and seamless `MouthDepthGrad` mouth-interior shading.
- **2-Ply Braided Wool Ski Mask (`GN_Bunbun_KnitMask`)**:
  - Procedural Geometry Nodes 2-ply helically twisted deep jet-black wool weave (`162k` verts, zero back UV seam via dual-wrap `Sample UV Surface`, closed crown point, organic per-stitch tension jitter).
  - Tighter form-fitting silhouette with trimmed under-mask pink fur (zero yarn piercing) and **hole-centered pink fur wisps** (`8,823` fine strands emerging strictly from open weave holes in organic patches).
  - Native Cycles hair-curve wool micro-fuzz, surface-welded fray locked to the live post-`CorrectiveSmooth` UV frame, 28-pass soft-knit weight diffusion, and live edge-length & short-stub guards audited across all `875` frames.
- **Photoreal Face Materials**:
  - Soft matte-satin darker mottled cobblestone dog nose, slightly rounder glossy pupils (`1.35:1`) with subtle deep-espresso iris rim, wet tear-film sclera, wet papillae tongue, translucent enamel teeth (`IOR 1.62`), and translucent keratin whiskers (`IOR 1.55`).
- ***Self Care* Performance & Volumetric Ice-Blue God-Rays Stage**:
  - Demucs vocal isolation + Torchaudio `MMS_FA` phoneme lip-sync (`f14–f888`, `875` frames @ 24fps), beat-locked head nods, relaxed-awake `+78°` upper eyelids, soulful eyes-closed *"beeeee"* tilt-back (`f575–f611`), direct camera eye contact on Bar 1, Bar 3, and extreme close-ups, and handheld single-take 9:16 camera.
  - Toggleable `Volumetric_Backlight_Stage` with bounded spherical-falloff haze (`Anisotropy = 0.78`), camera-opposite radial-gobo ice-blue backlight, and volume-isolated readable front face fill.

## [0.2.1] - 2026-12-22
### Forward-Sealed Lower Lip Over Locked `NewTeeth` (`bunbun_meshy_rig_v0.2.1.blend`)
- **Locked `NewTeeth` Position**: Restored `NewTeeth` to its exact locked upper-gum placement `(0.0, -0.523, -0.742)`.
- **Forward Bottom Lip & Chin**: Projected the bottom lip rim and plump chin pad smoothly forward (`-Y`) to meet the front edge of the upper white muzzle, completely hiding `NewTeeth` behind the closed lower lip with zero underbite gap.
- **Re-aligned Lower Lip & Chin Bones**: Moved `Lip_Lower_C/L/R` and `Chin` bones forward to match the new closed lip profile.

## [0.2.0] - 2026-12-22
### Fully Closed Default Mouth Rest Pose (`bunbun_meshy_rig_v0.2.0.blend`)
- **Closed Default Rest Pose**: Raised the bottom jaw, lower lip, and chin cleanly up against the underside of the white muzzle so the default rest pose (`Jaw = 0°`) is a smooth, fully closed mouth with zero dark gap.
- **Front Teeth Tucked Inside**: Positioned `NewTeeth` cleanly inside behind the closed lips (`frontmost Y = -0.517`, `lowest Z = -0.699`, still rigidly parented to `Head`), staying hidden when closed and appearing naturally when `Jaw` opens.
- **Updated Lower-Jaw Rig & Shape Keys**: Re-aligned `Lip_Lower_C/L/R` and `Chin` bones, updated lower-jaw vertex weights for smooth opening, and rebuilt all 5 expression shape keys (`mouthClose`, `mouthFunnel`, `mouthWideEE`, `mouthF_V`, `eyeSquintBelt`) on top of the closed-mouth Basis.

## [0.1.0] - 2026-12-22
### Initial Versioned Release (`bunbun_meshy_rig_v0.1.0.blend`)
- **Pure-Quad Retopology**: Watertight, simplified `21,430`-quad mesh (`0` open edges, Shrinkwrap-locked to `MeshyBunBun` sculpt) with smoothed head sides and rounded white muzzle profile.
- **Symmetric Upright Ears**: Exact X-mirrored upright left & right ears (20% thinner front-to-back) with mirrored cream inner-ear pockets and pink plush outer rims.
- **Dedicated Facial Parts**:
  - Custom `NewTeeth` attached rigidly to `Head` bone over an unobstructed, evenly-distributed 4-ring concave dark mouth bowl with a dusty-rose satin `Bunbun_Inner_Lip` rim.
  - Independent high-definition sculpted `Bunbun_Nose` (curved nostrils, pebbled satin-pink micro-bump + AO shading) parented to `Nose` bone.
  - Concentric zero-clipping `Bunbun_EyeSocket_L/R` assemblies with 64-segment smooth oval pupils, white sclera, and thin tucked hugging eyelids.
  - 6 capped, tapered matte-black Bezier whiskers (`Bunbun_Whisker_L/R_0..2`).
- **3-Region Color-Blocked Plush Cycles Fur**: `Fur_Pink_Head` (`0.030`), `Fur_Cream_Ears`, and dense velvety `Fur_White_Muzzle` (`~185k` strands, `0.017`) with eye-rim & nose-edge length tapers and `0.0` hair inside the mouth.
- **41-Bone Facial & Orbital Rig + 5 Expression Shape Keys** (0 keyframes):
  - 8 orbital rim skin bones (`Orbital_Upper/Lower/Inner/Outer_L/R`), 12 eye/eyelid/brow bones, 12 mouth/lip/chin/cheek/nose bones, 6 symmetric 3-tier ear bones (`Ear_L/R_01..03`), plus `Head`.
  - Shape keys: `mouthClose`, `mouthFunnel`, `mouthWideEE`, `mouthF_V`, `eyeSquintBelt`.

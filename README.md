# Bun — 3D Head Model, Facial Rig & Volumetric Performance (`bunmodel`)

Production 3D floating head model, photoreal Cycles fur & shaders, Geometry Nodes 2-ply knitted ski mask, Demucs + `MMS_FA` phoneme lip-sync pipeline, and volumetric backlight stage for **Bun** (Blender 5.3+ Cycles).

![Bun v2.0.0 Volumetric Ice-Blue Backlight Hero](docs/v2.0.0_hero_volumetric.png)

## Current Release — `v2.0.0`

- **Version**: `v2.0.0`
- **Clean Master Rig**: `bun_rig_v2.0.0.blend` — Animation-ready rig with 0 keyframes, relaxed-awake default eyelids (`+78°`), pure-quad watertight head + integrated sculpted dog nose, grounded 3-bone tongue, 2-ply braided wool ski mask, and toggleable volumetric backlight stage.
- **Production Scene (*Self Care*)**: `bun_self_care_v2.0.0.blend` — Complete `875`-frame (`f14–f888`, 36.5s @ 24fps, 1080×1920 9:16 portrait) Cycles Metal GPU music-video performance with phoneme-aligned lip-sync, beat-locked head nods, soulful eyes-closed *"beeeee"* tilt-back, direct camera eye contact, dynamic handheld single-take camera, and volumetric ice-blue god rays.

## Key Features (`v2.0.0`)

- **Anatomy & Rig**:
  - 100% pure-quad retopologized head with integrated sculpted canine nose (vertical philtrum split + comma nostril slits), +20% elongated upright ears with 2-frame lagged bounce, and seamless fur-to-mouth `MouthDepthGrad` transition.
  - Grounded 3-bone articulated tongue, slightly irregular chipped enamel teeth anchored cleanly behind the upper lip, follicle-locked forward whiskers, and 10 phoneme viseme shape keys.
  - Relaxed-awake default upper eyelids (`+78°`), full `+152°` blinks, and toggleable `DAMPED_TRACK` camera eye-contact constraints (`Eye_L` / `Eye_R`).
- **Photoreal Cycles Materials**:
  - **Fur**: 3-region color-blocked Cycles hair (`10,000` pink head strands, dense velvety white muzzle, cream inner ears, zero hair inside the mouth).
  - **2-Ply Knitted Wool Ski Mask (`Bunbun_SkiMask_Col`)**: Procedural Geometry Nodes 2-ply braided deep jet-black wool with closed crown point, organic stitch jitter, native Cycles hair-curve wool fuzz, surface-welded fray, hole-centered pink fur wisps (zero yarn piercing), soft-knit `CorrectiveSmooth` stretch, and live edge-length & short-stub guards (verified across all 875 frames).
  - **Face Details**: Soft matte-satin mottled cobblestone dog nose, rounder glossy wet pupils with subtle deep-espresso iris fibers, warm ivory tear-film sclera, wet papillae tongue, translucent enamel teeth (`IOR 1.62`), and translucent keratin whiskers (`IOR 1.55`).
- **Volumetric Ice-Blue God-Rays Stage (`Volumetric_Backlight_Stage`)**:
  - Bounded `Principled Volume` haze with spherical falloff and high forward scattering (`Anisotropy = 0.78`, `Volume Bounces = 0`).
  - Camera-opposite tight-radius ice-blue `SPOT` light with radial-streak gobo casting dynamic 3D god rays around Bun's ears, paired with volume-isolated front face fill (`visible_volume_scatter = False`).

## Versioning Convention

Releases follow Semantic Versioning (`MAJOR.MINOR.PATCH`):
- Clean Rig: `bun_rig_v<MAJOR>.<MINOR>.<PATCH>.blend`
- Production Scene: `bun_<song>_v<MAJOR>.<MINOR>.<PATCH>.blend`
- Version Tracker: `VERSION`
- Release Notes: `CHANGELOG.md`
- Git Tag: `v<MAJOR>.<MINOR>.<PATCH>`

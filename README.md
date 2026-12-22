# Bunbun 3D Head Model & Facial Rig (`bunmodel`)

Production 3D floating head model, color-blocked plush Cycles fur, and 41-bone facial/orbital/ear rig for **Bunbun** (Blender 5.3+).

## Current Release

- **Version**: `v0.2.1`
- **Blend File**: `bunbun_meshy_rig_v0.2.1.blend` (0 keyframes, fully closed default mouth with forward-sealed lower lip hiding locked `NewTeeth`, pure-quad watertight mesh, 41 bones + 5 expression shape keys)

![Bunbun v0.2.0 Closed Rest vs Open Jaw](docs/v0.2.0_closed_vs_open.png)

## Versioning Convention

Every release is saved using Semantic Versioning (`MAJOR.MINOR.PATCH`):
- Filename: `bunbun_meshy_rig_v<MAJOR>.<MINOR>.<PATCH>.blend`
- Version tracker: `VERSION`
- Release notes: `CHANGELOG.md`
- Git tag: `v<MAJOR>.<MINOR>.<PATCH>`

## Key Scripts

- `build_meshy_bunbun_rig.py` — Pure-quad retopology, color-blocking, fur & rig generator
- `render_all_8_expressions.py` — 8-expression verification renderer
- `extract_mediapipe_mocap.py` & `apply_mocap_to_blender.py` — MediaPipe video-to-Blender facial mocap pipeline

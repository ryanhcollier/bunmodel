# Changelog

All notable versions of the Bunbun 3D Head Model & Rig follow [Semantic Versioning](https://semver.org/):
`bunbun_meshy_rig_v<MAJOR>.<MINOR>.<PATCH>.blend`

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

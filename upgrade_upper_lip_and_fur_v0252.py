"""
v0.2.52:
1. Smooths the lower edge of the upper muzzle / nose area into two clean, symmetrical
   rounded bunny lobes with a soft upward center philtrum notch above the teeth
   (eliminating the lumpy center bulge and jagged side notches).
2. Removes ALL stray pink hairs (`Fur_Pink_Density = 0.0`) across the entire white muzzle,
   nose area, upper lip rim, and inside of the mouth.
3. Removes ALL stray white hairs (`Fur_White_Density = 0.0`) from inside the mouth cavity
   and inner lip underside so the nose/muzzle area has ONLY clean white fur outside and
   zero hair inside the mouth.

Saves:
- Master rig (0 keyframes): /Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.52.blend
- Dual-scene project (Scene + darkness): /Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.53.blend
"""
import math
import bpy
import bmesh
from mathutils import Vector

MASTER_IN = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.51.blend"
MASTER_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.52.blend"
ANIM_IN = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.52.blend"
ANIM_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.53.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def bunny_lip_z_target(ax):
    """Smooth twin-curved bunny upper lip: center notch at ax=0 (-0.660),
    two soft rounded lobes lowest at ax=0.125 (-0.708), rising cleanly to corners at ax=0.24 (-0.658)."""
    u = min(1.0, ax / 0.245)
    lobe = math.sin(u * math.pi)
    return -0.660 - 0.048 * (lobe ** 1.15)


def clean_head_lip_and_fur(head):
    mesh = head.data
    sks = mesh.shape_keys.key_blocks
    basis = sks["Basis"]
    n_verts = len(basis.data)

    # Read vertex groups & attributes
    vg_jaw = head.vertex_groups.get("Jaw")
    vg_pink = head.vertex_groups.get("Fur_Pink_Density")
    vg_white = head.vertex_groups.get("Fur_White_Density")

    jaw_w = [0.0] * n_verts
    if vg_jaw:
        for i in range(n_verts):
            try:
                jaw_w[i] = vg_jaw.weight(i)
            except RuntimeError:
                jaw_w[i] = 0.0

    def read_attr(name):
        a = mesh.attributes.get(name)
        vals = [0.0] * n_verts
        if a and len(a.data) == n_verts:
            for i, d in enumerate(a.data):
                vals[i] = d.value
        return vals

    dm_vals = read_attr("DarkMouthMask")
    il_vals = read_attr("InnerLipMask")
    mz_vals = read_attr("MuzzleMask")

    # ------------------------------------------------------------------
    # 1. Smooth upper-lip / lower-muzzle rim into two clean curved lobes
    # ------------------------------------------------------------------
    orig_cos = [v.co.copy() for v in basis.data]
    new_cos = [v.co.copy() for v in basis.data]

    # Build vertex adjacency
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    adj = [[] for _ in range(n_verts)]
    for e in bm.edges:
        a, b = e.verts[0].index, e.verts[1].index
        adj[a].append(b)
        adj[b].append(a)
    bm.free()

    # Identify upper-lip / lower-muzzle rim vertices (owned by Head, not Jaw)
    lip_rim_set = set()
    for i, co in enumerate(orig_cos):
        if jaw_w[i] > 0.15:
            continue
        ax = abs(co.x)
        if ax < 0.255 and co.y < -0.48 and -0.755 < co.z < -0.595:
            lip_rim_set.add(i)
            zt = bunny_lip_z_target(ax)
            # Lift any lumpy protrusion hanging below the clean twin-curved lip line
            if co.z < zt:
                # Blend smoothly so front rim aligns cleanly to zt
                front_f = smoothstep(-0.48, -0.56, co.y)
                new_cos[i].z = co.z + (zt - co.z) * (0.85 * front_f + 0.15)
            # Also gently pull center notch (ax < 0.045) slightly up & smooth
            if ax < 0.048 and co.y < -0.54 and co.z < -0.648:
                center_f = (1.0 - smoothstep(0.015, 0.048, ax)) * smoothstep(-0.54, -0.59, co.y)
                target_notch = max(new_cos[i].z, -0.660)
                new_cos[i].z = new_cos[i].z + (target_notch - new_cos[i].z) * center_f

    # 8 passes of smooth tangential/Laplacian relaxation on the upper-lip rim
    for _ in range(8):
        step_cos = [c.copy() for c in new_cos]
        for i in lip_rim_set:
            if not adj[i]:
                continue
            avg = Vector((0.0, 0.0, 0.0))
            for nb in adj[i]:
                avg += new_cos[nb]
            avg /= len(adj[i])
            # Stronger smoothing right along the lower rim, tapering smoothly upward toward the nose
            co = new_cos[i]
            rim_band = (1.0 - smoothstep(-0.645, -0.595, co.z)) * smoothstep(-0.48, -0.54, co.y)
            fac = 0.50 * rim_band
            if fac > 0.01:
                step_cos[i] = co.lerp(avg, fac)
                # Keep front surface cleanly above twin-curve floor
                zt = bunny_lip_z_target(abs(step_cos[i].x))
                if step_cos[i].z < zt - 0.004 and step_cos[i].y < -0.53:
                    step_cos[i].z = step_cos[i].z * 0.4 + zt * 0.6
        new_cos = step_cos

    # Propagate exact Basis delta to mesh.vertices and all shape keys
    deltas = [new_cos[i] - orig_cos[i] for i in range(n_verts)]
    moved_count = sum(1 for d in deltas if d.length > 1e-5)
    for i in range(n_verts):
        if deltas[i].length > 1e-6:
            basis.data[i].co = new_cos[i]
            mesh.vertices[i].co = new_cos[i]
            for kb in sks:
                if kb.name != "Basis":
                    kb.data[i].co = kb.data[i].co + deltas[i]

    # ------------------------------------------------------------------
    # 2. Strictly clean Fur_Pink_Density and Fur_White_Density
    #    - ZERO pink hairs anywhere on white muzzle (where white fur exists) or inside mouth
    #    - ZERO white hairs inside mouth cavity
    #    - 100% preserve lush pink fur on outer chin, lower jaw, and cheeks!
    # ------------------------------------------------------------------
    pink_cleared = 0
    white_cleared = 0
    for i in range(n_verts):
        co = new_cos[i]
        ax = abs(co.x)

        # Read current white fur weight
        try:
            cur_white = vg_white.weight(i) if vg_white else 0.0
        except RuntimeError:
            cur_white = 0.0

        # Strictly inside mouth cavity / inner lip (never outer chin/cheeks!)
        in_mouth = (dm_vals[i] > 0.08) or (il_vals[i] > 0.20)

        # Strictly inside white muzzle / nose zone (where MuzzleMask is white or white fur grows)
        in_white_muzzle = (mz_vals[i] > 0.30) or (cur_white > 0.05)

        if vg_pink and (in_mouth or in_white_muzzle):
            try:
                old_w = vg_pink.weight(i)
            except RuntimeError:
                old_w = 0.0
            if old_w > 0.0:
                vg_pink.add([i], 0.0, "REPLACE")
                pink_cleared += 1

        if vg_white and in_mouth:
            if cur_white > 0.0:
                vg_white.add([i], 0.0, "REPLACE")
                white_cleared += 1

    mesh.update()
    print(f"{head.name}: smoothed {moved_count} upper-lip verts | cleared {pink_cleared} stray pink fur verts | cleared {white_cleared} inner-mouth white fur verts")


def main():
    # 1. Master Rig -> bunbun_meshy_rig_v0.2.52.blend (0 keyframes)
    bpy.ops.wm.open_mainfile(filepath=MASTER_IN)
    head = bpy.data.objects["Bunbun_Head"]
    clean_head_lip_and_fur(head)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_OUT)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.52\n")
    print(f"Saved master rig -> {MASTER_OUT}")

    # 2. Dual-Scene Project -> bunbun_darkness_v0.2.53.blend
    bpy.ops.wm.open_mainfile(filepath=ANIM_IN)
    for sc in bpy.data.scenes:
        sc_head = next((o for o in sc.objects if o.name.startswith("Bunbun_Head")), None)
        if sc_head:
            clean_head_lip_and_fur(sc_head)
    bpy.ops.wm.save_as_mainfile(filepath=ANIM_OUT)
    print(f"Saved dual-scene project -> {ANIM_OUT}")


if __name__ == "__main__":
    main()

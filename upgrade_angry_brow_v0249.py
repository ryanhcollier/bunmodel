"""
v0.2.49: Adds sculpted `browAngryScowl` shape key on Bunbun_Head (master rig, 0 keyframes)
so angry expressions feature dramatic V-angled top brow ridges (`\\ /`) that descend sharply
toward the nose bridge, curve cleanly around the inner eye corners, and hug tightly above
the diagonally tilted upper eyelids without clipping the eyeballs.
"""
import math
import bpy
import bmesh
from mathutils import Vector

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.48.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.49.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    head = bpy.data.objects["Bunbun_Head"]
    mesh = head.data
    sks = mesh.shape_keys.key_blocks
    basis = sks["Basis"]

    # Remove existing browAngryScowl if re-running
    if "browAngryScowl" in sks:
        head.shape_key_remove(sks["browAngryScowl"])

    sk = head.shape_key_add(name="browAngryScowl", from_mix=False)
    sk.value = 0.0

    n_verts = len(basis.data)
    deltas = [Vector((0.0, 0.0, 0.0)) for _ in range(n_verts)]

    # Build dramatic V-angled top brow & inner-eye-corner scowl delta field
    for i, bv in enumerate(basis.data):
        co = bv.co
        x, y, z = co.x, co.y, co.z
        ax = abs(x)
        sx = 1.0 if x >= 0.0 else -1.0

        # Front face mask (only affect front brow / eye-socket / upper-bridge region)
        front_w = smoothstep(-0.24, -0.34, y)
        if front_w <= 0.001:
            continue

        # Vertical envelope covering upper eye socket, brow ridge, forehead transition, and inner corner
        z_bot = smoothstep(-0.34, -0.22, z)
        z_top = 1.0 - smoothstep(-0.02, 0.22, z)
        z_w = z_bot * z_top
        if z_w <= 0.001:
            continue

        # Horizontal envelope: strongest at inner brow / glabella (ax ~ 0.06..0.19),
        # tapering cleanly to zero near outer eye edge (ax ~ 0.30) and lifting slightly at outer brow (ax ~ 0.32..0.40)
        # 1) Main diagonal downward drop (strongest at inner brow ax=0.08..0.16, tapering linearly across eye to ax=0.30)
        inner_slope = 1.0 - smoothstep(0.11, 0.31, ax)
        # Focus the sharpest drop along the upper socket rim (z ~ -0.18 to -0.06)
        socket_band = smoothstep(-0.31, -0.18, z) * (1.0 - smoothstep(-0.04, 0.18, z))

        dz_down = -0.132 * inner_slope * socket_band * front_w

        # 2) Subtle outer brow flare UP to accentuate the diagonal \ / angle
        outer_flare = smoothstep(0.26, 0.33, ax) * (1.0 - smoothstep(0.37, 0.48, ax))
        outer_z = smoothstep(-0.20, -0.10, z) * (1.0 - smoothstep(-0.02, 0.14, z))
        dz_up = 0.024 * outer_flare * outer_z * front_w

        # 3) Forward brow overhang (-Y) so the lowered furry brow ridge clears the eyeball/eyelid cleanly
        #    and frames the angled upper eyelid right beneath it
        eye_arch_x = smoothstep(0.06, 0.13, ax) * (1.0 - smoothstep(0.25, 0.35, ax))
        eye_arch_z = smoothstep(-0.29, -0.17, z) * (1.0 - smoothstep(-0.05, 0.12, z))
        dy_fwd = -0.058 * eye_arch_x * eye_arch_z * front_w

        # 4) Inner eye corner wrap (curved blue hook around inner edge of eye: ax ~ 0.10..0.18, z ~ -0.31..-0.15)
        corner_x = smoothstep(0.07, 0.13, ax) * (1.0 - smoothstep(0.16, 0.22, ax))
        corner_z = smoothstep(-0.33, -0.25, z) * (1.0 - smoothstep(-0.16, -0.08, z))
        corner_w = corner_x * corner_z * front_w
        dx_corner = sx * 0.020 * corner_w      # gently hugs outward around inner iris/eye edge
        dy_corner = -0.028 * corner_w          # forward clearance over inner eyeball
        dz_corner = -0.025 * corner_w

        # 5) Knitted glabella furrow right between the brows (ax < 0.09)
        glab_x = 1.0 - smoothstep(0.02, 0.11, ax)
        glab_z = smoothstep(-0.28, -0.18, z) * (1.0 - smoothstep(-0.04, 0.14, z))
        glab_w = glab_x * glab_z * front_w
        dx_glab = -sx * 0.012 * glab_w         # pull slightly inward toward nose bridge
        dy_glab = 0.014 * glab_w               # subtle central crease recession (+Y = back)

        dx = dx_corner + dx_glab
        dy = dy_fwd + dy_corner + dy_glab
        dz = dz_down + dz_up + dz_corner

        deltas[i] = Vector((dx, dy, dz))

    # Build vertex adjacency and apply 4 passes of Laplacian smoothing on the delta field
    # so transitions into the forehead, cheeks, and nose bridge are silky-smooth
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    adj = [[] for _ in range(n_verts)]
    for e in bm.edges:
        a, b = e.verts[0].index, e.verts[1].index
        adj[a].append(b)
        adj[b].append(a)
    bm.free()

    for _ in range(4):
        new_deltas = [d.copy() for d in deltas]
        for i in range(n_verts):
            if not adj[i]:
                continue
            avg = Vector((0.0, 0.0, 0.0))
            for nb in adj[i]:
                avg += deltas[nb]
            avg /= len(adj[i])
            # Blend 45% toward neighbor average
            new_deltas[i] = deltas[i].lerp(avg, 0.45)
        deltas = new_deltas

    # Write final shape key positions
    for i, bv in enumerate(basis.data):
        sk.data[i].co = bv.co + deltas[i]

    # Ensure zero keyframes in master rig
    rig = bpy.data.objects["Bunbun_Rig"]
    if rig.animation_data:
        rig.animation_data_clear()
    if mesh.shape_keys and mesh.shape_keys.animation_data:
        mesh.shape_keys.animation_data_clear()

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.49\n")
    print(f"Saved master rig with browAngryScowl -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

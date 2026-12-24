"""
v0.2.54: Adds sculpted `winkSqueeze_L` shape key on Bunbun_Head so the left eye wink
dramatically brings the top furry eye-socket/brow down while pushing the lower eye rim,
cheek, and left side of the nose/muzzle up to meet it cleanly with zero eyeball clipping.

Applies to:
- Master rig (0 keyframes): bunbun_meshy_rig_v0.2.53.blend -> bunbun_meshy_rig_v0.2.54.blend
- Showcase file: bunbun_expressions_v0.2.54.blend
"""
import bpy
import bmesh
from mathutils import Vector

MASTER_IN = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.53.blend"
MASTER_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.54.blend"
SHOWCASE_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_expressions_v0.2.54.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def add_wink_squeeze(head):
    mesh = head.data
    sks = mesh.shape_keys.key_blocks
    basis = sks["Basis"]

    if "winkSqueeze_L" in sks:
        head.shape_key_remove(sks["winkSqueeze_L"])

    sk = head.shape_key_add(name="winkSqueeze_L", from_mix=False)
    sk.value = 0.0

    n_verts = len(basis.data)
    deltas = [Vector((0.0, 0.0, 0.0)) for _ in range(n_verts)]

    # Left eye center is roughly (-0.218, -0.318, -0.250), eye opening x in [-0.31, -0.13], z in [-0.37, -0.10]
    for i, bv in enumerate(basis.data):
        co = bv.co
        x, y, z = co.x, co.y, co.z

        # Front face mask (viewer's left / character's L side: x < 0.06)
        front_w = smoothstep(-0.22, -0.34, y)
        if front_w <= 0.001 or x > 0.08:
            continue

        # 1) Upper eye socket & brow coming WAY DOWN (mainly the top part coming down!)
        #    Centered over left eye x in [-0.36, -0.08], z in [-0.24, +0.08]
        up_x = smoothstep(-0.42, -0.29, x) * (1.0 - smoothstep(-0.14, -0.02, x))
        up_z = smoothstep(-0.26, -0.15, z) * (1.0 - smoothstep(-0.04, 0.16, z))
        up_w = up_x * up_z * front_w
        dz_down = -0.135 * up_w
        dy_up_fwd = -0.040 * up_w   # forward clearance over closed eyelid

        # 2) Lower eye rim & cheek directly under left eye RISING UP to meet the upper rim
        #    x in [-0.40, -0.06], z in [-0.56, -0.26]
        lo_x = smoothstep(-0.44, -0.28, x) * (1.0 - smoothstep(-0.10, 0.02, x))
        lo_z = smoothstep(-0.58, -0.42, z) * (1.0 - smoothstep(-0.32, -0.22, z))
        lo_w = lo_x * lo_z * front_w
        dz_cheek_up = 0.082 * lo_w
        dy_cheek_fwd = -0.028 * lo_w

        # 3) Left side of nose & upper muzzle rising gently into the wink crinkle
        #    x in [-0.24, +0.06], z in [-0.62, -0.34]
        nose_x = smoothstep(-0.28, -0.16, x) * (1.0 - smoothstep(-0.02, 0.08, x))
        nose_z = smoothstep(-0.64, -0.52, z) * (1.0 - smoothstep(-0.40, -0.30, z))
        nose_w = nose_x * nose_z * front_w
        dz_nose_up = 0.038 * nose_w
        dy_nose_fwd = -0.012 * nose_w

        deltas[i] = Vector((0.0, dy_up_fwd + dy_cheek_fwd + dy_nose_fwd, dz_down + dz_cheek_up + dz_nose_up))

    # 4-pass Laplacian smoothing on the delta field for silky fur continuity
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
            new_deltas[i] = deltas[i].lerp(avg, 0.45)
        deltas = new_deltas

    for i, bv in enumerate(basis.data):
        sk.data[i].co = bv.co + deltas[i]

    print(f"Added winkSqueeze_L shape key on {head.name}")


def main():
    # 1. Master Rig -> bunbun_meshy_rig_v0.2.54.blend
    bpy.ops.wm.open_mainfile(filepath=MASTER_IN)
    add_wink_squeeze(bpy.data.objects["Bunbun_Head"])
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_OUT)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.54\n")
    print("Saved master rig ->", MASTER_OUT)

    # 2. Showcase file -> bunbun_expressions_v0.2.54.blend
    bpy.ops.wm.open_mainfile(filepath=SHOWCASE_BLEND)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Bunbun_Head"):
            add_wink_squeeze(o)
    bpy.ops.wm.save_as_mainfile(filepath=SHOWCASE_BLEND)
    print("Updated showcase file with winkSqueeze_L ->", SHOWCASE_BLEND)


if __name__ == "__main__":
    main()

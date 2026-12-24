"""
v0.2.51: Adds automatic, subtle top-jaw / upper-muzzle & nose scrunch when the mouth opens wide:
1. Sculpted `upperMuzzleScrunch` shape key on Bunbun_Head (lifts upper white muzzle, upper lip rim,
   nose bridge, and under-eye cheek bunching slightly upward while keeping the inner palate roof &
   NewTeeth 100% rigidly locked).
2. Automatic Blender Driver on `upperMuzzleScrunch.value` driven by `Jaw` local X-rotation
   (0.0 below 12 deg, smoothly ramping to 1.0 at 33 deg wide open).
3. Automatic ADD-mode `TRANSFORM` constraints on `Nose` pose bone driven by `Jaw` local X-rotation
   so the separate `Bunbun_Nose` mesh lifts (+Z) and tilts up (-X) in 100% lockstep with the muzzle fur.

Saves:
- Master rig (0 keyframes): /Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.51.blend
- Dual-scene project (Scene + darkness): /Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.52.blend
"""
import math
import bpy
import bmesh
from mathutils import Vector

MASTER_IN = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.50.blend"
MASTER_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.51.blend"
ANIM_IN = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.51.blend"
ANIM_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_darkness_v0.2.52.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def add_scrunch_to_rig_and_head(rig, head):
    mesh = head.data
    sks = mesh.shape_keys.key_blocks
    basis = sks["Basis"]

    # Remove existing shape key / driver if re-running
    if "upperMuzzleScrunch" in sks:
        try:
            mesh.shape_keys.driver_remove('key_blocks["upperMuzzleScrunch"].value')
        except Exception:
            pass
        head.shape_key_remove(sks["upperMuzzleScrunch"])

    sk = head.shape_key_add(name="upperMuzzleScrunch", from_mix=False)
    sk.value = 0.0

    n_verts = len(basis.data)
    deltas = [Vector((0.0, 0.0, 0.0)) for _ in range(n_verts)]

    # Read DarkMouthMask if present to strictly protect inner palate/mouth cavity
    dm_attr = mesh.attributes.get("DarkMouthMask")
    dm_vals = [0.0] * n_verts
    if dm_attr and len(dm_attr.data) == n_verts:
        for i, d in enumerate(dm_attr.data):
            dm_vals[i] = d.value

    for i, bv in enumerate(basis.data):
        co = bv.co
        x, y, z = co.x, co.y, co.z
        ax = abs(x)
        sx = 1.0 if x >= 0.0 else -1.0

        # Protect inner dark mouth cavity & palate roof (teeth anchor) strictly
        mouth_protect = 1.0 - smoothstep(0.15, 0.55, dm_vals[i])
        if mouth_protect <= 0.001:
            continue

        # Only affect front outer muzzle / nose / nose-bridge / upper cheek (y < -0.34)
        # Keep palate interior (y > -0.45 and z < -0.58) completely locked
        if z < -0.56 and y > -0.48:
            continue

        front_w = smoothstep(-0.32, -0.46, y)
        if front_w <= 0.001:
            continue

        # Vertical envelope: upper lip rim (-0.69) up through nose (-0.51) and nose bridge (-0.34)
        # Taper cleanly below lower eye-socket rim (-0.32) so eyes never clip
        z_bot = smoothstep(-0.71, -0.63, z)
        z_top = 1.0 - smoothstep(-0.39, -0.28, z)
        z_w = z_bot * z_top
        if z_w <= 0.001:
            continue

        # Horizontal envelope: strongest across nose & white muzzle (ax < 0.24), tapering softly to cheeks (ax ~ 0.40)
        x_w = 1.0 - smoothstep(0.16, 0.42, ax)
        if x_w <= 0.001:
            continue

        w = front_w * z_w * x_w * mouth_protect

        # 1) Main upward scrunch lift (+Z): peaks around nose & upper muzzle (+0.044)
        dz_lift = 0.044 * w

        # 2) Subtle nose-bridge compression/puff (-Y forward) right above the nose (z in [-0.52, -0.35], ax < 0.16)
        bridge_x = 1.0 - smoothstep(0.06, 0.19, ax)
        bridge_z = smoothstep(-0.55, -0.46, z) * (1.0 - smoothstep(-0.40, -0.31, z))
        dy_bridge = -0.016 * bridge_x * bridge_z * front_w * mouth_protect

        # 3) Subtle outward cheek-muzzle flare as upper lip compresses upward
        flare_x = smoothstep(0.06, 0.18, ax) * (1.0 - smoothstep(0.24, 0.38, ax))
        flare_z = smoothstep(-0.66, -0.56, z) * (1.0 - smoothstep(-0.44, -0.34, z))
        dx_flare = sx * 0.012 * flare_x * flare_z * front_w * mouth_protect
        dy_flare = -0.010 * flare_x * flare_z * front_w * mouth_protect

        deltas[i] = Vector((dx_flare, dy_bridge + dy_flare, dz_lift))

    # 4-pass Laplacian smoothing on the delta field for silky fur/skin continuity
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

    # Re-enforce strict zero on inner dark mouth / palate verts after smoothing
    for i, bv in enumerate(basis.data):
        if dm_vals[i] > 0.45 or (bv.co.z < -0.56 and bv.co.y > -0.48):
            deltas[i] = Vector((0.0, 0.0, 0.0))
        sk.data[i].co = bv.co + deltas[i]

    # Add smooth Driver on upperMuzzleScrunch.value driven by Jaw local X rotation (12 deg -> 33 deg)
    fcurve = sk.driver_add("value")
    drv = fcurve.driver
    drv.type = "SCRIPTED"
    for v in list(drv.variables):
        drv.variables.remove(v)
    var = drv.variables.new()
    var.name = "jaw_x"
    var.type = "TRANSFORMS"
    targ = var.targets[0]
    targ.id = rig
    targ.bone_target = "Jaw"
    targ.transform_type = "ROT_X"
    targ.transform_space = "LOCAL_SPACE"
    # Smoothly engage from 12 deg (0.209 rad) to 33 deg (0.576 rad)
    drv.expression = "max(0.0, min(1.0, (jaw_x - 0.209) / 0.367))"

    # Add automatic ADD-mode TRANSFORM constraints on Nose pose bone so Bunbun_Nose lifts & tilts with muzzle!
    nose_pb = rig.pose.bones.get("Nose")
    if nose_pb:
        for c in list(nose_pb.constraints):
            if c.name.startswith("Jaw_Scrunch_"):
                nose_pb.constraints.remove(c)

        # 1) Lift Nose up (+Z local = +Z world) & slightly forward (+Y local = -Y world)
        c_loc = nose_pb.constraints.new("TRANSFORM")
        c_loc.name = "Jaw_Scrunch_Loc"
        c_loc.target = rig
        c_loc.subtarget = "Jaw"
        c_loc.owner_space = "LOCAL"
        c_loc.target_space = "LOCAL"
        c_loc.use_motion_extrapolate = False
        c_loc.map_from = "ROTATION"
        c_loc.from_min_x_rot = math.radians(12.0)
        c_loc.from_max_x_rot = math.radians(33.0)
        c_loc.map_to = "LOCATION"
        c_loc.map_to_y_from = "X"
        c_loc.map_to_z_from = "X"
        c_loc.to_min_y = 0.0
        c_loc.to_max_y = 0.012
        c_loc.to_min_z = 0.0
        c_loc.to_max_z = 0.042
        c_loc.mix_mode = "ADD"

        # 2) Subtle cute upward nose tilt (-X local tilts nose tip upward)
        c_rot = nose_pb.constraints.new("TRANSFORM")
        c_rot.name = "Jaw_Scrunch_Rot"
        c_rot.target = rig
        c_rot.subtarget = "Jaw"
        c_rot.owner_space = "LOCAL"
        c_rot.target_space = "LOCAL"
        c_rot.use_motion_extrapolate = False
        c_rot.map_from = "ROTATION"
        c_rot.from_min_x_rot = math.radians(12.0)
        c_rot.from_max_x_rot = math.radians(33.0)
        c_rot.map_to = "ROTATION"
        c_rot.map_to_x_from = "X"
        c_rot.to_min_x_rot = 0.0
        c_rot.to_max_x_rot = math.radians(-9.0)
        c_rot.mix_mode_rot = "ADD"

    print(f"Installed upperMuzzleScrunch + Jaw driver + Nose constraints on {rig.name} / {head.name}")


def main():
    # 1. Update Master Rig -> bunbun_meshy_rig_v0.2.51.blend (0 keyframes)
    bpy.ops.wm.open_mainfile(filepath=MASTER_IN)
    rig = bpy.data.objects["Bunbun_Rig"]
    head = bpy.data.objects["Bunbun_Head"]
    add_scrunch_to_rig_and_head(rig, head)

    # Ensure zero keyframes in master rig
    if rig.animation_data:
        rig.animation_data_clear()
    # Keep shape key drivers, clear only action
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data.action = None

    bpy.ops.wm.save_as_mainfile(filepath=MASTER_OUT)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.51\n")
    print(f"Saved master rig -> {MASTER_OUT}")

    # 2. Update Dual-Scene Project (Scene + darkness) -> bunbun_darkness_v0.2.52.blend
    bpy.ops.wm.open_mainfile(filepath=ANIM_IN)
    for sc in bpy.data.scenes:
        sc_rig = next((o for o in sc.objects if o.name.startswith("Bunbun_Rig")), None)
        sc_head = next((o for o in sc.objects if o.name.startswith("Bunbun_Head")), None)
        if sc_rig and sc_head:
            add_scrunch_to_rig_and_head(sc_rig, sc_head)
    bpy.ops.wm.save_as_mainfile(filepath=ANIM_OUT)
    print(f"Saved dual-scene project -> {ANIM_OUT}")


if __name__ == "__main__":
    main()

"""
v0.2.56: Upgrades NewTeeth geometry & Bunbun_Teeth material so the front buck teeth look
organic and characterful instead of flat blocks:
- Subdivides NewTeeth cleanly for crisp sculpted detail
- Adds subtle asymmetric tilt, front-face enamel contour, and gentle biting-edge irregularity
- Carves a clean, natural slight inner-bottom chip on the viewer's right tooth (x > 0)
- Upgrades Bunbun_Teeth with subtle gum-to-tip ivory gradient, fine enamel roughness/bump,
  subsurface warmth, and glossy enamel clearcoat (nodes cleanly organized left-to-right)

Saves:
- Master rig (0 keyframes): bunbun_meshy_rig_v0.2.56.blend (VERSION = 0.2.56)
- Passin' Me By rap project: bunbun_passin_me_by_v0.2.56.blend
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

MASTER_IN = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.55.blend"
MASTER_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.56.blend"
ANIM_IN = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.55.blend"
ANIM_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.56.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def upgrade_teeth_mesh(teeth_obj):
    mesh = teeth_obj.data

    # Subdivide smoothly twice so the inner-bottom chip & enamel contours are razor clean
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True, smooth=0.18)
    bm.verts.ensure_lookup_table()

    # Compute bounds
    zs = [v.co.z for v in bm.verts]
    z_min, z_max = min(zs), max(zs)

    # Separate left (x < 0) and right (x > 0) tooth centers for tiny natural tilt asymmetry
    left_center = Vector((-0.030, -0.030, 0.045))
    right_center = Vector((0.030, -0.030, 0.045))
    rot_left = Matrix.Rotation(math.radians(2.2), 3, "Y") @ Matrix.Rotation(math.radians(-1.5), 3, "Z")
    rot_right = Matrix.Rotation(math.radians(-1.8), 3, "Y") @ Matrix.Rotation(math.radians(1.8), 3, "Z")

    for v in bm.verts:
        co = v.co.copy()
        is_right = co.x > 0.0

        # 1) Subtle natural tilt & offset asymmetry between left & right tooth
        if is_right:
            rel = co - right_center
            co = right_center + (rot_right @ rel)
            co.z += 0.0018   # right tooth sits a hair higher/shorter
            co.y += 0.0012   # hair further back
        else:
            rel = co - left_center
            co = left_center + (rot_left @ rel)
            co.z -= 0.0010   # left tooth a hair longer

        # 2) Subtle organic front-face convex crown & micro biting-edge wave
        #    (breaks flat CAD-box feel while keeping classic buck-tooth silhouette)
        u_z = clamp_val = max(0.0, min(1.0, (co.z - z_min) / max(1e-5, z_max - z_min)))
        crown_bulge = math.sin(u_z * math.pi) * 0.0028
        if co.y < -0.030:
            co.y -= crown_bulge

        # Tiny organic irregularity along bottom edge
        bot_w = 1.0 - smoothstep(z_min + 0.004, z_min + 0.026, co.z)
        wave = 0.0014 * math.sin(co.x * 165.0 + 0.7) + 0.0009 * math.cos(co.x * 290.0)
        co.z += wave * bot_w

        # 3) Crisp, natural slight inner-bottom chip on viewer's right tooth (x > 0, near inner edge x ~ 0.002..0.024)
        if is_right:
            # Diagonal chip plane cutting cleanly across inner-bottom corner:
            # inner corner is around (x=0.003, z=-0.006); chip runs up to x~0.023, z~0.011
            # Signed distance into the chipped corner:
            chip_x = 1.0 - smoothstep(0.012, 0.026, co.x)
            chip_z = 1.0 - smoothstep(z_min + 0.007, z_min + 0.022, co.z)
            # Combine diagonally so the chip edge is a crisp angled notch
            diag = (0.025 - co.x) / 0.022 + (z_min + 0.019 - co.z) / 0.020 - 1.0
            chip_mask = smoothstep(0.0, 0.42, diag) * chip_x * chip_z
            if chip_mask > 0.001:
                co.z += 0.0145 * chip_mask   # notches bottom corner cleanly upward
                co.x += 0.0045 * chip_mask   # slightly widens inner gap at the chip
                co.y += 0.0035 * chip_mask   # subtle angled facet bevel into the chip

        v.co = co

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True
    mesh.update()
    print(f"Upgraded {teeth_obj.name}: verts={len(mesh.vertices)}, polys={len(mesh.polygons)} (irregularity + inner-bottom chip)")


def upgrade_teeth_material(mat):
    if not mat:
        return
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    # Cleanly organized left-to-right shader network (zero stacking!)
    n_tc = nodes.new("ShaderNodeTexCoord")
    n_tc.location = (-1200, 100)

    n_sep = nodes.new("ShaderNodeSeparateXYZ")
    n_sep.location = (-940, 260)
    links.new(n_tc.outputs["Generated"], n_sep.inputs["Vector"])

    # Subtle gum-to-tip warm ivory -> crisp bright white gradient
    n_grad = nodes.new("ShaderNodeValToRGB")
    n_grad.label = "Enamel Gradient"
    n_grad.location = (-660, 280)
    cr = n_grad.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.08   # biting tip: bright clean white
    cr.elements[0].color = (0.93, 0.92, 0.89, 1.0)
    cr.elements[1].position = 0.92   # gumline top: subtle warm ivory
    cr.elements[1].color = (0.82, 0.78, 0.71, 1.0)
    links.new(n_sep.outputs["Z"], n_grad.inputs["Fac"])

    # Fine enamel micro-variation & organic bump
    n_noise = nodes.new("ShaderNodeTexNoise")
    n_noise.label = "Enamel Micro-Texture"
    n_noise.location = (-940, -80)
    n_noise.inputs["Scale"].default_value = 38.0
    n_noise.inputs["Detail"].default_value = 6.0
    n_noise.inputs["Roughness"].default_value = 0.55
    links.new(n_tc.outputs["Object"], n_noise.inputs["Vector"])

    n_rough = nodes.new("ShaderNodeMapRange")
    n_rough.label = "Enamel Roughness"
    n_rough.location = (-660, -40)
    n_rough.inputs["From Min"].default_value = 0.25
    n_rough.inputs["From Max"].default_value = 0.75
    n_rough.inputs["To Min"].default_value = 0.14
    n_rough.inputs["To Max"].default_value = 0.28
    links.new(n_noise.outputs["Fac"], n_rough.inputs["Value"])

    n_bump = nodes.new("ShaderNodeBump")
    n_bump.label = "Enamel Micro-Bump"
    n_bump.location = (-360, -240)
    n_bump.inputs["Strength"].default_value = 0.045
    n_bump.inputs["Distance"].default_value = 0.002
    links.new(n_noise.outputs["Fac"], n_bump.inputs["Height"])

    n_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    n_bsdf.location = (-60, 120)
    n_bsdf.inputs["IOR"].default_value = 1.54
    if "Subsurface Weight" in n_bsdf.inputs:
        n_bsdf.inputs["Subsurface Weight"].default_value = 0.12
    if "Subsurface Scale" in n_bsdf.inputs:
        n_bsdf.inputs["Subsurface Scale"].default_value = 0.015
    if "Coat Weight" in n_bsdf.inputs:
        n_bsdf.inputs["Coat Weight"].default_value = 0.35
    if "Coat Roughness" in n_bsdf.inputs:
        n_bsdf.inputs["Coat Roughness"].default_value = 0.08

    links.new(n_grad.outputs["Color"], n_bsdf.inputs["Base Color"])
    links.new(n_rough.outputs["Result"], n_bsdf.inputs["Roughness"])
    links.new(n_bump.outputs["Normal"], n_bsdf.inputs["Normal"])

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (280, 120)
    links.new(n_bsdf.outputs["BSDF"], n_out.inputs["Surface"])

    print(f"Upgraded enamel shader on {mat.name}")


def process_blend(in_path, out_path):
    bpy.ops.wm.open_mainfile(filepath=in_path)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("NewTeeth"):
            upgrade_teeth_mesh(o)
    for m in bpy.data.materials:
        if m.name == "Bunbun_Teeth" or m.name.startswith("Bunbun_Teeth."):
            upgrade_teeth_material(m)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print("Saved ->", out_path)


def main():
    process_blend(MASTER_IN, MASTER_OUT)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.56\n")
    process_blend(ANIM_IN, ANIM_OUT)


if __name__ == "__main__":
    main()

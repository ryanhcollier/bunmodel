"""
v0.2.58: Builds a large, clean empty white architectural studio room (walls + satin white floor)
around Bunbun beneath the glowing light-panel ceiling grid:
- Room dimensions: X in [-14, +14] (28m wide), Y in [-14, +26] (40m deep), Z in [-3.20, +2.32]
  (every studio light and all 6 camera shots stay cleanly inside the room!)
- Matte architectural white walls (`Bunbun_Room_White_Wall`, subtle plaster micro-variation,
  cleanly organized left-to-right nodes)
- Clean satin-white studio floor (`Bunbun_Room_White_Floor`, soft reflection of the overhead
  light-panel grid)
- Updates `Bunbun_Infinite_Light_Ceiling` so it stretches crisply across the entire ceiling
  without purple horizon tint, with clean architectural grey-charcoal mullions.

Saves: /Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.58.blend
"""
import bpy

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.57.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.58.blend"


def make_white_wall_material():
    name = "Bunbun_Room_White_Wall"
    mat = bpy.data.materials.get(name)
    if mat:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    n_tc = nodes.new("ShaderNodeTexCoord")
    n_tc.location = (-960, 120)

    n_noise = nodes.new("ShaderNodeTexNoise")
    n_noise.label = "Subtle Plaster Grain"
    n_noise.location = (-680, 120)
    n_noise.inputs["Scale"].default_value = 3.5
    n_noise.inputs["Detail"].default_value = 6.0
    n_noise.inputs["Roughness"].default_value = 0.6
    links.new(n_tc.outputs["Object"], n_noise.inputs["Vector"])

    n_col = nodes.new("ShaderNodeValToRGB")
    n_col.label = "White Paint Variation"
    n_col.location = (-400, 240)
    cr = n_col.color_ramp
    cr.elements[0].position = 0.25
    cr.elements[0].color = (0.86, 0.865, 0.88, 1.0)
    cr.elements[1].position = 0.78
    cr.elements[1].color = (0.94, 0.945, 0.955, 1.0)
    links.new(n_noise.outputs["Fac"], n_col.inputs["Fac"])

    n_bump = nodes.new("ShaderNodeBump")
    n_bump.label = "Micro Plaster Bump"
    n_bump.location = (-400, -100)
    n_bump.inputs["Strength"].default_value = 0.025
    n_bump.inputs["Distance"].default_value = 0.005
    links.new(n_noise.outputs["Fac"], n_bump.inputs["Height"])

    n_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    n_bsdf.location = (-60, 120)
    n_bsdf.inputs["Roughness"].default_value = 0.78
    links.new(n_col.outputs["Color"], n_bsdf.inputs["Base Color"])
    links.new(n_bump.outputs["Normal"], n_bsdf.inputs["Normal"])

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (280, 120)
    links.new(n_bsdf.outputs["BSDF"], n_out.inputs["Surface"])
    return mat


def make_white_floor_material():
    name = "Bunbun_Room_White_Floor"
    mat = bpy.data.materials.get(name)
    if mat:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    n_tc = nodes.new("ShaderNodeTexCoord")
    n_tc.location = (-960, 120)

    n_noise = nodes.new("ShaderNodeTexNoise")
    n_noise.label = "Floor Polish Variation"
    n_noise.location = (-680, 120)
    n_noise.inputs["Scale"].default_value = 1.8
    n_noise.inputs["Detail"].default_value = 5.0
    n_noise.inputs["Roughness"].default_value = 0.55
    links.new(n_tc.outputs["Object"], n_noise.inputs["Vector"])

    n_rough = nodes.new("ShaderNodeMapRange")
    n_rough.label = "Satin Floor Roughness"
    n_rough.location = (-400, -20)
    n_rough.inputs["From Min"].default_value = 0.25
    n_rough.inputs["From Max"].default_value = 0.75
    n_rough.inputs["To Min"].default_value = 0.20
    n_rough.inputs["To Max"].default_value = 0.34
    links.new(n_noise.outputs["Fac"], n_rough.inputs["Value"])

    n_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    n_bsdf.location = (-60, 120)
    n_bsdf.inputs["Base Color"].default_value = (0.91, 0.915, 0.93, 1.0)
    if "Coat Weight" in n_bsdf.inputs:
        n_bsdf.inputs["Coat Weight"].default_value = 0.25
    if "Coat Roughness" in n_bsdf.inputs:
        n_bsdf.inputs["Coat Roughness"].default_value = 0.14
    links.new(n_rough.outputs["Result"], n_bsdf.inputs["Roughness"])

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (280, 120)
    links.new(n_bsdf.outputs["BSDF"], n_out.inputs["Surface"])
    return mat


def update_ceiling_for_white_room():
    mat = bpy.data.materials.get("Bunbun_Infinite_Light_Ceiling")
    if not mat:
        return
    nt = mat.node_tree
    nodes = nt.nodes

    # Update mullions to sleek neutral architectural dark charcoal-grey (no purple cast)
    for n in nodes:
        if n.label == "Ceiling Mullion" and n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (0.09, 0.095, 0.105, 1.0)
            n.inputs["Roughness"].default_value = 0.55
        elif n.label == "Light Panel Glow" and n.type == "EMISSION":
            n.inputs["Color"].default_value = (0.99, 0.98, 0.97, 1.0)
        elif n.label == "Horizon Purple Match" and n.type == "EMISSION":
            # Soft bright white atmospheric haze in the far distance instead of purple
            n.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1.0)
            n.inputs["Strength"].default_value = 1.05
        elif n.label == "Infinite Horizon Fade" and n.type == "MAP_RANGE":
            n.inputs["From Min"].default_value = 20.0
            n.inputs["From Max"].default_value = 55.0
        elif n.label == "Camera vs Bounce Power" and n.type == "MAP_RANGE":
            n.inputs["To Min"].default_value = 0.42   # clean realistic room bounce
            n.inputs["To Max"].default_value = 2.40   # crisp bright white ceiling panels


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    scene = bpy.data.scenes["passin_me_by"]

    # Remove previous room objects if re-running
    for old_name in ("Bunbun_Room_Walls", "Bunbun_Room_Floor"):
        old = bpy.data.objects.get(old_name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)

    # Room bounds: 28m wide (X: -14..14), 40m deep (Y: -14..26), floor Z=-3.20, ceiling Z=+2.32
    x0, x1 = -14.0, 14.0
    y0, y1 = -14.0, 26.0
    z_floor = -3.20
    z_ceil = 2.32

    # 1. White Studio Walls (4 vertical walls with inward-facing normals)
    w_mesh = bpy.data.meshes.new("Bunbun_Room_Walls_Mesh")
    w_obj = bpy.data.objects.new("Bunbun_Room_Walls", w_mesh)
    scene.collection.objects.link(w_obj)

    verts = [
        (x0, y0, z_floor),  # 0 front-left-bot
        (x1, y0, z_floor),  # 1 front-right-bot
        (x1, y1, z_floor),  # 2 back-right-bot
        (x0, y1, z_floor),  # 3 back-left-bot
        (x0, y0, z_ceil),   # 4 front-left-top
        (x1, y0, z_ceil),   # 5 front-right-top
        (x1, y1, z_ceil),   # 6 back-right-top
        (x0, y1, z_ceil),   # 7 back-left-top
    ]
    # Inward-facing wall quads
    faces = [
        (3, 2, 6, 7),  # Back wall (Y = +26, normal -Y)
        (0, 3, 7, 4),  # Left wall (X = -14, normal +X)
        (2, 1, 5, 6),  # Right wall (X = +14, normal -X)
        (1, 0, 4, 5),  # Behind-camera wall (Y = -14, normal +Y)
    ]
    w_mesh.from_pydata(verts, [], faces)
    w_mesh.update()
    w_obj.data.materials.append(make_white_wall_material())

    # 2. Clean Satin-White Studio Floor (normal +Z)
    f_mesh = bpy.data.meshes.new("Bunbun_Room_Floor_Mesh")
    f_obj = bpy.data.objects.new("Bunbun_Room_Floor", f_mesh)
    scene.collection.objects.link(f_obj)
    f_verts = [
        (x0, y0, z_floor),
        (x1, y0, z_floor),
        (x1, y1, z_floor),
        (x0, y1, z_floor),
    ]
    f_mesh.from_pydata(f_verts, [], [(0, 1, 2, 3)])
    f_mesh.update()
    f_obj.data.materials.append(make_white_floor_material())

    # 3. Update infinite ceiling shader to match the clean white studio room
    update_ceiling_for_white_room()

    # Soft neutral white world fallback (for any stray rays)
    if scene.world and scene.world.use_nodes:
        for n in scene.world.node_tree.nodes:
            if n.type == "BACKGROUND":
                n.inputs["Color"].default_value = (0.90, 0.91, 0.93, 1.0)
                n.inputs["Strength"].default_value = 0.35

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Built large white studio room (28m x 40m walls + satin white floor + light-panel ceiling) -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

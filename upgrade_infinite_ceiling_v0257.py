"""
v0.2.57: Adds a never-ending architectural ceiling plane (`Bunbun_Infinite_Ceiling`)
above Bunbun's head (`Z = +2.30`, `220m x 220m`) with a crisp procedural grid of frosted
backlit studio light panels separated by dark architectural mullions, fading seamlessly into
the exact purple studio world color at the horizon so the ceiling stretches endlessly into
perspective with zero visible edge.
Sets `visible_shadow = False` so the overhead Key_Softbox_UL shines cleanly through the panels.
All shader nodes are cleanly organized left-to-right (zero stacking).

Saves: /Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.57.blend
"""
import bpy

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.56.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.57.blend"

WORLD_BG_COLOR = (0.1371, 0.0456, 0.292, 1.0)
WORLD_BG_STRENGTH = 0.85


def build_infinite_ceiling_material():
    mat_name = "Bunbun_Infinite_Light_Ceiling"
    mat = bpy.data.materials.get(mat_name)
    if mat:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    # Row 1 (y = 320): World-space 2D grid coordinates (2.2m x 2.2m panel pitch)
    n_tc = nodes.new("ShaderNodeTexCoord")
    n_tc.location = (-1600, 180)

    n_scale = nodes.new("ShaderNodeVectorMath")
    n_scale.label = "Panel Grid Pitch"
    n_scale.operation = "SCALE"
    n_scale.location = (-1340, 320)
    n_scale.inputs["Scale"].default_value = 0.45   # ~2.22m panel spacing
    links.new(n_tc.outputs["Object"], n_scale.inputs[0])

    n_frac = nodes.new("ShaderNodeVectorMath")
    n_frac.label = "Tile Fraction"
    n_frac.operation = "FRACTION"
    n_frac.location = (-1100, 320)
    links.new(n_scale.outputs["Vector"], n_frac.inputs[0])

    # Center each tile on [-0.5, 0.5] and take abs -> [0, 0.5]
    n_sub = nodes.new("ShaderNodeVectorMath")
    n_sub.operation = "SUBTRACT"
    n_sub.location = (-860, 320)
    n_sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    links.new(n_frac.outputs["Vector"], n_sub.inputs[0])

    n_abs = nodes.new("ShaderNodeVectorMath")
    n_abs.operation = "ABSOLUTE"
    n_abs.location = (-640, 320)
    links.new(n_sub.outputs["Vector"], n_abs.inputs[0])

    n_sep = nodes.new("ShaderNodeSeparateXYZ")
    n_sep.location = (-420, 320)
    links.new(n_abs.outputs["Vector"], n_sep.inputs["Vector"])

    # Max(|x|, |y|) gives square Chebyshev distance from panel center (0 = center, 0.5 = mullion edge)
    n_max = nodes.new("ShaderNodeMath")
    n_max.label = "Square Edge Dist"
    n_max.operation = "MAXIMUM"
    n_max.location = (-200, 320)
    links.new(n_sep.outputs["X"], n_max.inputs[0])
    links.new(n_sep.outputs["Y"], n_max.inputs[1])

    # Crisp architectural mullion mask: panel = 1 inside [0..0.41], dark mullion = 0 at [0.435..0.50]
    n_panel_mask = nodes.new("ShaderNodeMapRange")
    n_panel_mask.label = "Panel vs Mullion"
    n_panel_mask.location = (40, 420)
    n_panel_mask.interpolation_type = "SMOOTHSTEP"
    n_panel_mask.inputs["From Min"].default_value = 0.432
    n_panel_mask.inputs["From Max"].default_value = 0.412
    n_panel_mask.inputs["To Min"].default_value = 0.0
    n_panel_mask.inputs["To Max"].default_value = 1.0
    links.new(n_max.outputs["Value"], n_panel_mask.inputs["Value"])

    # Soft frosted-acrylic panel vignette (brighter center, softer edges)
    n_vig = nodes.new("ShaderNodeMapRange")
    n_vig.label = "Diffuser Vignette"
    n_vig.location = (40, 120)
    n_vig.interpolation_type = "SMOOTHSTEP"
    n_vig.inputs["From Min"].default_value = 0.42
    n_vig.inputs["From Max"].default_value = 0.0
    n_vig.inputs["To Min"].default_value = 0.72
    n_vig.inputs["To Max"].default_value = 1.05
    links.new(n_max.outputs["Value"], n_vig.inputs["Value"])

    # Row 2 (y = -240): Distance atmospheric horizon fade (seamless blend into purple studio world!)
    n_dist = nodes.new("ShaderNodeVectorMath")
    n_dist.label = "Horizon Distance"
    n_dist.operation = "DISTANCE"
    n_dist.location = (-1100, -240)
    n_dist.inputs[1].default_value = (0.0, 0.0, 2.30)
    links.new(n_tc.outputs["Object"], n_dist.inputs[0])

    n_fade = nodes.new("ShaderNodeMapRange")
    n_fade.label = "Infinite Horizon Fade"
    n_fade.location = (-820, -240)
    n_fade.interpolation_type = "SMOOTHERSTEP"
    n_fade.inputs["From Min"].default_value = 14.0
    n_fade.inputs["From Max"].default_value = 72.0
    n_fade.inputs["To Min"].default_value = 0.0
    n_fade.inputs["To Max"].default_value = 1.0
    links.new(n_dist.outputs["Value"], n_fade.inputs["Value"])

    # Row 3 (y = -540): Camera-ray vs GI-ray strength control so ceiling looks bright to camera
    # without washing out Bunbun's studio 3-point lighting!
    n_lp = nodes.new("ShaderNodeLightPath")
    n_lp.location = (-420, -540)

    n_cam_str = nodes.new("ShaderNodeMapRange")
    n_cam_str.label = "Camera vs Bounce Power"
    n_cam_str.location = (-160, -540)
    n_cam_str.inputs["From Min"].default_value = 0.0
    n_cam_str.inputs["From Max"].default_value = 1.0
    n_cam_str.inputs["To Min"].default_value = 0.55   # subtle real overhead bounce & eye catchlights
    n_cam_str.inputs["To Max"].default_value = 2.65   # crisp glowing light panels to camera
    links.new(n_lp.outputs["Is Camera Ray"], n_cam_str.inputs["Value"])

    n_emit_str = nodes.new("ShaderNodeMath")
    n_emit_str.label = "Panel Glow Strength"
    n_emit_str.operation = "MULTIPLY"
    n_emit_str.location = (320, 120)
    links.new(n_vig.outputs["Result"], n_emit_str.inputs[0])
    links.new(n_cam_str.outputs["Result"], n_emit_str.inputs[1])

    # Shaders: Glowing frosted light panel vs dark matte purple-charcoal ceiling mullion
    n_panel_emit = nodes.new("ShaderNodeEmission")
    n_panel_emit.label = "Light Panel Glow"
    n_panel_emit.location = (600, 260)
    n_panel_emit.inputs["Color"].default_value = (0.95, 0.93, 1.0, 1.0)
    links.new(n_emit_str.outputs["Value"], n_panel_emit.inputs["Strength"])

    n_mullion = nodes.new("ShaderNodeBsdfPrincipled")
    n_mullion.label = "Ceiling Mullion"
    n_mullion.location = (600, -40)
    n_mullion.inputs["Base Color"].default_value = (0.045, 0.022, 0.085, 1.0)
    n_mullion.inputs["Roughness"].default_value = 0.65
    n_mullion.inputs["Metallic"].default_value = 0.20

    # Mix Mullion & Light Panel by Panel Mask
    n_grid_mix = nodes.new("ShaderNodeMixShader")
    n_grid_mix.label = "Ceiling Grid Mix"
    n_grid_mix.location = (920, 180)
    links.new(n_panel_mask.outputs["Result"], n_grid_mix.inputs["Fac"])
    links.new(n_mullion.outputs["BSDF"], n_grid_mix.inputs[1])
    links.new(n_panel_emit.outputs["Emission"], n_grid_mix.inputs[2])

    # Horizon World-Color Emission for seamless never-ending fade
    n_horizon_emit = nodes.new("ShaderNodeEmission")
    n_horizon_emit.label = "Horizon Purple Match"
    n_horizon_emit.location = (920, -140)
    n_horizon_emit.inputs["Color"].default_value = WORLD_BG_COLOR
    n_horizon_emit.inputs["Strength"].default_value = WORLD_BG_STRENGTH

    n_final_mix = nodes.new("ShaderNodeMixShader")
    n_final_mix.label = "Horizon Blend"
    n_final_mix.location = (1220, 120)
    links.new(n_fade.outputs["Result"], n_final_mix.inputs["Fac"])
    links.new(n_grid_mix.outputs["Shader"], n_final_mix.inputs[1])
    links.new(n_horizon_emit.outputs["Emission"], n_final_mix.inputs[2])

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (1500, 120)
    links.new(n_final_mix.outputs["Shader"], n_out.inputs["Surface"])

    return mat


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    scene = bpy.data.scenes["passin_me_by"]

    # Remove old ceiling if re-running
    old = bpy.data.objects.get("Bunbun_Infinite_Ceiling")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)

    # Create massive 220m x 220m ceiling plane at Z = +2.30 (well above ears, stretches infinitely!)
    mesh = bpy.data.meshes.new("Bunbun_Infinite_Ceiling_Mesh")
    obj = bpy.data.objects.new("Bunbun_Infinite_Ceiling", mesh)
    scene.collection.objects.link(obj)

    half = 110.0
    z_h = 2.30
    verts = [
        (-half, -40.0, z_h),
        ( half, -40.0, z_h),
        ( half, 180.0, z_h),
        (-half, 180.0, z_h),
    ]
    # Face normal pointing downward (-Z) toward Bunbun & camera
    faces = [(0, 3, 2, 1)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    mat = build_infinite_ceiling_material()
    obj.data.materials.append(mat)

    # Let Key_Softbox_UL (Z=+3.5) shine cleanly through the ceiling without casting a shadow!
    obj.visible_shadow = False

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"Added never-ending light-panel ceiling grid -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

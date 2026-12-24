"""
v0.2.55: Adds a few localized, organic worn dirt smudge spots to the 3 plush fur strand
materials (`Bunbun_Fur_Pink_Strands`, `Bunbun_Fur_White_Strands`, `Bunbun_Fur_Cream_Strands`)
using tight-threshold 3D Object-space Noise + Color Ramp so ~85% of the fur stays clean &
vibrant while a few natural spots look subtly worn/soiled (never muddy or falling apart).
All new shader nodes are cleanly organized left-to-right (zero stacking).

Saves:
- Master rig (0 keyframes): bunbun_meshy_rig_v0.2.55.blend (VERSION = 0.2.55)
- Passin' Me By rap project: bunbun_passin_me_by_v0.2.55.blend
"""
import bpy

MASTER_IN = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.54.blend"
MASTER_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.55.blend"
ANIM_IN = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.54.blend"
ANIM_OUT = "/Users/collier/bun/_comfybun/blender/bunbun_passin_me_by_v0.2.55.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"

# Per-material localized smudge settings: (noise_scale, ramp_lo, ramp_hi, tint_rgba, strength)
SPOT_CONFIG = {
    "Bunbun_Fur_Pink_Strands":  (2.4, 0.62, 0.78, (0.28, 0.22, 0.20, 1.0), 0.52),
    "Bunbun_Fur_White_Strands": (3.2, 0.64, 0.80, (0.42, 0.37, 0.32, 1.0), 0.44),
    "Bunbun_Fur_Cream_Strands": (2.8, 0.61, 0.77, (0.32, 0.28, 0.24, 1.0), 0.48),
}


def add_worn_spots_to_material(mat, cfg):
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    # Remove previously added WornSpot_* nodes if re-running
    for n in list(nodes):
        if n.name.startswith("WornSpot_"):
            nodes.remove(n)

    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    out_node = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
    mapping = next((n for n in nodes if n.type == "MAPPING"), None)
    tex_coord = next((n for n in nodes if n.type == "TEX_COORD"), None)
    if not bsdf:
        return

    base_inp = bsdf.inputs["Base Color"]
    if not base_inp.is_linked:
        return
    prev_color_sock = base_inp.links[0].from_socket

    # Shift BSDF & Output slightly right to leave generous clean column space (zero stacking!)
    bx = bsdf.location.x
    by = bsdf.location.y
    bsdf.location = (bx + 320, by)
    if out_node:
        out_node.location = (bsdf.location.x + 320, by)

    scale, r_lo, r_hi, tint_rgba, strength = cfg

    # Cleanly organized left-to-right row at y = -760
    n_noise = nodes.new("ShaderNodeTexNoise")
    n_noise.name = "WornSpot_Noise"
    n_noise.label = "Worn Spot Noise"
    n_noise.location = (40, -760)
    n_noise.inputs["Scale"].default_value = scale
    n_noise.inputs["Detail"].default_value = 8.0
    n_noise.inputs["Roughness"].default_value = 0.65
    n_noise.inputs["Distortion"].default_value = 0.35

    if mapping:
        links.new(mapping.outputs["Vector"], n_noise.inputs["Vector"])
    elif tex_coord:
        links.new(tex_coord.outputs["Object"], n_noise.inputs["Vector"])

    # Secondary fine-mottle multiplier so spots look organic, not smooth circles
    n_detail = nodes.new("ShaderNodeTexNoise")
    n_detail.name = "WornSpot_DetailNoise"
    n_detail.label = "Worn Spot Mottle"
    n_detail.location = (40, -1040)
    n_detail.inputs["Scale"].default_value = scale * 4.5
    n_detail.inputs["Detail"].default_value = 6.0
    n_detail.inputs["Roughness"].default_value = 0.70
    if mapping:
        links.new(mapping.outputs["Vector"], n_detail.inputs["Vector"])
    elif tex_coord:
        links.new(tex_coord.outputs["Object"], n_detail.inputs["Vector"])

    n_ramp = nodes.new("ShaderNodeValToRGB")
    n_ramp.name = "WornSpot_MaskRamp"
    n_ramp.label = "Worn Spot Mask"
    n_ramp.location = (340, -760)
    cr = n_ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = r_lo
    cr.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr.elements[1].position = r_hi
    cr.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(n_noise.outputs["Fac"], n_ramp.inputs["Fac"])

    n_mottle = nodes.new("ShaderNodeMath")
    n_mottle.name = "WornSpot_MottleMul"
    n_mottle.label = "Spot Mottle Mix"
    n_mottle.operation = "MULTIPLY"
    n_mottle.location = (640, -840)
    links.new(n_ramp.outputs["Color"], n_mottle.inputs[0])
    links.new(n_detail.outputs["Fac"], n_mottle.inputs[1])

    n_strength = nodes.new("ShaderNodeMath")
    n_strength.name = "WornSpot_Strength"
    n_strength.label = "Spot Strength"
    n_strength.operation = "MULTIPLY"
    n_strength.use_clamp = True
    n_strength.location = (920, -840)
    links.new(n_mottle.outputs["Value"], n_strength.inputs[0])
    n_strength.inputs[1].default_value = strength * 1.65

    # Mix dirty smudge color cleanly into Base Color
    n_mix = nodes.new("ShaderNodeMix")
    n_mix.name = "WornSpot_ColorMix"
    n_mix.label = "Worn Spot Tint"
    n_mix.data_type = "RGBA"
    n_mix.blend_type = "MIX"
    n_mix.location = (bx + 20, by)
    links.new(n_strength.outputs["Value"], n_mix.inputs["Factor"])
    links.new(prev_color_sock, n_mix.inputs["A"])
    n_mix.inputs["B"].default_value = tint_rgba

    # Re-link to BSDF Base Color
    for l in list(base_inp.links):
        links.remove(l)
    links.new(n_mix.outputs["Result"], base_inp)

    print(f"Added localized worn dirt spots to {mat.name}")


def process_blend(in_path, out_path):
    bpy.ops.wm.open_mainfile(filepath=in_path)
    for mat_name, cfg in SPOT_CONFIG.items():
        # Match both exact name and .001 duplicates if present
        for m in bpy.data.materials:
            if m.name == mat_name or m.name.startswith(mat_name + "."):
                add_worn_spots_to_material(m, cfg)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print("Saved ->", out_path)


def main():
    process_blend(MASTER_IN, MASTER_OUT)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.55\n")
    process_blend(ANIM_IN, ANIM_OUT)


if __name__ == "__main__":
    main()

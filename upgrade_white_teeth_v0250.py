"""
v0.2.50: Makes both front teeth on NewTeeth use the same clean white Bunbun_Teeth material
in master rig (0 keyframes).
"""
import bpy

IN_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.49.blend"
OUT_BLEND = "/Users/collier/bun/_comfybun/blender/bunbun_meshy_rig_v0.2.50.blend"
VERSION_FILE = "/Users/collier/bun/_comfybun/blender/VERSION"


def main():
    bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
    teeth = bpy.data.objects["NewTeeth"]
    white_mat = bpy.data.materials["Bunbun_Teeth"]

    # Assign Bunbun_Teeth to slot 0 and every polygon on NewTeeth
    teeth.data.materials.clear()
    teeth.data.materials.append(white_mat)
    for p in teeth.data.polygons:
        p.material_index = 0

    # Ensure zero keyframes in master rig
    rig = bpy.data.objects["Bunbun_Rig"]
    head = bpy.data.objects["Bunbun_Head"]
    if rig.animation_data:
        rig.animation_data_clear()
    if head.data.shape_keys and head.data.shape_keys.animation_data:
        head.data.shape_keys.animation_data_clear()

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    with open(VERSION_FILE, "w") as f:
        f.write("0.2.50\n")
    print(f"Updated both teeth to uniform white Bunbun_Teeth -> {OUT_BLEND}")


if __name__ == "__main__":
    main()

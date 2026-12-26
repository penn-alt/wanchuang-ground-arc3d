"""Create a render-tuned blend with geometric occluders not casting hard sky shadows."""

from __future__ import annotations

import sys
from pathlib import Path

import bpy


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    source, target = Path(args[0]).resolve(), Path(args[1]).resolve()
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    changed = []
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.visible_shadow = False
            changed.append(obj.name)
    road = bpy.data.materials.get("Road weathered aggregate")
    if road and road.use_nodes:
        bsdf = next((node for node in road.node_tree.nodes if node.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.34
            bsdf.inputs["Coat Weight"].default_value = 0.24
            bsdf.inputs["Coat Roughness"].default_value = 0.16
    scene = bpy.context.scene
    scene["overcast_render_note"] = (
        "All mesh objects keep their geometry and direct visibility but do not cast hard sky shadows; road roughness/coat tuned for wet overcast reflections."
    )
    scene["overcast_render_objects"] = len(changed)
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    print({"source": str(source), "target": str(target), "shadow_noncasters": len(changed)})


if __name__ == "__main__":
    main()

# ARC3D 本地 overlay

`wanchuang_ground_arc3d` 固定使用上游 ARC3D commit `aa1b402f4999c46cf78b5f61d5f23cba9ba50988`，并覆盖本目录中的 4 个文件：

- `docs/spec_formats.md`
- `toolkit/specs.py`
- `toolkit/blender_modules/apply_static_v003.py`
- `scripts/prepare_ground_scene.py`

前 3 个文件是 `filled_polygons` 路面标线支持所需的本地补丁；`prepare_ground_scene.py` 是 checkpoint A 原始地面深度数据转换为 nuScenes 格式的脚本。恢复脚本会先 checkout 固定 commit，再复制 overlay，不会修改上游历史。

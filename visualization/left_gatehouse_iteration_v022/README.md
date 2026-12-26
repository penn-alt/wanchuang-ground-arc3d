# v022 左侧大门建筑语义重建对比

本目录包含 15 帧原图与 v022 原始 Blender 渲染的逐帧对比，以及第 8–15 帧的大门局部原图/v021/v022 三列对照。

- `evidence/semantic_masks_used.jpg`：实际采用的门卫室门洞、立柱、雨棚/屋顶语义分割掩码。
- `evidence/gatehouse_semantic_consistency_v001.png/json`：掩码投影到修正后的深度点云后，跨帧三维一致性结果。
- `gate_crops/`：索引 7–14 帧的左侧大门局部对比。
- `comparisons/CAM_FRONT/`：全部 15 帧三联图。
- `frame_metrics.csv`：全画面原始 MAE/RMSE。

v022 将门卫室旋转到真实朝向：镜头正面位于 s≈29.3 m，门洞在 t≈8.8 m，向 +s 延伸约 3.95 m；雨棚重建为 z≈5.17 m、约 15×4.4 m 的连续顶棚，并加入浅色底面、梁格和大支柱。

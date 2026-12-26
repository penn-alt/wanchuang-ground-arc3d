# ARC3D 首版 Spec 与首版 Blender 检查点

本目录基于 `checkpoint_a_input` 的 15 帧、单前视相机、伪 LiDAR 与 27 个 SAM 3D 资产，独立完成 ARC3D 的首套建模 Spec，并用 ARC3D 工具链生成首版可回放的 Blender 场景。流程在两个失败的相机适配尝试之后，以首个完整通过构建门禁的 `v003` 场景作为有效首版产物。

## 有效产物

| 部件 | 文件 | 内容 |
|---|---|---|
| 车辆 Spec | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/agents/vehicle_specs_v004.json` | 1 辆动态白色轿车、1 辆静态白色车辆；均使用审查后的 SAM 3D 度量网格 |
| 街道与地面 Spec | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/static/street_specs_v002.json` | 主车道、交叉口、路缘与人行道、实测地面网格、15 棵树、6 个锥桶、2 根灯杆 |
| 建筑清单 | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/building_inventory_v002.json` | 5 个建筑体块：近景左侧低层、右侧主楼、两座远景塔楼和门卫室 |
| 场景对象登记 | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/objects_v001.json` | 38 条对象记录，已建项绑定具体对象，当前首版未建模项写明 `omitted` 原因 |
| 联合 Recipe | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v002.json` | 引用最终 Spec、地面网格、贴图清单、轮廓任务和对象登记 |
| **有效首版 Blender** | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v003.blend` | 130 个对象、173 个网格、1 台动画相机、2 个动作，17.8 MB |
| 首版 GLB | `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/exports/ground_17_raw_mathes15_v003.glb` | GLB 2，35.7 MB，结构检查 `passed=true` |

联合 Spec 检查结果保存为 `PASSED: 0 error(s), 0 warning(s)`。`v003` Blender 已由 ARC3D 构建门禁重新打开并验证，相机回投影 RMS 为 `0.000151 px`、最大误差为 `0.000473 px`。

## 构建历史

- `v001`：在相机模块处失败，未生成场景。原始相机内参的横纵焦距略有差异，而本机 `apply_cameras_v001` 仅支持等焦距镜头。
- `v002`：成功保存了 `.blend` 和 GLB，但相机门禁失败，最大投影偏差 `0.6251 px`。工具逐帧写入焦距却没有给焦距属性插入关键帧，导致所有帧沿用末帧焦距。该文件保留为失败记录，不作为检查点交付场景。
- `v003`：使用保存脚本生成的相机适配 rig，将全序列焦距固定为末帧等效值，并保留每帧原始 `K`；构建和相机门禁全部通过。适配细节与失败过程记录在项目的 `logs/bypasses.json` 中，编号 `b001_camera_pixel_aspect`。

## 输入与目录

- `datasets/ground_17_raw_mathes15`、`runtime/inputs` 是指向 `checkpoint_a_input` 的只读复用链接。
- `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225` 是新的 ARC3D 项目；`ingest`、Spec、脚本、证据、日志和构建产物都在其中。
- `machine.json` 指向本目录的运行根目录和本机已有的 Blender / Python / SAM 3D 路径。
- `scripts/verify_checkpoint.py` 执行独立复核并生成 `verification.json`。
- `checksums.sha256` 记录本检查点关键文件和最终场景的 SHA-256。

## 自动验证

`verification.json` 的 `all_passed` 为 `true`，包含：

- `checkpoint_a_input/checksums.sha256` 的 1,557 项全部通过，源检查点未被修改。
- 联合 Recipe 的 Spec 检查为零错误、零警告。
- 最终 `.blend` 存在且构建报告包含 130 个对象、173 个网格、1 台相机和 2 个动作。
- 最终 GLB 的文件头、版本、声明长度和结构均有效，结构失败数为 0。
- 最终 Blender 相机门禁通过。

## 首版逐帧可视化

`visualization/` 保存首版 `v003` Blender 在全部 15 个源相机时间点的 1280×720 渲染，以及与输入原图的三联对比图。每张三联图依次显示输入原图、Blender 渲染和放大 3 倍的绝对 RGB 差异；`visualization/contact_sheet_first_spec.jpg` 是 15 帧总览，`visualization/index.html` 是可点击浏览页，`visualization/frame_metrics.csv` 和 `visualization/manifest.json` 分别记录逐帧指标和文件散列。

全分辨率渲染使用审计 bypass `b002_first_spec_visual_render`：它只用于本阶段的视觉比较，不表示首版场景已经通过 audit/fix。

## 右侧建筑迭代 v004

`v004` 针对第 3–9 帧右侧前景建筑重建了实测位置的 21.5 m 长立面、光滑拼板/深色玻璃/粉色嵌板、坡道露台与挡墙、两块锈色波纹板、道路侧主栏杆、近端回转栏杆和悬链。此前标记为 `omitted` 的挡墙和栏杆已在 `derived/objects_v002.json` 中绑定到具体 composite。

- 建筑 Spec：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/Building_RightTower/spec_v003.json`
- 建筑与栏杆组合：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/composites/composites_v001.json`
- 迭代 Recipe：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v003.json`
- 迭代 Blender：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v004.blend`
- 局部对比：`visualization/right_building_iteration_v004/contact_sheet_right_building_v004.jpg`

`v004` 联合 Spec 检查为 `0 error / 0 warning`，构建和相机门禁通过。右侧裁剪区域的平均归一化 RGB MAE 从 `v003` 的 `0.237` 降至 `v004` 的 `0.209`。第 3–9 帧全分辨率迭代渲染只用于视觉检查，其审计 bypass 为 `b003_right_building_iteration_render`。

## 全建筑聚焦 v005（车辆移除）

复核时发现检查点 A 的伪 LiDAR 每帧以车辆位置为原点保存；本版在按掩码反投影前加回 `ego_path_local`，修正了此前建筑深度坐标的系统偏差。场景现在明确包含 7 个建筑体块：右侧前景楼、左侧树后低层长建筑、门卫室、正前方主楼、轴线远端塔楼、左侧远端塔楼和粉色远景高楼。左侧低层建筑、门卫室与正前方主楼均增加了平滑拼板、玻璃、门、百叶、顶带和雨棚等 composite 细节。

- 建筑清单：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/building_inventory_v004.json`
- 建筑与附属 Composite：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/composites/composites_v002.json`
- 建筑聚焦 Recipe：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v005.json`
- 建筑聚焦 Blender：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v005.blend`
- 15 帧总览：`visualization/building_focus_v005/contact_sheet_building_focus_v005.jpg`
- v003→v005 建筑变化：`visualization/building_focus_v005/contact_sheet_v003_to_v005.jpg`

车辆 Spec 在 `derived/agents/vehicle_specs_v005.json` 中为空列表；`v005` 构建报告只有 1 个动作（相机），`scene_boxes_v005.json` 中不存在 `Vehicle_*` 对象。ARC3D 的 Spec 检查器通常拒绝空车辆列表，因此该目标范围变更记录为 bypass `b004_empty_vehicle_spec_for_building_iteration`；街道、建筑、Composite、对象登记和 Recipe 结构已分别检查通过，`v005` 构建与相机门禁通过。全 15 帧均画面平均归一化 RGB MAE 从 `v003` 的 `0.235` 降至 `v005` 的 `0.194`。全分辨率对比渲染的审计 bypass 为 `b005_building_focus_visual_render`。

## 大门与正前方建筑精修 v019

`v019` 是当前建筑精修中原始渲染效果最均衡的版本。相对 `v005/v007`，它缩短了左侧长墙，缩小并重做了门卫室雨棚，移除了正前方重复的两栋远塔，只保留一栋主楼和一个远处粉色背景体块；同时使用实测天空/阴天太阳、`+0.8` 档曝光、左侧种植带和 15 个实测树冠。车辆继续移除。

- 建筑清单：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/building_inventory_v006.json`
- 建筑 Composite：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/composites/composites_v004.json`
- 最终 Recipe：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v019.json`
- 原始场景：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v019.blend`
- 原图与原始渲染 15 帧总览：`visualization/building_iteration_v019_raw/contact_sheet_original_vs_raw_15.jpg`
- 原图逐帧三联图：`visualization/building_iteration_v019_raw/comparisons/CAM_FRONT/`

原始 Blender 渲染的 15 帧平均 MAE 为 `0.1840`，最差帧为 `0.2062`，**没有达到每帧 `<0.10`**。低频颜色校准实验 `visualization/building_iteration_v019_calibrated_experiment` 可以把数值压到平均 `0.0890`、最差 `0.0987`，但产生明显模糊和颜色漂移，不能作为三维重建交付。继续达到原始渲染 `<0.10` 需要把源图像素投影为建筑/树木/道路纹理，这与 ARC3D 指南“Never bake camera photos onto surfaces”的规则冲突，需用户明确授权后才能继续。

## 右侧栏杆、右侧楼与正前方主楼精修 v021

`v021` 在前述无贴图原始渲染基础上，集中调整三处目标对象：

- 右侧栏杆改为约 `0.1575 m` 杆距、128 根细风化棕灰竖杆，顶部/底部横杆减细，近端回转栏杆与链条改为较亮的金属。
- 露台墙和顶面改为深色湿混凝土；锈板缩小、降低饱和并加深颜色，减少原先过亮过橙的块面。
- 右侧前景楼改为 5 个更大分格，玻璃改为浅色天空反光材质，粉色嵌板降低饱和；同时移除穿入楼体/露台的 `Tree_L21`。
- 正前方主楼改为灰米色拼板、浅灰结构框、不规则单层/跨层玻璃和较亮的青绿色嵌板，不再使用规则重复的深色方格窗。

产物位于：

- `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v021.blend`
- `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/building_inventory_v007.json`
- `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/composites/composites_v005.json`
- `runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v021.json`

视觉对照保存在 `visualization/building_iteration_v021_targeted/`：`contact_sheet_original_vs_v021_15.jpg` 是 15 帧总览，`target_crops/right_railing_building/` 覆盖索引 3–9 帧的右侧局部，`target_crops/forward_building/` 覆盖 7 个代表帧的正前方主楼。全 15 帧原始渲染平均 MAE 从 `v019` 的 `0.1840` 降至 `v021` 的 `0.1791`，最差帧为 `0.1993`；本结果仍未使用源图贴图或图像校准。

## 左侧大门建筑语义分割与多视角重建 v022

本版先运行了 `gatehouse`、`canopy`、`security booth`、`guard booth`、`roof`、`building`、`entrance`、`porch`、`awning`、`pillar`、`column`、`door` 等提示。`roof`、`awning`、`entrance`、`pillar`、`column` 得到可用掩码；把每帧掩码投影到加回车辆位移后的世界点云后，得到稳定的三维结论：

- 雨棚是一块约 `15.0 × 4.4 m` 的连续顶棚，顶/底高度在 `z≈5.17 m`，跨 8 个视角的高度离散度仅 `0.041 m`；
- 门卫室镜头正面位于 `s≈29.3 m`，门洞在 `t≈8.8 m`，建筑沿 `+s` 方向延伸约 `3.95 m`；
- 左侧大支柱位于 `s≈22.2 m、t≈6.68 m`；门卫室本体/转角在 3 个视角中的中位位置离散度约为 `[0.058, 0.201, 0.313] m`。

据此，`v022` 把原先朝向错误约 90° 的门卫室旋转到真实朝向，改为 `2.30 m` 宽、`3.95 m` 深、`5.0 m` 高的白色门卫室；重建浅灰底面与梁格、`15 × 4.4 m` 雨棚、大支柱、居中玻璃门、深色上方面板、蓝色告示和侧墙。

- 门卫室 Spec：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/buildings/Building_Gatehouse/spec_v004.json`
- 重建 Composite：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/composites/composites_v006.json`
- Recipe：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/derived/recipe_v022.json`
- Blender：`runtime/projects/wanchuang_ground/ground_17_raw_mathes15_20261225/outputs/ground_17_raw_mathes15_v022.blend`
- 语义与多视角证据：`visualization/left_gatehouse_iteration_v022/evidence/`
- 第 8–15 帧大门局部对照：`visualization/left_gatehouse_iteration_v022/gate_crops/`
- 15 帧总览：`visualization/left_gatehouse_iteration_v022/contact_sheet_original_vs_v022_15.jpg`

全 15 帧原始渲染平均 MAE 从 `v021` 的 `0.1791` 降至 `v022` 的 `0.1748`；第 8–15 帧平均 MAE 从 `0.1673` 降至 `0.1600`。

## 首版边界与限制

- 原数据没有实例标注，也没有真实 LiDAR；车辆和街道对象的位置来自 SAM 掩码、给定深度反投影点云与图像审查的组合。
- 只有一台前视相机，因此建筑背面、部分深度、车辆宽度和遮挡区域采用带置信度的几何假设。
- 建筑和街道体块用于建立首版可构建场景，并非高保真精修结果；本检查点没有继续执行 audit、fix、render 或 delivery。
- 右坡道挡墙与金属栏杆、门卫室悬挑雨棚、花箱、闸杆和不可读标牌已登记为 `omitted`，没有被替换成语义错误的 Geo 类型。
- 相机适配让全部帧共用同一等效焦距，相对于原始单轴焦距的最大变化为 1.181 px；这是满足当前 Blender 相机模块限制所需的已知近似。原始内参逐帧保存在 `camera_rig_v001.json` 的 `K_original` 中。

# gate_23553_v3_notes.md — v3 工程 9 项 FAIL 的逐项取证（不改判据、不改资产）

**闸**：`gt_gate_23553_v2.py`（25 项）→ `SUMMARY pass=16 fail=9`，原文见 `gate_23553.txt`。
**对象**：`pkg/01_blend/23553_athlete_expert.blend` = v3（27,647,591 B，sha256 `562d8f6e…5749`）。
**性质**：这台闸是 2026-12-29 按 **v1 程序化木偶件** 的结构定的（要 14+ 对象、相机+三灯、GN 拖尾、4 个 TRACK_TO、gt_meta）。
v3 换成了 **MPFB 写实人体 + AI 贴图层**，上述 5 类辅助件本来就不在 v3 工程里，另有 3 项是闸的命名/取值口径对
MPFB 资产取不到值。**没有为过闸改判据，也没有为过闸改资产（改资产会推翻已公示的 sha256）**。

## A. 真缺口（6 项，如实记在 README「已知边界」与交付报告里）

| 闸项 | 闸输出 | 事实（实测） | 性质 |
|---|---|---|---|
| `obj_total` | FAIL objects=11 | v3 = 10 MESH + 1 ARMATURE（`Athlete23553_Bib / Body / Brows / Eyes / Hair / Hair_Strands / Kit / Lashes / Shoes / Teeth` + `Human.rig`）。v1 的 16 对象里含 Camera×1、Light×3、CamTarget、Stage、GNTail，v3 无这些辅助件 | 真缺口（少 5 个辅助对象） |
| `camera_light` | FAIL cameras=0 lights=0 | v3 是**渲染源件**：相机/三灯由渲染脚本现加（`render_ab.py` / `render_v3_anim.py`），不写回 .blend。包内 6 张静帧 + mp4 均为现加相机灯渲出 | 真缺口（客户直接 F12 需自加相机灯） |
| `geometry_nodes` | FAIL gn=[] | v3 无 v1 的 `Athlete23553_GNTailSpeedLines` 速度线拖尾（v1 独有） | 真缺口 |
| `constraints` | FAIL constraints=0 | v1 的 4 个 `TRACK_TO` 挂在 Camera + 三灯上，随相机灯一起没进 v3 | 真缺口（同上一条同源） |
| `gt_meta` | FAIL gt_meta=None | v3 未写 `scene["gt_meta"]`（v1 写过 JSON 串） | 真缺口 |
| `cloth_mod` | FAIL cloth_mods=[] | v3 衣物只有 `ARMATURE` + `SUBSURF`，衣物遮体靠 MPFB 的 `MASK` 修改器（Body 上 `Hide helpers` / `Delete.female_sportsuit01` / `Delete.shoes06`）；无 Solidify/Cloth/布料模拟 | 真差异（无布料模拟，v1 亦无） |

## B. 闸口径取不到值（3 项，实体确实存在 —— 已用独立探针取证）

| 闸项 | 闸输出 | 独立探针实测 | 结论 |
|---|---|---|---|
| `finger_bones` | FAIL finger_bones=0 | `probe_v3_notes.py`：**30 根手指骨** `index/middle/pinky/ring/thumb × 01-03 × l/r`（闸按名字里有没有 `finger` 子串计，MPFB 命名不含） | 口径误判，手指骨齐全（53 骨里的 30 根） |
| `face_features` | FAIL face_objs=1 `['Athlete23553_Brows']` | 五官不另起对象：唇/耳/指甲/乳头是 `Athlete23553_Body` 的材质槽（`Human.lips` / `Human.ears` / `Human.fingernails` / `Human.toenails`）；眉是独立对象 `Athlete23553_Brows`，睫毛/眉材质 `Human.eyelashes01` / `Human.eyebrow001`，牙/舌为独立网格 | 口径误判（v1 是按独立对象拆件的做法） |
| `skin_sss` | FAIL max_subsurface_weight=0.000 | `probe_sss.py`：皮肤材质 `Human.body` 用节点组，`Principled.Subsurface Weight` **是有连线**的（来自 `Math(SSSStrength)`），组输入 `SSS strength=0.95`、`SSS radius scale=0.02`、`SSS radius R/G/B=(1.0, 0.30, 0.16)`、`colorMixInStrength=0.45`。闸只读顶层 Principled 的 `default_value`（=0.0） | 口径误判，SSS 实体存在且已生效（渲染见 `05_head_closeup.png` 血色） |

## C. 与 v1 gate 的对照

- v1：`gt_gate_23553.py`（17 项）`pass=17 fail=0`，对象是程序化木偶件（无贴图，`IMAGES 0`）。
- v3：`gt_gate_23553_v2.py`（25 项，加了镜头/SSS/布料/面部/手指等 8 项硬指标）`pass=16 fail=9`。
- 两套数字不可直接比：v1 的 17 项全部围绕「程序化可编辑性」，v3 走的是「写实人体 + 贴图」路线，
  闸里针对前者结构性写死的项（相机灯/GN/约束/gt_meta/对象数）必然红。
- 若要 v3 过闸，需要**另立口径**（或把相机灯/gt_meta 写回第三版工程并重算 sha256），本轮按指示未动。

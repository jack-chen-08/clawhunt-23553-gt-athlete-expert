# README_GT — 23553 运动员角色 GT 工程（v3：A+B 材质整改 + AI 贴图层）

**平台原题（照原文，未自创名）**：`[客户代发] GT 人物/人形角色·运动员角色·专家·#14540`
**pid**：23553 · **主工程**：`pkg/01_blend/23553_athlete_expert.blend`（**27,647,591** 字节，sha256 `562d8f6ef1e5476080873292dd07946103be652da18819588bad89e5f7bb5749`）
**对象前缀**：`Athlete23553_`（10 个网格全部带此前缀；骨架为 `Human.rig`）
**版本**：**v3**（2026-12-30 刷新；v1 程序化木偶件另存 `01_blend/legacy/23553_athlete_expert_v1.blend`）
**建者**：本机 no1（程野）· 派单人：梁文倩（主控）
**生成方式**：MPFB2（MakeHuman 插件）出写实人体基模 → 材质 A+B 整改 → seedream 生图贴图层 → 六机位渲染

## 一、这是什么

一份**可编辑的 Blender 原生工程**，内容是一个**写实风格运动员角色**（男性体型、运动员体态）：
10 个分层网格 + **53 骨**骨架（含 30 根手指骨）+ 蒙皮权重 + 32 帧跑循环动作 + 未 Apply 的 SUBSURF/MASK 修改器 +
**17 个 PBR 材质** + **18 张贴图（18/18 packed，工程零外部依赖）**。

与 v1（程序化木偶件：9,127 面 / 0 贴图 / 23 骨）相比，v3 的观感升级来自三层：
1. **A 档（几何/结构）**：换成 MPFB 写实人体（Body 19,158 顶点），53 骨含完整手指链，眼球三层（巩膜图集 / 虹膜 / 角膜壳）。
2. **B 档（材质）**：皮肤 SSS（面积散射）+ 眼球三层 + 头发 alpha 发丝（`ponytail01` / `ponytail01_strands` 双层），
   服装用 ambientCG CC0 的 Fabric070 / Rubber004 法线与粗糙度图。
3. **B2 档（AI 贴图层）**：3 张自有的 seedream 生图贴图（`skin_tone.jpg` / `iris.jpg` / `hair_alpha.png`）
   + 派生 `eye_atlas_ai.png`，合成后工程内为 18 张，**18/18 packed**。

**没有任何结构被 Apply / 烘焙 / 删掉**：Subdivision、MASK 修改器、骨架与权重、动作关键帧全部以可编辑形态保留。

## 二、Blender 版本与环境

| 项 | 值 |
|---|---|
| Blender | **5.0.0**（hash `a37564c4df7a`，built 2025-11-18 11:06:54） |
| 路径 | `/mnt/c/Blender/5.0/blender.exe`（Windows 侧） |
| 渲染引擎 | `BLENDER_EEVEE`（静帧 900×1200，动画 640×480，24 fps，AgX / exposure −0.45） |
| 外部依赖 | **0**（`IMAGES 18 file (packed=18 unpacked=0)`、`LIBRARIES 0 []`） |

## 三、含哪些结构（是/否）

| 结构 | 有？ | 说明 |
|---|---|---|
| 动画 Action | 是 | `Human.rigAction`，帧 1–33，24 fps，69 条 fcurve（跑循环，时间线 frame_end=32） |
| Rig 骨架 | 是 | `Human.rig`，**53 骨**：Root / pelvis / spine_01-03 / neck_01 / head / clavicle·upperarm·lowerarm·hand ×2 / **index·middle·pinky·ring·thumb ×3 节 ×2 = 30 根手指骨** / thigh·calf·foot·ball ×2 |
| 蒙皮权重 | 是 | 10 个网格均带 `ARMATURE` 修改器（Body 206 组、Kit 36 组、Bib 10 组、Hair/Hair_Strands 各 7 组、Shoes 6 组，余 1 组） |
| 修改器（未 Apply） | 是 | SUBSURF ×8 · MASK ×3（Body 上 `Hide helpers` / `Delete.female_sportsuit01` / `Delete.shoes06`，MPFB 遮体用） |
| Geometry Nodes | **否** | v1 的速度线拖尾（GNTail）未迁到 v3 |
| 约束 | **否** | v1 的 4 个 TRACK_TO 挂在相机/灯上，v3 工程内无相机无灯（见「已知边界」） |
| 材质 | 是 | **17 个**：皮肤/唇/耳/指甲/趾甲/乳头等 7 个皮肤实例共用节点组 `Human.body`；眼（`Human.high-poly` + `Human.eye_cornea` 角膜壳）；发（`Human.ponytail01` + `ponytail01_strands`，18 节点/个）；服装（`Human.female_sportsuit01` 13 节点）；鞋（`Human.shoes06`）；眉/睫/牙/号码布 |
| 贴图 | 是 | **18 张，18/18 packed**（MakeHuman CC0 12 张 + ambientCG CC0 4 张 + **AI 生成 3 张**，其中 1 张派生合成 `ai_eye_atlas.png`；详见 `MATERIALS.md` §2 / `SOURCES.md` §7） |
| Simulation | **否** | 无物理/布料/粒子烘焙 |
| 相机灯光 | **否** | v3 是渲染源件，相机与三灯由渲染脚本现加（见「已知边界」） |
| `scene["gt_meta"]` | **否** | v3 未写（v1 有） |

## 四、结构清点（数字来自 `04_evidence/stats_23553.txt`）

| 项 | 数 | 明细 |
|---|---|---|
| 对象 | **11** | 10 MESH + 1 ARMATURE |
| 网格顶点 / 面（原始，未细分） | **35,372 / 32,012** | Body 19,158v/18,486f · Teeth 3,868/3,560 · Hair 3,718/2,676 · Hair_Strands 3,718/2,676 · Kit 1,797/1,718 · Shoes 1,594/1,532 · Eyes 1,064/1,020 · Lashes 250/184 · Brows 124/96 · Bib 81/64 |
| 骨骼 | **53** | 含 30 根手指骨 + 双脚 ball 骨 |
| Action | 1 | `Human.rigAction`，range 1.0–33.0，fcurve 数 69 |
| 材质 | **17** | 材质组 1（`Human.body` 被 7 个皮肤材质实例共用）+ 顶层 Principled 10 |
| 贴图 / packed | **18 / 18** | 无 unpacked、无外部库 |
| 修改器 | 11 | SUBSURF 8 + MASK 3 |
| 约束 / GN | 0 / 0 | 见「已知边界」 |

### 对象 → 材质 → 修改器栈

| 对象 | 顶点/面 | 材质 | 修改器栈（自上而下） |
|---|---|---|---|
| `Athlete23553_Body` | 19,158 / 18,486 | Human.body, nipple, lips, fingernails, toenails, ears, genitals | ARMATURE → MASK×3 |
| `Athlete23553_Teeth` | 3,868 / 3,560 | Human.teeth_base | ARMATURE → SUBSURF |
| `Athlete23553_Hair` | 3,718 / 2,676 | Human.ponytail01 | ARMATURE → SUBSURF |
| `Athlete23553_Hair_Strands` | 3,718 / 2,676 | Human.ponytail01_strands | ARMATURE → SUBSURF |
| `Athlete23553_Kit` | 1,797 / 1,718 | Human.female_sportsuit01 | ARMATURE → SUBSURF |
| `Athlete23553_Shoes` | 1,594 / 1,532 | Human.shoes06 | ARMATURE → SUBSURF |
| `Athlete23553_Eyes` | 1,064 / 1,020 | Human.high-poly, Human.eye_cornea | ARMATURE → SUBSURF |
| `Athlete23553_Lashes` | 250 / 184 | Human.eyelashes01 | ARMATURE → SUBSURF |
| `Athlete23553_Brows` | 124 / 96 | Human.eyebrow001 | ARMATURE → SUBSURF |
| `Athlete23553_Bib` | 81 / 64 | Athlete23553_BibMat | ARMATURE |
| `Human.rig` | ARMATURE | — | bones=53 |

### 贴图 18 张（全部 packed）

| 类别 | 文件（packed 字节） | 许可 |
|---|---|---|
| 皮肤 | young_lightskinned_female_diffuse3.png (3,884,420) · sss.png (1,452,584) · **ai_skin_tone.jpg (193,033)** | MakeHuman CC0 / **AI 生成·我方自有** |
| 眼 | **ai_eye_atlas.png (552,778)**（AI 虹膜合成进 CC0 巩膜图集） | 混合：巩膜 CC0 + 虹膜 AI 生成 |
| 头发 | ponytail01_diffuse.png (3,910,782) · **ai_hair_alpha.png (1,378,003)** | MakeHuman CC0 / **AI 生成·我方自有** |
| 服装 | female_sportsuit01_diffuse.png (1,396,429) · _ao.png (1,692,805) · _normal.png (250,945) · Fabric070_1K-JPG_NormalGL.jpg (2,491,108) · Fabric070_1K-JPG_Roughness.jpg (645,389) | MakeHuman CC0 / ambientCG CC0 |
| 鞋 | shoes06_diffuse.png (1,463,398) · Rubber004_1K-JPG_NormalGL.jpg (2,145,653) · Rubber004_1K-JPG_Roughness.jpg (759,617) | MakeHuman CC0 / ambientCG CC0 |
| 其他 | eyebrow001.png (89,619) · eyelashes01.png (91,600) · teeth.png (1,799,930) · bib_23553.png (17,220) | MakeHuman CC0 / 我方自绘 |

### 动作（32 帧跑循环，fps 24）

`Human.rigAction` 共 69 条 fcurve，range 1.0–33.0（第 33 帧 ≡ 第 1 帧，故时间线 frame_end=32，导出 mp4 用帧 1–32）。

## 五、交付包文件清单（`pkg/`）

```
01_blend/23553_athlete_expert.blend              27,647,591 B  v3 主工程（本包交付件）
01_blend/legacy/23553_athlete_expert_v1.blend      492,190 B  v1 旧件存档（留档，不作交付）
02_renders/00_contact_sheet_6views.png                     六机位联系表
02_renders/01_front.png                                    正面静立
02_renders/02_three_quarter.png                            3/4 前视
02_renders/03_side.png                                     侧面
02_renders/04_back.png                                     背面
02_renders/05_head_closeup.png                             头部特写（血色/发丝/眼）
02_renders/06_run_pose.png                                 跑姿（第 17 帧）
02_renders/eye_closeup_v3.png                              眼部特写（AI 虹膜图集）
02_renders/run_cycle_23553.mp4                   78,695 B   32 帧 640×480 24 fps 跑循环（**由 v3 重渲**）
02_renders/legacy_v1/                                      v1 五张静帧 + v1 40 帧 mp4（留档）
03_docs/README_GT.md / PROVENANCE.md / MATERIALS.md / SOURCES.md / BRIEF_23553.md / TASK_SEED.md / REPORT_no1.md
04_evidence/stats_23553.txt                     v3 结构清点（58 行）
04_evidence/gate_23553.txt                      闸原文（gt_gate_23553_v2.py，SUMMARY pass=16 fail=9）
04_evidence/gate_23553_v3_notes.md              9 项 FAIL 的逐项取证（6 真缺口 / 3 闸口径）
04_evidence/sha256_23553.txt                    v3 主工程 + 渲染 + 文档的 sha256/字节数
05_license/来源与授权.md                         来源与授权（含 AI 生成条目）
05_scripts/                                     建模/材质/渲染/统计/闸脚本
RUN_LOG.md                                      运行记录
```

## 六、打开与复现命令

```bash
# 打开（交互）
/mnt/c/Blender/5.0/blender.exe "$(wslpath -w ~/work/gt/won/23553/pkg/01_blend/23553_athlete_expert.blend)"

# 1) 结构清点（v3 口径）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/pkg/01_blend/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/stats_23553_v3.py)"

# 2) 机器闸（v2 口径 25 项）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/pkg/01_blend/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/gt_gate_23553_v2.py)"

# 3) 六机位重渲（相机灯由脚本现加，不写回 .blend）
/mnt/c/Blender/5.0/blender.exe -b "C:\Users\Administrator\gt23553\23553_athlete_expert_tex_v3.blend" \
  --python "C:\Users\Administrator\gt23553\render_ab.py"   # MODE=stills，OUTDIR=renders_ab2

# 4) 跑循环序列帧 + mp4（v3；帧 1–32）
/mnt/c/Blender/5.0/blender.exe -b "C:\Users\Administrator\gt23553\23553_athlete_expert_tex_v3.blend" \
  --python "C:\Users\Administrator\gt23553\render_v3_anim.py" -- "C:\Users\Administrator\gt23553\frames_v3"
ffmpeg -y -framerate 24 -i frames_v3/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 \
  -movflags +faststart run_cycle_23553.mp4
```

## 七、已知边界（诚实记录）

- **v3 是写实人体 + 贴图路线，不是 v1 的程序化木偶件**：面数 9,127 → 32,012、贴图 0 → 18、骨 23 → 53，
  但**没有** v1 的 Geometry Nodes 速度线拖尾、**没有**相机/三灯/TRACK_TO 约束、**没有** `scene["gt_meta"]`。
- **工程内无相机无灯**：相机与三点布光由 `render_ab.py`（静帧，MODE=stills）/`render_v3_anim.py`（动画）在渲染时临时注入，
  不写回 .blend（写回会改掉已公示的 sha256）。客户若要直接 F12 出图，需自加相机与灯；包内 7 张图 + mp4 即用该方案渲出。
- **机器闸 9 项 FAIL 已如实记录**（`04_evidence/gate_23553.txt` + `gate_23553_v3_notes.md`）：
  6 项是真缺口（对象数 11<14、无相机灯、无 GN、无约束、无 gt_meta、无布料模拟），
  3 项是闸的命名/取值口径对 MPFB 资产取不到值（30 根手指骨命名不含 `finger`；五官在 Body 材质槽里不另起对象；
  SSS 的 `Subsurface Weight` 由节点组工作流驱动，闸只读顶层默认值 0.0）。**未改判据，也未为过闸改资产。**
- **无 Simulation**（无物理/布料/粒子烘焙）；衣物遮体靠 MPFB 的 MASK 修改器，不是布尔/裁剪后的干净网格。
- 角色为成年男性体型、穿着运动套装（`female_sportsuit01` 是 MakeHuman 素材名，非性别指代）。
- 3 张 AI 贴图为 **AI 生成、无第三方许可、我方自有**（不是 CC0）；`ai_eye_atlas.png` 为混合许可（巩膜 CC0 + 虹膜 AI）。
- 动画 32 帧（v1 为 40 帧）：v3 的 `Human.rigAction` 键到第 33 帧且 33≡1，故按 32 帧整环导出。
- **历史版本**：v1（492,190 B / 9,127 面 / 0 贴图 / 16 对象 / 23 骨）保留在 `01_blend/legacy/` 与 `02_renders/legacy_v1/`，
  相关说明见 `RUN_LOG.md` 2026-12-29 条目与 `REPORT_no1.md`。

# PROVENANCE — 23553 工程来源、许可与 AI 辅助披露（**v3 现行口径**）

**对应工程**：`pkg/01_blend/23553_athlete_expert.blend` = **v3**（27,647,591 B，sha256 `562d8f6ef1e5476080873292dd07946103be652da18819588bad89e5f7bb5749`）
**pid 23553**，平台原题 `[客户代发] GT 人物/人形角色·运动员角色·专家·#14540`
**日期**：v3 = 2026-12-30（v1 = 2026-12-29）· **建者**：本机 no1（程野）· **交付对象**：梁文倩（主控）/ 客户代发方

> **版本口径**：本文件**第一～四节为 v1（程序化木偶件）的原始记录，保留不改**，仅作历史留档（v1 件已挪至
> `01_blend/legacy/23553_athlete_expert_v1.blend` 与 `02_renders/legacy_v1/`）。
> **现行交付件是 v3**，其来源与许可见下面「零」节；v3 的 AI 生成贴图披露见「五」节。

---

## 零、v3（2026-12-30）来源与许可 —— 现行交付口径

| 内容 | 来源 | 许可 | 证据 |
|---|---|---|---|
| 写实人体基模 + 53 骨骨架 + 眼/眉/睫/牙/发（ponytail01）/运动套装（female_sportsuit01）/鞋（shoes06）网格、UV、权重 | **MakeHuman 社区资产**，经 **MPFB2（MakeHuman Plugin For Blender）** 在 Blender 5.0 内生成并装配（脚本 `seed_build.py`） | **CC0 1.0 Universal**（MakeHuman / MPFB 资产与插件整体 CC0） | `03_docs/SOURCES.md` §1–§4、`03_docs/MATERIALS.md` |
| 服装 / 鞋的 法线 + 粗糙度 贴图 `Fabric070_1K-JPG_*`、`Rubber004_1K-JPG_*` | **ambientCG** 1K-JPG 套件（CC0 素材站） | **CC0 1.0** | `SOURCES.md` §5、`stats_23553.txt` IMAGES 表 |
| 3 张 AI 生成贴图 `skin_tone.jpg` / `iris.jpg` / `hair_alpha.png` + 派生 `ai_eye_atlas.png` | **火山方舟 ARK 生图模型 `doubao-seedream-5-0-flash-260915`**，我方提示词现生成（`scripts/gen_ai_assets.py`） | **AI 生成，无第三方许可，我方自有（不是 CC0）** | 见本节「五」与 `SOURCES.md` §7 |
| 动作 `Human.rigAction`（32 帧跑循环，69 fcurve） | **我方自写** `seed_anim.py`（相位公式 + `keyframe_insert`），非第三方动捕 | CC0（我方放弃主张） | `stats_23553.txt` 第 16–17 行 |
| 17 个材质节点树（皮肤 SSS、三层眼、双层发丝、服装、鞋、号码布…） | MakeHuman 默认 PBR 材质节点树 + **我方脚本整改**（`fix_ab2_tex.py` / `fix_ab2_eye.py` / `fix_ab2_tune.py` / `apply_tex_detail.py`） | CC0（我方整改部分） | `MATERIALS.md` 逐材质说明 |
| 号码布图 `bib_23553.png`（640×560） | **我方自写** `mkbib.py` 用 Pillow 现绘；数字「23553」用 Windows 自带 **Arial Bold**（`C:\Windows\Fonts\arialbd.ttf`）栅格化 | 位图为 CC0（我方自有）；**未分发字体文件本身**，仅为字形位图，不构成字体再分发 | `mkbib.py`、`stats_23553.txt` IMAGES 表 |
| 渲染 7 张 + 32 帧 mp4 | 我方 `render_ab.py`（六机位 + 头部特写）+ `render_v3_anim.py`（帧 1–32）+ 本机 ffmpeg（libx264）；相机与三灯由脚本现加，不写回 .blend | CC0 | `02_renders/`、`04_evidence/sha256_23553.txt` |

**外部依赖核查（v3）**：`IMAGES 18 file (packed=18 unpacked=0)`、`LIBRARIES 0 []` —— 18/18 packed，
工程零外部路径依赖（`04_evidence/stats_23553.txt` 第 38 / 57 行）。
**无 Audio / 无 HDRI / 无第三方动捕 / 无外部模型文件（.obj/.fbx/.glb）导入**。

## 五、AI 生成贴图披露（v3 · 如实登记，**非 CC0**）

| # | 文件（工程内名） | 尺寸/通道 | 生成日期 | 模型 | 许可 |
|---|---|---|---|---|---|
| 5.1 | `skin_tone.jpg` → 工程内 `ai_skin_tone.jpg` | 1024×1024 RGB | 2026-12-30 | `doubao-seedream-5-0-flash-260915` | **AI 生成，无第三方许可，我方自有** |
| 5.2 | `iris.jpg` → 合成进 `ai_eye_atlas.png` | 1024×1024 RGB | 2026-12-30 | 同上 | **AI 生成，无第三方许可，我方自有** |
| 5.3 | `hair_alpha.png` → 工程内 `ai_hair_alpha.png` | 1024×1024 灰度（alpha/height，Non-Color 载入） | 2026-12-30 | 同上 | **AI 生成，无第三方许可，我方自有** |
| 5.4 | `ai_eye_atlas.png`（**派生**：5.2 虹膜贴入 MakeHuman CC0 巩膜图集 `brown_eye.png` 的 UV 位） | 1024×1024 RGB | 2026-12-30 | — | **混合：巩膜底 MakeHuman CC0 + 虹膜 AI 生成（我方自有）** |

- 生成方式：`POST {ARK_BASE_URL}/images/generations`，`model=doubao-seedream-5-0-flash-260915`，
  `size=1024x1024`，`response_format=b64_json`，`n=1`，**`watermark=false`**；Bearer 凭据只从本机 `~/.hermes/.env`
  读取，不写入任何产物或日志。落盘图经像素扫描 + 目视双查**无平台水印、无文字、无 logo**。
- **三张图不含任何第三方素材成分**（不来自 MakeHuman / ambientCG / 任何素材库）；提示词原文、原始出图 sha256、
  我方后处理脚本（`post_skin.py` / `post_ai_assets.py` / `compose_eye_atlas.py`）与交付件 sha256 全部照录在
  `03_docs/SOURCES.md` §7。
- **不得写成 CC0**：这 3 张（及其派生 `ai_eye_atlas.png` 的虹膜部分）**不是 CC0**，许可口径为「AI 生成，无第三方许可，我方自有」；
  我方对出图主张自有可用权，客户可按本包许可（`05_license/来源与授权.md`）随工程使用。
- 其余 14 张贴图与全部网格/骨架/资产为 **CC0**（MakeHuman/MPFB、ambientCG），照上表登记。

---

## 以下第一～四节 = v1（2026-12-29，程序化木偶件）原始记录（历史留档）


## 一、来源：100% 自制（程序化生成）

| 内容 | 来源 | 证据 |
|---|---|---|
| 10 个网格（Body / Head / Eyes / Hair / Jersey / Shorts / Shoes / NumberBib / GNTail / Stage） | **本工程自写脚本** `scripts/build_23553.py` 用 bmesh/bpy data API 现算生成（add_sphere / add_tube / add_box + 文字曲线转网格） | 脚本 653 行，无任何 import 外部资产、无 `bpy.ops.wm.append`、无 `bpy.data.libraries` |
| 23 骨骨架 + 蒙皮权重（7 网格） | 自写：EDIT 模式建骨 + 顶点到骨段距离倒数加权（`1/d³`，top-3 归一化），逐顶点写入 vertex_groups | `evidence/stats_23553.txt` 的 vgroups 列 |
| 动作 `RunCycle_23553`（40 帧，69 fcurve） | 自写相位公式（`sin/cos of 2π(f−1)/40`）+ `keyframe_insert`，世界轴旋转换算到骨局部（`R_local = M⁻¹·R_world·M`） | 脚本内 + stats 第 20 行 |
| 材质（11 个 Principled，5 个带程序化节点） | 自写节点树（TexCoord→TexNoise→ColorRamp→BaseColor / Bump→Normal；ShoeRubber 用 Voronoi） | stats 第 24–35 行，`IMAGES 0` |
| Geometry Nodes 组 `Athlete23553_GNTailSpeedLines` | 自写 7 节点（Mesh Line→Instance on Points→Realize→Set Material） | `evidence/gn_nodes_23553.txt` |
| 渲染图 5 张 + 40 帧序列 + mp4 | 自写 `scripts/render_23553.py` + 本机 ffmpeg（libx264） | `renders/` + `evidence/sha256_23553.txt` |
| 字体字形（号码布 "23553"） | Blender 5.0 **自带内嵌 Bfont**（随 Blender 发行），字形已 convert 成网格，未分发字体文件 | 脚本 `bpy.data.curves.new(type='FONT')` 默认字体 |

**无第三方素材**（逐项核查）：
- 无外部图片/贴图（`bpy.data.images` 计数 **0**，`evidence/stats_23553.txt` 第 36 行 `IMAGES 0`）
- 无外部模型（无 .obj/.fbx/.glb 导入，脚本无 append/link）
- 无外部 HDRI/环境贴图（世界背景为纯 shader 颜色值）
- 无外部库/插件依赖（`.blend` 无 `bpy.data.libraries`，`gate` 的 `no_external_deps` 项 `PASS external=[]`）
- 无第三方音频/动作捕捉数据（动作全为公式生成）

## 二、许可

| 对象 | 许可 | 说明 |
|---|---|---|
| `23553_athlete_expert.blend` 及其中网格/骨架/动作/材质/GN | **CC0 1.0 Universal**（公有领域奉献） | 交付方（荧光智能 / 陈辉）放弃著作权主张，客户可任意使用、改作、商用、再分发，无需署名 |
| 生成脚本 `scripts/build_23553.py`、`scripts/render_23553.py`、`scripts/stats_23553.py`、`scripts/dump_gn_23553.py` | **MIT**（也可按 CC0 用，二者取宽） | 保留原作者署名（no1 / 荧光智能），其余无限制 |
| 渲染产出 `renders/*.png`、`renders/run_cycle_23553.mp4` | **CC0 1.0** | 由上述 CC0 工程直接渲出 |
| Blender 自带 Bfont 字形 | Blender 发行版自带，**未单独分发字体文件**（仅存在于 .blend 生成的网格里） | 不构成对第三方字体的再分发 |

## 三、AI 辅助披露（如实）

- **建模/骨架/蒙皮/动画/材质/节点/渲染全流程，由 AI Agent 在脚本层完成**：本机 Hermes Agent
  no1 profile（代号「程野」），模型 `deepseek-v4-flash`（provider: custom），通过
  `scripts/clawhunt.py` 类工具链与 Blender 5.0.0 headless（`-b --factory-startup --python`）交互。
- **人（陈辉 / 梁文倩）的角色**：定题、定验收口径（BRIEF / REQ）、定红线（不许自创资产名、
  不许 POST 平台）、审闸与抽检渲染。**没有任何手工雕刻、手工刷权重、手工 K 动画**。
- **没有使用生成式图像/视频模型**：5 张静帧与 40 帧序列全部是工程本身的行为式渲染
  （EEVEE），不是文生图；mp4 是 PNG 序列经 ffmpeg 直编。
- **没有复制任何对手/他人资产**：没有下载过任何竞品仓的 .blend；脚本中所有数字
  （0.955 髋高、23 骨列表、14 条速度线等）为本工程自定参数。
- **踩坑披露（供审核者识别过程真伪）**：脚本曾出现 5 处已修缺陷 ——
  ① 各体块壳层被 SUBSURF 收缩出断口（补关节球 + 手腕连接管）；② `materials.clear()` 把
  polygon 的 `material_index` 夹回 0 导致号码布全黑（改为不清槽位）；③ 短裤圆柱平底盖在裆部
  留锯齿（改椭球髋 + 无盖裤腿 + 裤口环）；④ `04_rig` 的 ghost 材质没恢复导致 `05_gn_trail`
  人物半透明（渲染脚本存/还原原材质）；⑤ 跑循环帧里 GN 拖尾在腰间露青块（anim 里隐藏 GNTail）。
  这些均留有修改前后的渲染与脚本，可复核。

## 四、可复核方式

```bash
# 1) 有没有外部依赖（应打印 IMAGES 0 + gate 项 PASS）
grep -E "^IMAGES|no_external_deps" ~/work/gt/won/23553/evidence/stats_23553.txt \
     ~/work/gt/won/23553/evidence/gate_23553.txt
# 2) 从零重建（若重建后 sha256 与 evidence/sha256_23553.txt 不同，属 Blender 版本/浮点差异，以结构清点为准）
/mnt/c/Blender/5.0/blender.exe -b --factory-startup \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/build_23553.py)"
# 3) 传输完整性
sha256sum -c ~/work/gt/won/23553/evidence/sha256_23553.txt
```

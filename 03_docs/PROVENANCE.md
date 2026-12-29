# PROVENANCE — 23553 工程来源、许可与 AI 辅助披露

**对应工程**：`23553_athlete_expert.blend`（pid 23553，平台原题 `[客户代发] GT 人物/人形角色·运动员角色·专家·#14540`）
**日期**：2026-12-29 · **建者**：本机 no1（程野）· **交付对象**：梁文倩（主控）/ 客户代发方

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

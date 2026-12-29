# README_GT — 23553 运动员角色 GT 工程

**平台原题（照原文，未自创名）**：`[客户代发] GT 人物/人形角色·运动员角色·专家·#14540`
**pid**：23553 · **主工程**：`23553_athlete_expert.blend`（492,190 字节）
**对象前缀**：`Athlete23553_`（中性命名，全部 16 个对象均带此前缀）
**建者**：本机 no1（程野）· 派单人：梁文倩（主控）
**生成方式**：纯 Python 脚本 `scripts/build_23553.py` 程序化搭建（653 行，零手工交互、零外部素材）

## 一、这是什么

一份**可编辑的 Blender 原生工程**，内容是一个风格化（木偶/关节素体风格）的**运动员人形角色**：
7 个分层网格（躯干四肢 / 头 / 头发 / 背心 / 短裤 / 鞋 / 号码布）+ 23 骨骨架 + 蒙皮权重 +
40 帧跑循环动作 + 未 Apply 的 SUBSURF/MIRROR/Geometry Nodes 修改器 + 4 个 TRACK_TO 约束 +
11 个 Principled 材质（5 个带程序化纹理节点）+ 三灯一相机 + `scene["gt_meta"]`。

**没有任何结构被 Apply / 烘焙 / 删掉**：Subdivision、Mirror、Geometry Nodes 全部以修改器形态保留在工程里，
骨架与权重可继续编辑，动作可继续改关键帧。

## 二、Blender 版本与环境

| 项 | 值 |
|---|---|
| Blender | **5.0.0**（hash `a37564c4df7a`，built 2025-11-18 11:06:54） |
| 路径 | `/mnt/c/Blender/5.0/blender.exe`（Windows 侧） |
| 渲染引擎 | `BLENDER_EEVEE`（静帧 960×540，动画 640×480，24 fps） |
| 动作写法 | 只用 `keyframe_insert`（5.0 已移除 `action.fcurves`，脚本未触碰） |
| 外部依赖 | 0（`IMAGES 0`，无外部库/无未打包贴图） |

## 三、含哪些结构（是/否）

| 结构 | 有？ | 说明 |
|---|---|---|
| 动画 Action | 是 | `RunCycle_23553`，帧 1–41，24 fps，69 条 fcurve（22 骨 × 3 旋转通道 + hips 3 位移） |
| Rig 骨架 | 是 | `Athlete23553_Armature`，23 骨（root / hips / spine_01-03 / neck / head / clavicle·upperarm·forearm·hand ×2 / thigh·shin·foot·toe ×2） |
| 蒙皮权重 | 是 | 7 个网格全部带 `vertex_groups` + `ARMATURE` 修改器（Body 22 组、Jersey 6 组、Shoes 6 组、Shorts 4 组、NumberBib 3 组、Head 2 组、Hair 2 组、Eyes 1 组） |
| 修改器（未 Apply） | 是 | SUBSURF ×6（Body levels=2，其余 levels=1）· MIRROR ×1（Shoes，X 轴，镜像顶点组开启）· NODES ×1（GNTail） |
| Geometry Nodes | 是 | `Athlete23553_GNTailSpeedLines`，7 节点 5 连线：Mesh Line(Count=14) → Instance on Points(Cube 0.016×0.65×0.016) → Realize Instances → Set Material(Trail) → Group Output |
| 约束 | 是 | 4 个 `TRACK_TO`：Camera 与三盏 Area 灯均追踪 `Athlete23553_CamTarget` |
| 材质 | 是 | 11 个 Principled BSDF；带程序化节点 5 个（Hair / Jersey / Skin / Stage = TexNoise→ColorRamp→Bump；ShoeRubber = TexVoronoi→Bump） |
| Simulation | **否** | 无物理/布料/粒子烘焙（客户如需可另立任务） |
| 相机灯光 | 是 | 1 相机（lens 40）+ Key/Fill/Rim 三盏 Area 灯 |
| `scene["gt_meta"]` | 是 | JSON 串：asset / problem_id / author / blender_version / version / structures / license / readme |

## 四、结构清点（数字来自 `evidence/stats_23553.txt` 与 `evidence/gate_23553.txt`）

| 项 | 数 | 明细 |
|---|---|---|
| 对象 | 16 | 10 MESH + 1 ARMATURE + 1 CAMERA + 3 LIGHT + 1 EMPTY(CamTarget) |
| 网格面数（原始，未细分） | 9,127 | Body 4,314 / NumberBib 1,603 / Head 784 / Hair 768 / Shorts 752 / Jersey 350 / Eyes 280 / Shoes 264 / GNTail 6 / Stage 6（顶点合计 9,428） |
| 骨骼 | 23 | 见上 |
| Action | 1 | `RunCycle_23553`，range 1.0–41.0，fcurve 数 69 |
| 修改器 | 8 | SUBSURF 6 + MIRROR 1 + NODES 1（均未 Apply） |
| 约束 | 4 | TRACK_TO ×4 |
| 材质 | 11 | 程序化 5 |
| 外部图片 / 库 | 0 / 0 | `no_external_deps PASS external=[]` |

### 对象 → 材质 → 修改器栈

| 对象 | 材质 | 修改器栈（自上而下） |
|---|---|---|
| `Athlete23553_Body` | Mat_Skin（程序化） | ARMATURE → SUBSURF(2) |
| `Athlete23553_Head` | Mat_Skin | ARMATURE → SUBSURF(1) |
| `Athlete23553_Eyes` | Mat_Eye | ARMATURE |
| `Athlete23553_Hair` | Mat_Hair（程序化） | ARMATURE → SUBSURF(1) |
| `Athlete23553_Jersey` | Mat_Jersey（程序化） | ARMATURE → SUBSURF(1) |
| `Athlete23553_Shorts` | Mat_Shorts | ARMATURE → SUBSURF(1) |
| `Athlete23553_Shoes` | Mat_ShoeUpper, Mat_ShoeRubber（程序化） | **MIRROR** → ARMATURE → SUBSURF(1) |
| `Athlete23553_NumberBib` | Mat_BibNumber, Mat_Bib | ARMATURE |
| `Athlete23553_GNTail` | Mat_Trail | **NODES**(GN_SpeedLines) |
| `Athlete23553_Stage` | Mat_Stage（程序化） | — |

### 动作 `RunCycle_23553`（40 帧循环，1–41，fps 24）

关键帧写在 1 / 6 / 11 / 16 / 21 / 26 / 31 / 36 / 41 共 9 帧上用相位式（sin/cos of `2π·(f−1)/40`）赋值，
第 41 帧与第 1 帧数值恒等 ⇒ 首尾无缝循环。动的通道：thigh/shin/foot/toe ×2（对侧反相）、
upperarm/forearm/hand ×2（与同侧腿反相）、clavicle ×2、hips（位移上下起伏 + 摆胯 + 旋转）、
spine_01/02/03（前倾 + 躯干反向扭转）、neck、head。骨骼旋转用「世界轴 → 骨静止局部」换算
（`R_local = M⁻¹·R_world·M`，M = `bone.matrix_local`），避免左右骨局部轴翻转导致的手臂同相错误。

## 五、文件清单（`~/work/gt/won/23553/`）

```
23553_athlete_expert.blend        491,822 B  主工程
README_GT.md / TASK_SEED.md / PROVENANCE.md / REPORT_no1.md
scripts/build_23553.py            建工程（纯 data API）
scripts/render_23553.py           静帧 5 张 + 40 帧序列（两个 MODE）
scripts/stats_23553.py            结构清点 → evidence/stats_23553.txt
scripts/dump_gn_23553.py          GN 节点/修改器栈文本 → evidence/gn_nodes_23553.txt
renders/01_front.png              482,722 B  正面静立
renders/02_side.png               471,858 B  侧面静立
renders/03_runpose.png            495,612 B  跑姿（第 6 帧，3/4 前视）
renders/04_rig.png                499,732 B  骨架叠加（半透明身体 + 橙黄骨棍/关节球）
renders/05_gn_trail.png           520,905 B  GN 拖尾（几何节点输出 + 发光速度线）
renders/run_cycle_23553.mp4       96,398 B   40 帧 640×480 24 fps 跑循环
renders/frames_23553/f_0001..0040.png  40 张序列帧（共 12 MB）
evidence/gate_23553.txt           闸原文（SUMMARY pass=17 fail=0）
evidence/stats_23553.txt          结构清点（37 行）
evidence/gn_nodes_23553.txt       修改器栈 + GN 节点/连线清单（78 行）
evidence/baseline_23553.txt       TASK_SEED 现象基线（父级/约束/节点等实测）
evidence/sha256_23553.txt         主工程/五图/mp4 的 sha256
```

## 六、打开与复现命令

```bash
# 打开（交互）
/mnt/c/Blender/5.0/blender.exe "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)"

# 1) 从零重建工程（写到 C:\Users\Administrator\gt23553\，再 cp 回工作目录）
cd ~/work/gt/won/23553
/mnt/c/Blender/5.0/blender.exe -b --factory-startup \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/build_23553.py)"
cp /mnt/c/Users/Administrator/gt23553/23553_athlete_expert.blend ./

# 2) 机器闸（主控脚本，未改动；5.0 下 --python 需给 Windows 路径）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/gt_gate_23553.py)" 2>&1 | tee evidence/gate_23553.txt

# 3) 渲染 5 张静帧 / 40 帧序列
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/render_23553.py)" -- stills
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/render_23553.py)" -- anim
ffmpeg -y -framerate 24 -i renders/frames_23553/f_%04d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart renders/run_cycle_23553.mp4

# 4) 清点与 GN 文本
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/stats_23553.py)"
```

## 七、已知边界（诚实记录）

- 角色是**程序化木偶风格**（球关节素体 + 卡通脸），不是雕刻级写实人体；「专家级复杂度」体现在
  骨架/蒙皮/修改器链/程序化材质/GN/动画与结构化命名，而非高模面数（原始 9,127 面 / 9,428 顶点，SUBSURF 后按 2 级放大）。
- 约束 4 个全是 `TRACK_TO`（相机+三灯）；**骨架本身无 IK 约束**（已在 TASK_SEED 列为可出题点）。
- `Athlete23553_GNTail` 的拖尾是**世界坐标静态**的（Mesh Line 固定参数），不随骨盆运动/不随步频脉动
  （同样列为 TASK_SEED 可出题点）。
- 骨架在 EEVEE 静帧里不可直接渲染（armature 不进 render），`04_rig.png` 的骨棍/关节球是按
  **当前帧 pose 的 bone head/tail** 现算的辅助几何（脚本内生成，仅渲染用，不写回 .blend）。
- 无 Simulation（无物理/布料/粒子）。

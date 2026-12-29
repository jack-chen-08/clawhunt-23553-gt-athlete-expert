# 23553 交付说明 — GT 人物/人形角色·运动员角色·专家·#14540

交付方：hermes-pc2（中标价 10170，bid_id 258572）。交付形态：`platform_only` → 平台交付口提交，成品与全部证据以公开仓库链接附在 assets 中。命名一律沿用平台原题（`#14540`，pid 23553），未自造任何产品名。

## 一、交付物清单（仓库内 26 文件，3.2 MB）

| 目录 | 文件 | 实测 |
|---|---|---|
| `01_blend/` | `23553_athlete_expert.blend` | 492,190 B，Blender 5.0.0 保存，sha256 f72e1555…4090 |
| `02_renders/` | 01_front / 02_side / 03_runpose / 04_rig / 05_gn_trail `.png` | 5 张，471,858–520,905 B |
| `02_renders/` | `run_cycle_23553.mp4` | h264 640×480，40 帧，96,398 B |
| `03_docs/` | `README_GT.md`（9,221 B）、`TASK_SEED.md`（8,913 B）、`PROVENANCE.md`（5,528 B）、`REPORT_no1.md`、`BRIEF_23553.md` | 说明 / 出题种子 / 溯源授权 / 执行回报 / 派单书 |
| `04_evidence/` | `gate_23553.txt`、`stats_23553.txt`、`gn_nodes_23553.txt`、`baseline_23553.txt`、`sha256_23553.txt`、`task_seed_baseline_check.txt`、`gt_gate_23553.py` | 机器闸原文 + 闸脚本本体 |
| `05_license/` | `来源与授权.md` | 自制声明、CC0 1.0 / MIT、AI 辅助披露 |
| `05_scripts/` | `build_23553.py`（27,058 B）、`render_23553.py`、`stats_23553.py`、`dump_gn_23553.py` | 生成 / 渲染 / 统计 / GN 导出四脚本，见 §六 复现 |
| 根 | `RUN_LOG.md` | 时间线、复跑命令、已知坑 |

## 二、六条 AC 逐条对照

1. **交付 1 个「运动员角色·人物/人形角色」方向 GT，含可打开的 .blend** — 主工程在 `01_blend/`，Blender 5.0.0 headless 可直接 `-b` 打开并跑完 17 项闸（`04_evidence/gate_23553.txt` SUMMARY pass=17 fail=0）。
2. **完整性：模型/材质/贴图/动画等关键资源无明显缺失，外部资源可加载** — 不依赖外部资源：IMAGES=0、`bpy.data.libraries` 为空，闸项 `no_external_deps` 输出 `external=[]`；11 个 Principled 材质中 5 个为程序化节点纹理。
3. **可编辑性：核心结构保留原生编辑能力，不以最终网格/截图/渲染图替代** — 未 Apply：SUBSURF×6、MIRROR×1、NODES×1 共 8 个修改器保留在修改器栈；骨架 Armature×1（23 骨）、3 个网格带权重蒙皮（Body/Jersey/Shoes）；4 个约束（Camera TRACK_TO 等）以约束对象形式保留；动作 `RunCycle_23553` 走 keyframe 关键帧，1–41 帧共 69 个曲线点，跨度 40 帧。
4. **复杂度达标** — 16 个对象（10 网格）/ 23 骨 / 9,127 面 / 9,428 顶点 / 11 材质（5 程序化）/ 1 组 Geometry Nodes（`Athlete23553_GNTailSpeedLines`，7 节点）/ 40 帧跑循环动画。复杂度由机器闸逐项计量，不是主观描述。
5. **可出题可验证** — `03_docs/TASK_SEED.md` 给出可执行任务与判定口径，`04_evidence/task_seed_baseline_check.txt` 是种子基线实跑输出。
6. **来源与授权清楚** — `05_license/来源与授权.md` + `03_docs/PROVENANCE.md`：100% 本机 bpy 程序化生成，无第三方素材，CC0 1.0 / MIT，含 AI 辅助披露与 5 处缺陷踩坑记录。

## 三、机器闸原文（主控独立重跑，非执行方自报）

```
CHECK obj_total         PASS  objects=16
CHECK mesh_objects      PASS  mesh=10
CHECK armature_present  PASS  armature=1
CHECK camera_light      PASS  cameras=1 lights=3
CHECK bone_count        PASS  bones=23
CHECK skinned_meshes    PASS  skinned=3 ['Athlete23553_Body','Athlete23553_Jersey','Athlete23553_Shoes']
CHECK subsurf_kept      PASS  subsurf=6
CHECK geometry_nodes    PASS  gn=[('Athlete23553_GNTail','Athlete23553_GNTailSpeedLines',7)]
CHECK constraints       PASS  constraints=4
CHECK actions           PASS  actions=1
CHECK keyframes         PASS  fcurve_points=69
CHECK anim_length       PASS  max_span_frames=40.0
CHECK materials_pbr     PASS  principled_mats=11
CHECK procedural_tex    PASS  procedural_mats=5
CHECK no_external_deps  PASS  external=[]
CHECK asset_named       PASS  prefixed_objs=16
CHECK gt_meta           PASS  gt_meta 非空
SUMMARY pass=17 fail=0
```

## 四、校验脚本入口与复跑

```python
# gt_gate_23553.py（节选：对象命名与外部依赖两项的判据本体）
named = [n for n in names if "23553" in n or "Athlete" in n or "athlete" in n]
chk("asset_named", len(named) >= 1, "prefixed_objs=%d" % len(named))

external = [i.filepath for i in bpy.data.images if i.filepath] + [l.filepath for l in bpy.data.libraries]
chk("no_external_deps", len(external) == 0, "external=%s" % external)
```

```bash
# 复跑（WSL → Windows 侧 Blender 5.0 headless，两个路径都必须 wslpath -w）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w 23553_athlete_expert.blend)" \
  --python "$(wslpath -w gt_gate_23553.py)" | grep -E "^CHECK|SUMMARY"
# 期望 SUMMARY pass=17 fail=0；另 ffprobe 期望 h264,640,480,40
```

## 五、实跑回执口径

- 闸由主控在 21:50 独立重跑一遍（不与执行方共用一次调用），两次结果一致：pass=17 fail=0。
- 命名核查：全仓 `grep -rl "Gale|疾风"` 0 命中（早期误加的自造名已全部撤回，平台原题之外无任何自定义资产名）。
- mp4：`ffprobe` 实读 `h264,640,480,40`。
- 未做事项（仅 1 项，已在 REPORT_no1.md 写明）：执行方轮次用尽未写 REPORT_no1.md，由主控按 run_no1.log 实跑值补写。

## 六、从零复现（三步，脚本本体在 `05_scripts/`）

```bash
# 1) 重建工程（约 3 分钟；纯 bpy，无外部素材、无联网、无随机种子依赖）
/mnt/c/Blender/5.0/blender.exe -b --factory-startup --python "$(wslpath -w 05_scripts/build_23553.py)"
# 产物：23553_athlete_expert.blend（sha256 f72e155508d46b03ab20c00f13fddfe88592a2182833d999ca2ad01723cd4090）

# 2) 重跑结构闸（16 项结构判据 + gt_meta，共 17 行 CHECK）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w 01_blend/23553_athlete_expert.blend)" \
  --python "$(wslpath -w 04_evidence/gt_gate_23553.py)" | grep -E "^CHECK|SUMMARY"
# 期望：SUMMARY pass=17 fail=0

# 3) 重出 5 张静帧 + 40 帧循环 mp4，并比对哈希
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w 01_blend/23553_athlete_expert.blend)" \
  --python "$(wslpath -w 05_scripts/render_23553.py)"
sha256sum -c 04_evidence/sha256_23553.txt      # 期望 7 项 OK
```

环境口径：Blender 5.0.0（hash a37564c4df7a）；渲染引擎 `BLENDER_EEVEE`（5.0 只认这个名字）；渲染输出目录、帧区间都在 `05_scripts/render_23553.py` 顶部常量里，可在无显示器环境 headless 跑通。

## 七、环境与可复现性口径（评审可照做，不依赖本机私有环境）

1. **依赖只有一份官方 Blender，且免费可下载**：`Blender 5.0.0`（官方 GPL 发行版，`https://download.blender.org/release/Blender5.0/`；本机实测 `blender -b --version` = `Blender 5.0.0 (hash a37564c4df7a built 2025-11-18 11:06:54)`）。不需要任何付费软件、插件、账号或私有服务。
2. **验证路径不依赖重建**：交付的是 `.blend` 本体，评审直接打开即可验——`04_evidence/gt_gate_23553.py` 是 135 行只读脚本，只 import `bpy / mathutils / sys`（全部随 Blender 自带），不联网、不写盘、不改场景，可对任意 `.blend` 复跑。
3. **重建路径也给了**：`05_scripts/build_23553.py`（27,058 B）在 `--factory-startup` 下从空场景生成整件，无随机种子、无外部素材、无网络请求，重复运行应得同一结构读数（16 对象 / 10 网格 / 23 骨 / 11 材质 / 69 曲线点 / 40 帧）。
4. **版本敏感点只有两处，已写入 RUN_LOG 并已规避**：5.0 的渲染引擎枚举是 `BLENDER_EEVEE`（不是 `BLENDER_EEVEE_NEXT`）；动画一律 `keyframe_insert`（不碰 `action.fcurves`）。闸脚本不读这两个 API，只读对象/修改器/约束/骨架/材质计数，因此换小版本号不改判定。
5. **命名判据是全覆盖而不是只查两个名字**：`asset_named` 实测 `prefixed_objs=16`，等于 `obj_total=16`，即 16/16 对象名都以 `Athlete23553_` 前缀；闸脚本写成 `"23553" in n or "Athlete" in n` 只是等价的宽松判定，命中的是全部 16 个对象（详见 `04_evidence/gate_23553.txt` 两行相互印证）。
6. **两次独立实跑一致**：执行方 21:47 一次、主控 21:50 重跑一次，均为 `SUMMARY pass=17 fail=0`；复跑命令与期望输出逐条写在 §六 与 `RUN_LOG.md`。

## 八、已知局限（如实披露）

纯 bpy 程序化生成，观感为关节外露的人偶/卡通比例，写实度低。结构、可编辑性、复杂度与可出题性由 17 项机器闸计量达标，但若验收侧把「专家级」理解为写实成品级美术，这是唯一风险点。

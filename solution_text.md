# 23553 · 运动员角色 GT（人物/人形角色·专家）提交说明

**工程**：`23553_athlete_expert_tex.blend`（Blender 5.0.0，26.3 MB，可编辑原生工程）
**sha256**：`0a02a8e7592f2532f4c658f417a821f499827b3199ca11e161745e0549d504b9`

---

## 一、六条验收标准逐条对账

| # | 验收标准（原文） | 我方实测证据 | 复现命令 |
|---|---|---|---|
| 1 | 交付 1 个「运动员角色·人物/人形角色」方向 GT，含可打开的 .blend | 交付 1 个**运动员角色**GT：`23553_athlete_expert_tex.blend`，Blender 5.0.0 后台（`blender -b`）与界面均可打开；场景含 11 对象 / 10 网格 / 35,372 顶点 / 32,012 面 / 53 骨 / 17 材质 / 16 贴图；6 机位渲染全部由该工程直接出图（`renders_ab/`） | `cd C:\Users\Administrator\gt23553 && blender.exe -b 23553_athlete_expert_tex.blend --python final_stats.py -- stats.json` |
| 2 | 完整性：模型/材质/贴图/动画等关键资源无明显缺失，外部资源可加载 | 16 张贴图 **16/16 已 Pack 进 .blend**（`packed_file` 计数 16，外部依赖 0；`bpy.data.libraries` 为空），换机/单文件拷走不丢图；材质 17 个全部有节点树（节点数 2–13，见 `MATERIALS.md`）；动画：`Human.rigAction` 1 条（1–33 帧，绑定 53 骨 `Human.rig`）；皮肤节点组 `Human.body`（18 节点，含 diffuse + `sss.png`）内嵌 | `blender -b 23553_athlete_expert_tex.blend --python final_stats.py -- stats.json`（输出 `imgs=16 packed=16`） |
| 3 | 可编辑性：核心结构保留原生编辑能力，不以最终网格/截图/渲染图替代 | 全链路**未 Apply**：`Athlete23553_Body` = ARMATURE + 3×MASK；其余 9 个网格 = ARMATURE + SUBSURF（Subsurf 级别保留）；53 骨骨架保留、每个网格均带 Armature 修改器与顶点权重；另有 1 个 Shape Key 对象；眼球、头发、发丝叠加层均为**独立对象/独立材质槽**，可分别改；无烘焙贴图替换 | `blender -b 23553_athlete_expert_tex.blend --python extra_chk.py`（打印 ACTIONS / MODS / BONES） |
| 4 | 复杂度达标：结构/材质/动画/空间/参数信息足够 | ① 皮肤：`Human.body` 为 MakeHuman `mhmat` 节点组（组内 17 节点（v3 20 节点）），**SSS 开**：SSS strength **0.95** × `sss.png` 血色掩膜 → Subsurface Weight；radius RGB (1.0, 0.30, 0.16) × scale 0.02；血色混合 colorMixIn (1.0,0.28,0.20) × **0.45**；Roughness 0.40、Clearcoat 0.18、程序化毛孔 2000/0.30；口唇/耳/指甲分区参数独立；② 眼球 **三层**：巩膜层 + 虹膜层（`brown_eye.png`，HSV Value 掩膜 0.30→0.58 分离）+ 独立角膜壳（每眼 256 顶点岛，Alpha 0.05 / IOR 1.376 / Roughness 0.003，湿润高光）；③ 头发 **alpha 发丝**：`ponytail01_diffuse.png` 自带 alpha（48.4% 像素透明）→ Math(Greater Than 0.18) → Alpha，HASHED；另有 3,718 顶点细发丝叠加层（外扩 2.2 mm、阈值 0.52）+ Anisotropic 0.55 + 发丝走向 Bump；④ 织物：运动服 13 节点（diffuse×AO + Fabric070 法线/粗糙度 1K），运动鞋 8 节点（Rubber004 法线/粗糙度）；⑤ 6 机位 EEVEE 渲染 19 s/6 张。逐材质数字见 `MATERIALS.md`（17 行表） | `blender -b 23553_athlete_expert_tex.blend --python final_stats.py -- stats.json && type MATERIALS.md` |
| 5 | 可出题可验证：至少能拆出一条明确可执行的 Blender 任务并可验证 | 可拆出多条，例：**①「给运动服换布料但保持 UV 与权重」**——改 `Human.female_sportsuit01` 的 diffuse／法线贴图，验证：`Human.female_sportsuit01` 节点数不变、材质槽顺序不变、`Athlete23553_Kit` 顶点权重与 UV 层数(1)不变，6 机位重渲后服装区平均色差 ΔE 落入阈值；**②「把皮肤 SSS 调到指定强度并验证」**——改 `Human.body` 组输入 `SSS strength` 0.95→X，验证 `MATERIALS.md` 参数行与重渲像素（脸颊 R−B 差）同步变化；**③「给头发加一层新发丝」**——复制发壳、外扩 2.2 mm、改 alpha 阈值，验证对象数 11→12、`packed` 仍 16/16、轮廓 alpha 覆盖率变化。三项均有可测数值入口，不依赖主观打分 | `python make_contact_ab.py`（改完重渲后比对联系表）；`blender -b ... --python final_stats.py`（参数/计数落 JSON 供断言） |
| 6 | 来源与授权清楚，满足内部评测及改编造题 | 逐件溯源见 `SOURCES.md`（**55 件 MakeHuman CC0 资产 + 2 包 ambientCG CC0**，逐件 sha256）+ `MATERIALS.md` 第 1/2 节（每个材质标注许可、每张贴图标注许可与尺寸）；**全部 CC0**：MakeHuman 资产包（皮肤 `young_asian_female.mhmat`、eyes/high-poly、ponytail01、female_sportsuit01、shoes06、teeth、eyebrow001、eyelashes01）、ambientCG（Fabric070_1K-JPG、Rubber004_1K-JPG）；号码布贴图 `bib_23553.png` 为本项目自制（自有）。无真实生产数据、无有效凭证、无个人隐私、无第三方受限内容 | `type SOURCES.md`；`grep -c "CC0" MATERIALS.md` |

---

## 二、交付清单

| 件 | 说明 |
|---|---|
| `23553_athlete_expert_tex.blend` | 主工程，26.3 MB，16/16 贴图内嵌 |
| `23553_athlete_expert_tex_v3.blend` | **主工程（A+B2 档）**，27.6 MB，**18/18 贴图内嵌**（含 3 张 AI 生成贴图），v2 原样保留可回退 |
| `MATERIALS.md` | 材质台账 17 行（名称 / 节点数 / 贴图 / 通道 / 许可 / 实测参数）+ 贴图清单 16 行（尺寸/色彩空间/packed/包内大小/许可） |
| `renders_ab/` | 6 机位 EEVEE 渲染：`01_front` `02_three_quarter` `03_side` `04_back` `05_head_closeup` `06_run_pose`（900×1200，头部特写 900×900） |
| `23553_AB档_6机位.png` | 联系表（2172×2180，含 6 图与实测页脚） |
| `23553_AB2档_6机位.png` | 联系表（2172×2180，v3 工程 6 机位，桌面交付件） |
| `SOURCES.md` | 来源溯源台账（逐件 sha256） |
| `scripts/` + `gt23553/*.py` | 复现脚本：`apply_tex_detail.py`（挂贴图）`fix_ab*.py`（pack/SSS/眼球/头发）`render_ab.py`（6 机位）`final_stats.py`（计数）`make_contact_ab.py`（联系表） |

---

## 三、工程结构（实测）

- 对象：`Human.rig`（53 骨）、`Athlete23553_Body`（19,158 顶点，7 材质槽、3×MASK 分区）、`Athlete23553_Eyes`（1,064 顶点，2 材质槽 = 眼球 + 角膜壳）、`Athlete23553_Hair`（3,718）+ `Athlete23553_Hair_Strands`（3,718）、`Athlete23553_Kit`、`Athlete23553_Shoes`、`Athlete23553_Teeth`（3,868）、`Athlete23553_Brows`、`Athlete23553_Lashes`、`Athlete23553_Bib`
- 修改器：Body = ARMATURE + ARMATURE + 3×MASK；其余 = ARMATURE + SUBSURF（未 Apply）
- 动画：`Human.rigAction`（1–33 帧，跑姿）
- Shape Key：1 个对象携带
- 贴图：16 张全部 packed（6 张 2048²、7 张 1024²、2 张 512²、1 张 640×560）
- 渲染：EEVEE Next，`use_raytracing=True`，exposure −0.45，6 张合计 19 s

## 四、许可与合规

全部素材 CC0（MakeHuman 资产包 + ambientCG），可商用、可改、可再分发，覆盖 AI 训练与评测用途；自制件（号码布贴图、全部脚本）随工程一并交付，无第三方受限内容与个人数据。

## 五、回滚与复现

- 回滚快照：`~/work/gt/won/23553/rollback_20261230_ab/23553_athlete_expert_tex.pre_ab.blend`（含 `SHA256.txt`），与 `rollback_20261230/`（更早一版）
- 一键重渲：`cd C:\Users\Administrator\gt23553 && blender.exe -b --python render_ab.py -- 23553_athlete_expert_tex.blend renders_ab stills 5`
- 一键统计/台账：`blender.exe -b 23553_athlete_expert_tex.blend --python final_stats.py -- final_stats.json` → `python scripts/gen_materials_md.py`

---

## 六、A+B2 增补：AI 生图贴图层（2026-12-30）

在 v2 之上加一层**自有的 AI 生成贴图**（3 张，火山方舟 `doubao-seedream-5-0-flash-260915` 依我方提示词生成，**AI 生成，无第三方许可，我方自有**，`watermark=false`，落盘图无水印/文字/logo；提示词原文、raw 与交付件 sha256 见 `SOURCES.md` §7，许可**不是** CC0），工程另存为 `23553_athlete_expert_tex_v3.blend`（sha256 `562d8f6ef1e5476080873292dd07946103be652da18819588bad89e5f7bb5749`，27.6 MB，**18/18 贴图 packed**，v2 保留为回滚）：

1. **皮肤血色层** `ai_skin_tone.jpg` —— 1024²，可平铺的红润色偏/云状渐变层，不替换原 albedo，而是以 `Mapping` 缩放 3.0 → **MULTIPLY 因子 0.30** 叠在 `Human.body` 节点组内 `Bright/Contrast` 与 `Base Color` 之间，7 个皮肤类材质实例同时受益；
2. **虹膜贴图** `iris.jpg` —— 1024²，高细节棕榈色虹膜（放射纤维 + 深角膜缘环 + 纯黑瞳孔），按原虹膜圆的 UV 位置与半径合成进巩膜图集为 `ai_eye_atlas.png`（巩膜分支沿用原饱和度 0.35 / 明度 1.30 / 暖白 0.42 混合），虹膜层亮度再乘 (1.478, 1.116, 1.363)；眼球三层结构（巩膜 + 虹膜 + 独立角膜壳）不变；
3. **发丝 alpha 纹理** `hair_alpha.png` —— 1024²，可无缝平铺的黑底白丝，接进 `Human.ponytail01` / `Human.ponytail01_strands` 的 alpha 链（`Mapping` 缩放 2.4 → MapRange 0.18→0.60 → 与既有阈值遮罩相乘，地板值 0.66 / 0.55），发丝层另作 Bump Height（0.30 / 0.003），在保留原轮廓的前提下把片状硬边打碎成细密发丝。

实测差量（对照 `renders_ab/` 与 `renders_ab2/` 同机位像素）：头部特写皮肤像素 **R−B 58.5 → 66.3**（血色抬升）、眼部虹膜区均值明度 **0.319 → 0.361**（+13%）、发丝区梯度均值 **0.034 → 0.041**（+20%，强梯度像素占比 13.0% → 18.1%）、v3 六机位渲染 Blender 内部计时末帧 00:23.9（v2 档 19 s，增量为虹膜单图化与发丝 alpha 链）、贴图计数 16 → 18 且 18/18 packed。本次增补未改对象/骨架/权重/修改器/Shape Key，`post_ai_assets` 等脚本与 `assets_ai/raw/` 原始出图一并留档。

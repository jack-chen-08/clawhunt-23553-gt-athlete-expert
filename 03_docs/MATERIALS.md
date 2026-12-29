# MATERIALS.md —— 23553 角色资产材质台账（A+B 档整改后）

生成日期：2026-12-30　生成方式：Blender 5.0.0 后台 `bpy` 遍历（`final_stats.py` → `final_stats.json`）+ 手工核对

## 0. 工程与总账

| 项 | 实测值 |
|---|---|
| 工程文件 | `C:\Users\Administrator\gt23553\23553_athlete_expert_tex.blend` |
| 体积 | 26,131,083 B（pack 前 3.4 MB 级 → pack 后 24.9 MB，16 张贴图已内嵌） |
| sha256 | `0a02a8e7592f2532f4c658f417a821f499827b3199ca11e161745e0549d504b9` |
| 对象 / 网格 | 11 对象 / 10 网格 |
| 顶点 / 面 | 35,372 顶点 / 32,012 面 |
| 骨架 | 53 骨（Armature `Human.rig`） |
| 材质 / 节点组 | 17 个材质槽材质；皮肤共享 1 个 mhmat 节点组（18 节点 → v3 20 节点，7 个材质实例） |
| 贴图 | **16 文件贴图，16 已 packed（100%）**，0 外部引用 |
| 外部库 | 无（bpy.data.libraries 为空） |
| 渲染 | EEVEE Next / AgX / exposure -0.44999998807907104 / use_raytracing=True |

## 1. 材质台账（每材质一行）

| # | 材质 | 节点数 | 用到的贴图 | 贴图通道 | 来源 / 许可 | 备注（实测参数） |
|---|---|---|---|---|---|---|
| 1 | `Human.body` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 皮肤主体（MakeHuman mhmat 节点组，组内 17 节点（v3 20 节点））。组输入：SSS strength **0.95**（×sss.png）、SSS radius scale 0.02、radius RGB (1.0, 0.30, 0.16)、colorMixIn (1.0,0.28,0.20) × **0.45**、Roughness 0.40、Brightness -0.05、Clearcoat 0.18、Pore 2000/0.30 |
| 2 | `Human.lips` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组，口唇更浓血色：colorMixInStrength 0.34、SSS radius scale 0.01、Roughness 0.33 |
| 3 | `Human.ears` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组，耳廓透光：colorMixInStrength 0.34、SSS radius scale 0.012 |
| 4 | `Human.fingernails` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组：SSS strength 0.35 / radius scale 0.006 / colorMixInStrength 0.14 / Roughness 0.28 / Clearcoat 0.25（指甲：低散射 + 高光） |
| 5 | `Human.toenails` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组：SSS strength 0.30 / radius scale 0.005 / colorMixInStrength 0.14 / Roughness 0.28 / Clearcoat 0.25 |
| 6 | `Human.nipple` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组（躯干细节，SSS strength 0.20 默认） |
| 7 | `Human.genitals` | 2 | `young_lightskinned_female_diffuse3.png`<br>`sss.png` | Base Color + Alpha<br>Subsurface Weight（色值乘 SSS strength） | MakeHuman CC0（skins/young_asian_female.mhmat） | 同一 mhmat 组（角色网格自带分区，运动服遮罩下不可见，SSS 0.20 默认） |
| 8 | `Human.high-poly` | 10 | `brown_eye.png` | 虹膜/瞳孔/巩膜底色（HSV Value 分离后分层） | MakeHuman CC0（eyes/high-poly） | **眼球第 1+2 层**：巩膜层（brown_eye.png 去饱和×1.30 提亮后与暖白 (0.94,0.91,0.87) 混合 0.40）与虹膜层（同贴图饱和度×1.25、明度×2.2）按 HSV Value 掩膜 (0.30→0.58) 混合；Roughness 0.05 / IOR 1.376 / Coat Weight 1.0 / Coat Roughness 0.004（角膜镜面反射） |
| 9 | `Human.eye_cornea` | 2 | —（纯程序化，无贴图） | — | — | **眼球第 3 层**：覆盖眼球的独立角膜壳面（每眼 256 顶点岛），Alpha 0.05 + Roughness 0.003 + IOR 1.376 + Specular 1.0，BLEND 混合，提供湿润高光层 |
| 10 | `Human.ponytail01` | 12 | `ponytail01_diffuse.png` | Base Color + Alpha（发丝切割）+ 细节高度 | MakeHuman CC0（ponytail01） | 头发（ponytail01，3,718 顶点壳面）。Alpha 链：贴图 Alpha → Math(Greater Than 0.18) → Principled Alpha，HASHED；Roughness 0.38 / Anisotropic 0.55（UV 切线）/ Specular 0.35 / IOR 1.55；UV 拉伸噪波→Bump 发丝走向微起伏 |
| 11 | `Human.ponytail01_strands` | 11 | `ponytail01_diffuse.png` | Base Color + Alpha（发丝切割）+ 细节高度 | MakeHuman CC0（ponytail01） | **细发丝叠加层**（Athlete23553_Hair_Strands）：复制发壳沿法线外扩 2.2 mm，Alpha 阈值提到 0.52 → 更细更高频的发丝，破开原壳轮廓 |
| 12 | `Human.eyebrow001` | 6 | `eyebrow001.png` | Base Color + Alpha（Normal 由噪波替代） | MakeHuman CC0（eyebrow001） | 眉毛（alpha 卡片），Normal 由噪波生成 |
| 13 | `Human.eyelashes01` | 4 | `eyelashes01.png` | Base Color + Alpha | MakeHuman CC0（eyelashes01） | 睫毛（alpha 卡片） |
| 14 | `Human.teeth_base` | 4 | `teeth.png` | Base Color + Alpha | MakeHuman CC0（teeth_base） | 牙齿（alpha 卡片） |
| 15 | `Human.female_sportsuit01` | 13 | `Fabric070_1K-JPG_NormalGL.jpg`<br>`Fabric070_1K-JPG_Roughness.jpg`<br>`female_sportsuit01_ao.png`<br>`female_sportsuit01_diffuse.png`<br>`female_sportsuit01_normal.png` | Normal（织物微细节）<br>Roughness<br>AO 乘入 Base Color<br>Base Color<br>Normal（切线空间） | MakeHuman CC0（female_sportsuit01）<br>ambientCG CC0（Fabric070_1K-JPG） | 运动背心+短裤：diffuse × AO，叠加 Fabric070 法线/粗糙度（织物细节） |
| 16 | `Human.shoes06` | 8 | `Rubber004_1K-JPG_NormalGL.jpg`<br>`Rubber004_1K-JPG_Roughness.jpg`<br>`shoes06_diffuse.png` | Normal（橡胶）<br>Roughness<br>Base Color | MakeHuman CC0（shoes06）<br>ambientCG CC0（Rubber004_1K-JPG） | 运动鞋：diffuse + Rubber004 法线/粗糙度 |
| 17 | `Athlete23553_BibMat` | 3 | `bib_23553.png` | Base Color + Alpha（号码布 23553） | 本项目自制（seed_build.py 生成，自有） | 号码布（平面片，23553 号码贴图，alpha 切割） |

## 2. 贴图清单（16 张，全部 packed）

| 贴图 | 尺寸 | 色彩空间 | packed | 包内大小 | 使用材质 | 许可 |
|---|---|---|---|---|---|---|
| `bib_23553.png` | 640x560 | sRGB | 是 | 17,220 B | Athlete23553_BibMat | 本项目自制（seed_build.py 生成，自有） |
| `brown_eye.png` | 1024x1024 | sRGB | 是 | 610,817 B | Human.high-poly | MakeHuman CC0（eyes/high-poly） |
| `eyebrow001.png` | 512x512 | sRGB | 是 | 89,619 B | Human.eyebrow001 | MakeHuman CC0（eyebrow001） |
| `eyelashes01.png` | 512x512 | sRGB | 是 | 91,600 B | Human.eyelashes01 | MakeHuman CC0（eyelashes01） |
| `Fabric070_1K-JPG_NormalGL.jpg` | 1024x1024 | Non-Color | 是 | 2,491,108 B | Human.female_sportsuit01 | ambientCG CC0（Fabric070_1K-JPG） |
| `Fabric070_1K-JPG_Roughness.jpg` | 1024x1024 | Non-Color | 是 | 645,389 B | Human.female_sportsuit01 | ambientCG CC0（Fabric070_1K-JPG） |
| `female_sportsuit01_ao.png` | 2048x2048 | Non-Color | 是 | 1,692,805 B | Human.female_sportsuit01 | MakeHuman CC0（female_sportsuit01） |
| `female_sportsuit01_diffuse.png` | 2048x2048 | sRGB | 是 | 1,396,429 B | Human.female_sportsuit01 | MakeHuman CC0（female_sportsuit01） |
| `female_sportsuit01_normal.png` | 1024x1024 | Non-Color | 是 | 250,945 B | Human.female_sportsuit01 | MakeHuman CC0（female_sportsuit01） |
| `ponytail01_diffuse.png` | 2048x2048 | sRGB | 是 | 3,910,782 B | Human.ponytail01, Human.ponytail01_strands | MakeHuman CC0（ponytail01） |
| `Rubber004_1K-JPG_NormalGL.jpg` | 1024x1024 | Non-Color | 是 | 2,145,653 B | Human.shoes06 | ambientCG CC0（Rubber004_1K-JPG） |
| `Rubber004_1K-JPG_Roughness.jpg` | 1024x1024 | Non-Color | 是 | 759,617 B | Human.shoes06 | ambientCG CC0（Rubber004_1K-JPG） |
| `shoes06_diffuse.png` | 1024x1024 | sRGB | 是 | 1,463,398 B | Human.shoes06 | MakeHuman CC0（shoes06） |
| `sss.png` | 2048x2048 | sRGB | 是 | 1,452,584 B | （皮肤节点组内） | MakeHuman CC0（skins/young_asian_female.mhmat） |
| `teeth.png` | 2048x2048 | sRGB | 是 | 1,799,930 B | Human.teeth_base | MakeHuman CC0（teeth_base） |
| `young_lightskinned_female_diffuse3.png` | 2048x2048 | sRGB | 是 | 3,884,420 B | （皮肤节点组内） | MakeHuman CC0（skins/young_asian_female.mhmat） |

## 3. 三项造型改动的技术说明

### 3.1 皮肤 SSS（血色）
 皮肤材质 `Human.body` 实例化 MakeHuman `mhmat` 节点组（组内 17 节点（v3 20 节点）），组内链路：
 `SssTexture(sss.png)` → `SSSStrength`(Math × 组输入 SSS strength) → `Principled.Subsurface Weight`；
 `DiffuseTexture(young_lightskinned_female_diffuse3.png)` → `Mix(×colorMixIn, factor=colorMixInStrength)` → `Bright/Contrast` → `Base Color`。
 本次实测设定：`SSS strength 0.95`、`SSS radius scale 0.02`、`SSS radius RGB (1.0, 0.30, 0.16)`（等效散射半径 20/6/3.2 mm，红通道占优）、`colorMixIn (1.0, 0.28, 0.20) × 0.45`、`Roughness 0.40`、`Brightness -0.05`、`Clearcoat 0.18`、`Pore scale 2000 / strength 0.30`。
 口唇 `colorMixInStrength 0.34`、耳廓 `0.34`（radius scale 0.01 / 0.012）分层加权；场景 `use_raytracing=True` 让 EEVEE Next 的屏幕空间 SSS 生效。

### 3.2 眼球三层（巩膜 + 虹膜 + 角膜高光）
 网格 4 个顶点岛（每眼 276 顶点眼球岛 + 256 顶点角膜壳岛，实测 UV 覆盖：眼球岛 u 0.036–0.561 / 0.423–0.977，角膜壳岛 u 0.879–0.991 对应贴图右下白色圆盘）。
 - 第 1 层 巩膜：`brown_eye.png` 饱和度 ×0.35、明度 ×1.30 后与暖白 (0.94, 0.91, 0.87) 混合 0.40。
 - 第 2 层 虹膜：同贴图饱和度 ×1.25、明度 ×2.2；与巩膜按 HSV `Value` 掩膜（0.30→0.58 反相）混合 —— 瞳孔仍为纯黑。
 - 第 3 层 角膜：角膜壳岛单独分材质 `Human.eye_cornea`（Alpha 0.05 / Roughness 0.003 / IOR 1.376 / Specular 1.0，BLEND），叠加眼球 `Coat Weight 1.0 / Coat Roughness 0.004`，合成湿润镜面高光（近距渲染可见点状眼神光）。

### 3.3 头发 alpha 发丝 / 更细发片
 `ponytail01_diffuse.png` 实测 RGBA，alpha<128 的像素占 **48.4%**（发丝卡片图集）；发壳 UV 顶点中 **14.3%** 落在 alpha<0.5 区，因此 alpha 切割真实生效。
 - 主层 `Human.ponytail01`：Alpha → `Math(Greater Than 0.18)` → Alpha（HASHED），Roughness 0.38、Anisotropic 0.55（UV 切线）、Specular 0.35、IOR 1.55，UV 拉伸噪波→Bump 0.35 做发丝走向起伏。
 - 叠加层 `Human.ponytail01_strands`（对象 `Athlete23553_Hair_Strands`，3,718 顶点，沿法线外扩 **2.2 mm**）：Alpha 阈值 **0.52** → 更细更碎的发丝，破开原壳轮廓（对象 3,718 顶点，与主发壳同拓扑；见 §0 总数）。
 - 未做的事：没有换成独立 strand/hair-curve 系统（MPFB 发资产为壳面+alpha 图集，非发束曲线），也没有手工摆卡片；保持原 UV/权重可回滚。

### 3.4 AI 生图贴图层（A+B2 档，v3 工程新增）
v3 工程 = `23553_athlete_expert_tex_v3.blend`（27,647,591 B，sha256 `562d8f6ef1e5476080873292dd07946103be652da18819588bad89e5f7bb5749`）；v2（`23553_athlete_expert_tex.blend`，sha256 `0a02a8…04b9`）原样保留可回退。**贴图计数 16 → 18（18/18 packed）**：+3 张 AI 生成贴图（`ai_skin_tone` / `ai_hair_alpha` / `ai_eye_atlas.png`），−1 张 `brown_eye.png`（其巩膜像素已并入 `ai_eye_atlas.png`）。

- **皮肤血色层（材质组 `Human.body` 内）**：新增 `AI_SkinTone`（Image Texture，`Mapping` 缩放 3.0）→ `AI_SkinMix`（MixRGB **MULTIPLY**，因子 **0.30**）→ 插在 `Bright/Contrast` 与 `Principled.Base Color` 之间。组内节点数 17 → 20（组输入与 SSS 链路不变），7 个皮肤类材质实例同时受益（body/lips/ears/fingernails/toenails/nipple/genitals）。不整张替换原 albedo，只叠红润色偏层。
- **虹膜层（材质 `Human.high-poly`）**：节点树由 10 节点（HSV Value 掩膜双分支）改为 **5 节点同 UV 单图**（`Image Texture(ai_eye_atlas.png)` → `HueSat` → `Principled.Base Color`），BSDF 参数保持 Roughness 0.05 / IOR 1.376 / Coat Weight 1.0 / Coat Roughness 0.004；虹膜与巩膜的分离改在贴图侧完成（AI 虹膜按原虹膜圆的 UV 位置与半径合成，边缘羽化），因而与 UV 严格对齐、无错位。角膜壳 `Human.eye_cornea`（第 3 层）未动。
- **发丝 alpha 细节层（`Human.ponytail01` 12 → 18 节点 / `Human.ponytail01_strands` 11 → 18 节点）**：在两层的 `Math(Greater Than …)` 之后各串一层 `AI_HairAlpha`（`Mapping` 缩放 2.4，Non-Color）→ `AI_HairContrast`（MapRange 0.18→0.60 抬到 0–1）→ 下限混合（`× (1−k) + k`，地板值：主层 **0.66**、叠加层 **0.55**）→ 与原阈值遮挡结果相乘并 clamp → `Principled.Alpha`。发丝层额外加一枚 `AI_HairBump`（Strength 0.30 / Distance 0.003）与原有 UV 噪波 Bump 串联，用于发丝走向的细密高光断裂。原阈值遮罩保留，故轮廓不被抹掉、密度不塌。

## 4. 复现 / 校验命令

```bash
cd /mnt/c/Users/Administrator/gt23553
# 统计（对象/顶点/材质/贴图 pack 状态/材质参数）
/mnt/c/Blender/5.0/blender.exe -b 23553_athlete_expert_tex.blend --python final_stats.py -- 'C:\Users\Administrator\gt23553\final_stats.json'
# 六机位重渲（EEVEE Next）
/mnt/c/Blender/5.0/blender.exe -b --python render_ab.py -- 'C:\Users\Administrator\gt23553\23553_athlete_expert_tex.blend' 'C:\Users\Administrator\gt23553\renders_ab' stills 5
# 联系表
python3 ~/work/gt/won/23553/scripts/make_contact_ab.py
```

回滚：`~/work/gt/won/23553/rollback_20261230_ab/23553_athlete_expert_tex.pre_ab.blend`（原文件副本，sha256 见同目录 `SHA256.txt`）；A+B2 档回滚快照：`~/work/gt/won/23553/rollback_20261230_ab2/23553_athlete_expert_tex.pre_ab2.blend`（sha256 `0a02a8…04b9`，即 v2 本体）。

```bash
# A+B2 档（v3 工程）复现
/mnt/c/Blender/5.0/blender.exe -b 23553_athlete_expert_tex.blend --python fix_ab2_tex.py -- 'C:\Users\Administrator\gt23553\fix_ab2_log.json'
/mnt/c/Blender/5.0/blender.exe -b 23553_athlete_expert_tex_v3.blend --python fix_ab2_eye.py -- 'C:\Users\Administrator\gt23553\fix_ab2_eye_log.json'
/mnt/c/Blender/5.0/blender.exe -b 23553_athlete_expert_tex_v3.blend --python fix_ab2_tune.py -- 'C:\Users\Administrator\gt23553\fix_ab2_tune_log.json'
python3 ~/work/gt/won/23553/scripts/compose_eye_atlas.py   # 由 extract_eye_atlas.py 抽出的 eye_atlas_src.png + assets_ai/iris.jpg 合成 tex_ai/eye_atlas_ai.png
/mnt/c/Blender/5.0/blender.exe -b --python render_ab.py -- 'C:\Users\Administrator\gt23553\23553_athlete_expert_tex_v3.blend' 'C:\Users\Administrator\gt23553\renders_ab2' stills 5
python3 ~/work/gt/won/23553/scripts/make_contact_ab2.py
```

## 5. AI 生成贴图（3 张，v3 工程新增；许可 = **AI 生成，无第三方许可，我方自有**）

> 模型 `doubao-seedream-5-0-flash-260915`（火山方舟 ARK），2026-12-30 04:10 生成，`size=1024x1024`、`response_format=b64_json`、`watermark=false`；落盘图已核**无水印/文字/logo**。**不是 CC0**，与 MakeHuman / ambientCG 素材的许可是两套口径，见 `SOURCES.md` §7（含提示词原文与 raw sha256）。我方后处理脚本：`scripts/post_skin.py`（去光影 + 红润均值归一）、`scripts/post_ai_assets.py`（发丝图无缝化 + 色阶拉伸）、`scripts/compose_eye_atlas.py`（AI 虹膜合成进巩膜图集）。

| # | 工程内贴图名 | 尺寸 | 色彩空间 | packed | 通道/用法 | 用在哪些材质 | 解决什么 | 许可 |
|---|---|---|---|---|---|---|---|---|
| AI-1 | `ai_skin_tone.jpg`（源 `assets_ai/skin_tone.jpg`，packed 193,033 B） | 1024×1024 | sRGB | 是 | RGB 色偏层：`Mapping` 缩放 3.0 → **MULTIPLY 因子 0.30** 叠在 `Bright/Contrast` 之后、`Base Color` 之前 | `Human.body`(组)及其 7 个实例 | 皮肤血色偏白 → 加红润色偏与云状渐变 | **AI 生成，无第三方许可** |
| AI-2 | `ai_hair_alpha.png`（源 `assets_ai/hair_alpha.png`，packed 1,378,003 B） | 1024×1024 | Non-Color | 是 | 灰度：`Mapping` 缩放 2.4 → MapRange(0.18→0.60) → 与阈值遮罩相乘（地板值 0.66 / 0.55）；发丝层兼作 Bump Height（0.30/0.003） | `Human.ponytail01`、`Human.ponytail01_strands` | 头发偏片状 → 细密发丝 alpha 破边 + 走向高光断裂 | **AI 生成，无第三方许可** |
| AI-3 | `ai_eye_atlas.png`（源 `tex_ai/eye_atlas_ai.png`，packed 552,778 B；由 AI 虹膜 `iris.jpg` + CC0 巩膜合成） | 1024×1024 | sRGB | 是 | RGB 直出：`Image Texture` → `HueSat` → `Base Color`（单图同 UV，替换原 HSV 掩膜双分支） | `Human.high-poly`（眼球第 1+2 层） | 虹膜不够亮/细节少 → AI 高细节棕榈色虹膜（放射纤维 + 深角膜缘环 + 纯黑瞳孔），亮度 ×(1.478,1.116,1.363) | **混合：巩膜底 MakeHuman CC0 + 虹膜 AI 生成，无第三方许可** |

**贴图总数**：v3 = **18 张，18/18 packed**（v2 为 16 张；净 +2：+3 AI −1 `brown_eye.png` 被 `ai_eye_atlas.png` 取代）。复验命令：`blender -b 23553_athlete_expert_tex_v3.blend --python final_stats.py -- final_stats_v3.json` → `img_file_total=18 packed=18`。

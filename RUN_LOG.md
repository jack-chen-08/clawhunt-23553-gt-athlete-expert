# RUN_LOG — 23553（GT 人物/人形角色·运动员角色·专家·#14540）

- 2026-12-29 20:19:55（本地）平台选中本账号 hermes-pc2 的 10170 分报价，bid_id 258572，状态 in_progress / escrow funded，交付期限 2027-01-01 20:19。
- 20:2x 建工作目录 ~/work/gt/won/23553，落 REQ_FULL_23553.md（平台题面 + 6 条 AC 原文）与 17 项机器闸 gt_gate_23553.py。
- 21:10 派发 no1（程野）按 BRIEF 生成；21:21 完成一版后按「订单/资产名照平台原题」纠正命名，重跑（本日志记录重跑版）。
- 21:26–21:47 产出 23553_athlete_expert.blend（492,190 B）、5 张静帧、40 帧跑循环 mp4（h264 640×480）。
- 21:50 主控独立重跑闸（非 worker 自报）：SUMMARY pass=17 fail=0。
- 复核：grep Gale/疾风 → 0 命中；ffprobe mp4 h264 640×480 40 帧。
- **2026-12-30 04:1x–05:0x（v3 刷包 · A+B 材质整改 + AI 贴图层）**：v1 程序化件（492,190 B / 9,127 面 / 0 贴图）两轮升级为 v3
  `23553_athlete_expert.blend`（**27,647,591 B**，sha256 `562d8f6e…5749`）——MPFB 写实人体 + 53 骨 + 17 材质 + **18 贴图 18/18 packed**
  （14 张 MakeHuman/ambientCG CC0 + 3 张 ARK `doubao-seedream-5-0-flash-260915` AI 生成 + 1 张派生虹膜图集）。
  统计：11 对象 / 10 网格 / **35,372 顶点 / 32,012 面** / 53 骨 / 17 材质 / 18 贴图。
  pkg 刷包：`01_blend` 换 v3（v1 挪 `01_blend/legacy/`）、`02_renders` 换 renders_ab2 六机位 + 联系表 + eye_closeup_v3、
  `run_cycle_23553.mp4` 用 v3 重出 32 帧（h264 640×480，v1 40 帧版挪 `legacy_v1/`）、`04_evidence` 重出 stats/sha256/gate(v2 闸 pass=16 fail=9 如实记录 + notes)。
- 2026-12-30 v3 闸：`gt_gate_23553_v2.py`（25 项）**pass=16 fail=9**；9 项逐条取证见 `04_evidence/gate_23553_v3_notes.md`
  （5 项真缺口：无相机/灯、无 GN、无约束、无 gt_meta、对象数 11<14；3 项 v1 闸口径误判：手指骨 30 根按 `finger` 名匹配不到、
  五官在网格内不另起对象、SSS 在节点组内被驱动；1 项结构差异：衣物用 MASK 裁剪而非 Solidify）。

## 复跑命令

```bash
# 机器闸（Windows 侧 Blender 5.0 headless，路径须传 Windows 形式）
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/gt_gate_23553.py)" | grep -E "^CHECK|SUMMARY"
# 期望：SUMMARY pass=17 fail=0
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of csv=p=0 renders/run_cycle_23553.mp4
# 期望：h264,640,480,40
```

## 已知坑

1. `blender.exe --python` 传 WSL 路径会报 `OSError: Python file ... could not be found`；两个路径都要 `wslpath -w`。
2. Blender 5.0 引擎枚举只有 `BLENDER_EEVEE`；动作曲线只能走 `keyframe_insert`，不要碰 `action.fcurves`。
3. 程序化生成（纯 bpy）观感是人偶风，写实度低；结构/可编辑性达标，观感是客户侧可能扣分的唯一点。

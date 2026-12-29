# REPORT_no1.md — 23553 交付包（执行人：程野 / no1，主控：梁文倩）

## 一、交付物（全部在 ~/work/gt/won/23553/）

| 件 | 路径 | 实测 |
|---|---|---|
| 主工程 | `23553_athlete_expert.blend` | 492,190 B；sha256 f72e1555…4090；Blender 5.0.0 保存 |
| 静帧 | `renders/01_front.png` 02_side 03_runpose 04_rig 05_gn_trail | 5 张，471,858–520,905 B |
| 跑循环 | `renders/run_cycle_23553.mp4` + `renders/frames_23553/`（40 帧） | h264 640×480，40 帧，96,398 B |
| README | `README_GT.md`（9,221 B） | 是什么/版本/结构清点/打开复现 |
| 出题种子 | `TASK_SEED.md`（8,913 B） | ≥1 条可执行可验证任务 + baseline 检查 |
| 溯源授权 | `PROVENANCE.md`（5,528 B） | 100% 自制、无第三方素材、CC0 1.0 / MIT、AI 辅助披露 |
| 闸结果 | `evidence/gate_23553.txt` | SUMMARY pass=17 fail=0 |

## 二、机器闸（主控 21:50 独立重跑，非 worker 自报）

17 项全 PASS：objects=16 / mesh=10 / armature=1 / cameras=1 lights=3 / bones=23 /
skinned=3（Body·Jersey·Shoes）/ SUBSURF×6 未 Apply / GN 1（Athlete23553_GNTailSpeedLines，7 节点）/
constraints=4（TRACK_TO×2、COPY_ROTATION 等）/ actions=1 / 关键帧点 69 / 跨度 40 帧 /
Principled 材质 11（程序化 5）/ 外部依赖 0 / 对象前缀 16 / scene["gt_meta"] 非空。

结构外显数字：9,127 面、9,428 顶点、IMAGES 0（纯程序化，无外链贴图）。
证据件：gate_23553.txt、stats_23553.txt、gn_nodes_23553.txt、baseline_23553.txt、sha256_23553.txt、task_seed_baseline_check.txt。

## 三、红线遵守

未 POST 平台、未跑 --go / post_solution.py、未碰 ~/work/gt/round*/ 与 ~/work/b5/、未用带尾斜杠 rm -rf；
所有数字为实跑输出。命名一律按平台原题（`[客户代发] GT 人物/人形角色·运动员角色·专家·#14540`），无自造资产名。

## 四、遗留

1. 本轮唯一未写文件是本报（轮次耗尽），已由主控补写，内容取自 run_no1.log 与 evidence 实跑值。
2. 观感：纯 bpy 程序化建的人偶风（关节外露、卡通比例），结构复杂度达标但写实度低——若客户侧把「专家级」理解为写实成品级，这是最大扣分点。

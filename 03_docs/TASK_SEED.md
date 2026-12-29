# TASK_SEED — 从 23553 工程拆出的可执行可验证任务

配套基线：`evidence/baseline_23553.txt`、`evidence/stats_23553.txt`。
所有「现象」均为在本机实测的当前工程状态（数字直接取自这两个文件），非假设。
三条任务的第一条断言已在现工程上**实跑验证会红**（原文见 `evidence/task_seed_baseline_check.txt`）：
`AssertionError: A1 两条腿各 1 个 IK，实际 0` / `B1 缺 Random Value 节点` / `C1 缺节点 {...}`。

---

## 任务 1 · 给双腿加 IK 约束，让脚跟着控制器走

**现象（实测，见 `evidence/baseline_23553.txt` 第 2 行）**
```
ARM constraints 0 IK bones []
```
骨架 `Athlete23553_Armature` 23 骨**没有任何 IK 约束**，`Athlete23553_Shoes` 的鞋只能靠
`foot.L / foot.R` 的 FK 旋转驱动。要"脚踩地不滑"就得手算 foot 欧拉角，改步幅时脚底必然打滑。

**要求**
1. 新增 2 个空物体 `Athlete23553_IK_Foot.L` / `Athlete23553_IK_Foot.R`，位置贴在左右脚踝
   （等于 `foot.L/.R` 骨的 head，世界坐标 ≈ `(±0.112, 0.005, 0.095)`）。
2. 给 `shin.L` / `shin.R` 各加一个 `IK` 约束：`target =` 对应空物体，`chain_count = 2`，
   `use_tail = True`。
3. **不许删 `RunCycle_23553`**、不许 Apply 任何修改器（MIRROR / SUBSURF / NODES 保持原样）。
4. 两个 IK 空物体上各打 3 个关键帧（帧 1 / 21 / 41，Z 轴 0 → 0.12 → 0），使抬腿相位与
   原跑循环同相（帧 1 与 41 相等，保证 40 帧循环不断裂）。

**验收断言（可执行，期望值写死）**

```python
# blender -b 23553_athlete_expert.blend --python check_task1.py
import bpy
arm = bpy.data.objects["Athlete23553_Armature"]
iks = [c for c in arm.pose.bones["shin.L"].constraints if c.type == "IK"] + \
      [c for c in arm.pose.bones["shin.R"].constraints if c.type == "IK"]
assert len(iks) == 2,            "A1 两条腿各 1 个 IK，实际 %d" % len(iks)
assert all(c.chain_count == 2 for c in iks), "A2 chain_count 必须为 2"
assert all(c.target and c.target.type == "EMPTY" for c in iks), "A3 target 须为 EMPTY"
assert bpy.data.objects["Athlete23553_IK_Foot.L"].animation_data is not None, "A4 左侧 IK 空物体要有关键帧"
# A5 IK 真生效：把左脚 IK 目标抬高 0.25 m，foot.L 的 pose 位置必须真的跟着动
t = bpy.data.objects["Athlete23553_IK_Foot.L"]
p0 = arm.pose.bones["foot.L"].head.copy()
t.location.z += 0.25
bpy.context.view_layer.update()
p1 = arm.pose.bones["foot.L"].head.copy()
assert (p1 - p0).length > 0.10, "A5 IK 未生效：位移仅 %.3f" % (p1 - p0).length
# A6 不许破坏原资产：修改器链与动作仍在
mods = [m.type for m in bpy.data.objects["Athlete23553_Shoes"].modifiers]
assert mods == ["MIRROR", "ARMATURE", "SUBSURF"], "A6 修改器栈被改动: %r" % mods
assert "RunCycle_23553" in [a.name for a in bpy.data.actions], "A7 动作被删"
print("TASK1 PASS")
```

**怎么验**
```bash
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w check_task1.py)"      # 须打印 TASK1 PASS
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/gt_gate_23553.py)"   # 闸须仍 SUMMARY fail=0
```
附加看图：渲帧 1/21 两张 640×480，脚不得穿地（鞋底 z 最小值 ≥ -0.01）。

---

## 任务 2 · 让 GN 拖尾跟着骨盆走，并随步频脉动

**现象（实测，见 `evidence/baseline_23553.txt` 第 1 行）**
```
GNTAIL parent None constraints 0 anim None
```
`Athlete23553_GNTail` 的 14 条速度线由 `Athlete23553_GNTailSpeedLines` 的 Mesh Line 固定参数
（`Start Location=(-0.4,0.42,0.72)`、`Offset=(0.062,0.075,0.048)`、Cube `Size=(0.016,0.65,0.016)`）
在世界坐标里摆死：**不跟人、不随步频动**，人一往前跑拖尾就落在原地。

**要求**
1. 给拖尾加"跟随"：把 `Athlete23553_GNTail` 挂到 `hips` 骨（`parent_type='BONE'`）或加
   `COPY_LOCATION` 约束指到骨盆；两种做法任选其一。
2. 在 GN 组里加 1 个 `FunctionNodeRandomValue`（float，0.35–0.85），接到
   `Instance on Points` 的 Scale 上，使 14 条速度线长度不一致（现全为 0.65 等长）。
3. 保留现有个数（Mesh Line Count 仍为 14）与材质 `Athlete23553_Mat_Trail`。
4. 拖尾的 Z 方向仍须在角色身后（世界 y > 0.30），不得穿进身体。

**验收断言（可执行）**

```python
import bpy
ng = bpy.data.node_groups["Athlete23553_GNTailSpeedLines"]
ids = [n.bl_idname for n in ng.nodes]
assert "FunctionNodeRandomValue" in ids, "B1 缺 Random Value 节点"
inst = next(n for n in ng.nodes if n.bl_idname == "GeometryNodeInstanceOnPoints")
assert inst.inputs["Scale"].is_linked, "B2 Random Value 必须连到 Instance on Points.Scale"
assert next(n for n in ng.nodes if n.bl_idname == "GeometryNodeMeshLine") \
       .inputs["Count"].default_value == 14, "B3 Count 须保持 14"
g = bpy.data.objects["Athlete23553_GNTail"]
assert g.parent is not None or any(c.type == "COPY_LOCATION" for c in g.constraints), "B4 拖尾未跟随"
# B5 跟随真的生效：第 1 帧 vs 第 21 帧，GNTail 的世界矩阵必须不同（哪怕对象未动，父骨在动）
import bpy
sc = bpy.context.scene
sc.frame_set(1);  m1 = g.matrix_world.copy()
sc.frame_set(21); m2 = g.matrix_world.copy()
assert (m1.translation - m2.translation).length > 1e-4 or \
       (m1.to_quaternion().rotation_difference(m2.to_quaternion()).angle > 1e-3), "B5 拖尾没动"
print("TASK2 PASS")
```

**怎么验**
1. 跑上面断言脚本（须打印 `TASK2 PASS`）。
2. 跑 `gt_gate_23553.py`（须仍 `SUMMARY fail=0`，其中 `geo_nodes` 项要过）。
3. 渲 05 图 + 第 1/21 帧 640×480 各一张：拖尾与人物同向移动、无穿插。

---

## 任务 3 · 给短裤材质补程序化节点（把 2 节点材质做成带纹理的）

**现象（实测，见 `evidence/stats_23553.txt` 第 32 行）**
```
Athlete23553_Mat_Shorts  nodes=2 ['ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial']
```
全工程 11 个材质里 5 个有程序化节点（Hair/Jersey/Skin/Stage 的 TexNoise→ColorRamp→Bump、
ShoeRubber 的 Voronoi→Bump），**Shorts 只有裸 Principled**：渲染出来是纯色块，
和旁边有织纹的 Jersey 明显不搭（`03_runpose.png` 可见短裤 vs 上衣的质感断层）。

**要求**
1. 在 `Athlete23553_Mat_Shorts` 的节点树里加 `ShaderNodeTexCoord` + `ShaderNodeTexNoise`
   （Scale 15–30）+ `ShaderNodeValToRGB`（暗色两端，颜色差 ≤ 0.08 的深灰区间）+ `ShaderNodeBump`
   （Strength 0.05–0.2），按 `Jersey` 的同款接法接好（Noise.Fac→ColorRamp.Fac→Principled.Base Color；
   Noise.Fac→Bump.Height→Principled.Normal）。
2. 不许改 `Shorts` 的拓扑（面数 752 不变）、不许改它的 ARM/SUBSURF 修改器。
3. 重渲 `02_side.png` / `03_runpose.png`，两张图字节数须 > 25 KB，且与旧图**像素不同**（证明确实改到了）。

**验收断言（可执行）**

```python
import bpy
nt = bpy.data.materials["Athlete23553_Mat_Shorts"].node_tree
ids = {n.bl_idname for n in nt.nodes}
need = {"ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeBump"}
assert need <= ids, "C1 缺节点: %s" % (need - ids)
bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
assert bsdf.inputs["Base Color"].is_linked and bsdf.inputs["Normal"].is_linked, "C2 连线未接上"
assert len(bpy.data.objects["Athlete23553_Shorts"].data.polygons) == 752, "C3 拓扑被改"
assert {m.type for m in bpy.data.objects["Athlete23553_Shorts"].modifiers} == {"ARMATURE", "SUBSURF"}, "C4 修改器被改"
print("TASK3 PASS")
```
外加：`sha256(新02_side.png) != sha256(旧 af856d14…)`、`sha256(新03_runpose.png) != sha256(旧 1f8002b4…)`
（旧值见 `evidence/sha256_23553.txt`）。

**怎么验**
```bash
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/scripts/render_23553.py)" -- stills
sha256sum renders/02_side.png renders/03_runpose.png   # 须与 evidence/sha256_23553.txt 的旧值不同
/mnt/c/Blender/5.0/blender.exe -b "$(wslpath -w ~/work/gt/won/23553/23553_athlete_expert.blend)" \
  --python "$(wslpath -w ~/work/gt/won/23553/gt_gate_23553.py)"   # 须仍 SUMMARY fail=0
```

---

### 出题备注（给主控）

- 三条都可做**反向题**（给"改坏版"工程让受测者修回）或**正向题**（从现工程出发加功能）。
- 三条互不干扰，可单独出，也可组 3 连（同一工程连改三处，最后一次性过闸 + 过三组断言）。
- 断言里所有期望数字（23 骨 / 14 条线 / 752 面 / 修改器栈顺序 / 旧 sha256）都来自本机实测，
  可直接当 grader 的硬编码常量。

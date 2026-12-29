# 廊下晚读 · Veranda

住宅客厅参考工程，Blender 4.5.18 LTS，米制，1 单位 = 1 米。解压后打开 `Veranda.blend`。静态单场景，含原生修改器与位置约束，无动画、骨骼绑定、几何节点（GN）、仿真、缓存或视频。打开和渲染均无需执行脚本、联网或安装插件。

## 看空间

从入口平台降两级进入座区。窗旁是通向矮书架的留空带，右侧皮椅斜向沙发，朝向茶几和窗景。西侧庭院有独立树冠、花池与院墙。斜阳由西南进入，窗外面光补天光，书架下灯带与阅读灯分别照亮书脊和单椅。这是空间表现与建模评测模型，庭院及过道只延伸到构图所需范围，灯光为摄影布光，软包和盖毯为静态造型。无施工、受力计算或照度认证用途。

| 原生相机 | 复开渲染图 | 建议核对 |
|---|---|---|
| 01 Room | [客厅](views/01_Room.png) | 总体尺度、纸灯、沙发与书墙 |
| 02 Window | [窗边](views/02_Window.png) | 窗纱透射、庭院与日影 |
| 03 Tea | [茶几](views/03_Tea.png) | 翻开的书、陶器、滚边与织物 |
| 04 Library | [书墙](views/04_Library.png) | 移门、灯带、单椅构造 |
| 05 Plan | [俯视](views/05_Plan.png) | 正交相机近裁面切过墙体，显示入口、台阶与动线 |

在场景属性中选相机，按 F12。五图从同一原件复开渲染，Cycles、96 采样、1600 × 1200、AgX。渲染输出目录为相对路径。按小键盘 0 退出相机视图，必要时用视口右上方的叠加显示按钮显示辅助线，选中对象后用小键盘句点聚焦。

## 可编辑结构和尺度

- 23 个集合、2,372 个对象（含 1,857 个网格对象、258 个曲线对象、242 个空物体、10 盏灯和 5 台相机）、51 种材质。阵列 9 个、细分曲面 40 个、实体化 4 个，保留倒角、加权法线与 1 个位置约束。计数含框架、书页、书脊等独立部件。
- 在大纲中搜索 `Sofa`、`Reader` 或 `Coffee table`，展开父级分别编辑坐垫、木架和桌脚。选 `Down seat` 可查看细分笼与曲线滚边。书墙见集合 04、05 和 18。修改器均可在属性面板检查。
- 墙内净尺寸 7.30 × 7.30 米，下层净高 3.42 米。下层地板顶标高为 0，两级踏步顶标高 0.155 和 0.310 米，前缘间距 0.340 米。毯面标高 0.024 米，桌面 0.388 米。三块坐垫前缘与桌面后缘的 Y 向包围盒间隔约 0.478 米，不含盖毯。
- 核对 `evidence/base.json` 的 `inventory`、`reference_bounds_m` 和 `seat_table_y_gap_m`。使用文件菜单下的外部数据功能报告丢失文件。工程没有外部贴图、链接库或嵌入脚本，PNG 仅作对照。包内除清单自身外的每个文件均列于 `SHA256SUMS.txt`。

## 拆题 · 让书柜露出左格

保留原件。在大纲集合 05 选中空物体 `Screen_CTRL`，在物体属性的变换栏把位置 X 从 1.105 改为 **2.345 米**，另存为 `Moved.blend`。用 04 Library 对比，原来遮住左格的木门应移至右格。不要移动导轨和固定层板，也不要应用阵列。也可以用下面的 make 命令自动生成同一答案副本，手动和自动两种方式选一种。

原生 Limit Location 的世界 X 行程为 1.105–2.345 米。背板 X 包围范围应从 1.105–2.355 变为 2.345–3.595 米，拉手中心从 2.280 移至 3.520 米。格条保持 25 根，宽 46 毫米，节距 50 毫米。验证器在修改器求值后按网格连通性拆分格条，逐根测量世界坐标边界，并检查原始输入、约束、父子关系和固定件。长度容差为 0.5 毫米。

### 命令复验

在解压目录的可写副本中打开 PowerShell。将第一行改为本机的 Blender 可执行文件名或路径，Windows 应用别名也可用 `blender-launcher.exe`。命令仅使用 Blender 自带 Python。验证默认打印结果，模式后可加一个当前目录下尚不存在的 JSON 文件名保存报告。make 只在原始状态通过验证且目标不存在时创建副本。

```powershell
$B = 'blender'
& $B --background --factory-startup --disable-autoexec -t 4 Veranda.blend --python-exit-code 7 --python verify.py -- base
& $B --background --factory-startup --disable-autoexec -t 4 Veranda.blend --python-exit-code 7 --python verify.py -- moved
& $B --background --factory-startup --disable-autoexec -t 4 Veranda.blend --python-exit-code 7 --python verify.py -- make
& $B --background --factory-startup --disable-autoexec -t 4 Moved.blend --python-exit-code 7 --python verify.py -- moved
```

第二条特意测试未改原件，预期失败。其余应通过。测试时分别查看 `$LASTEXITCODE` 和报告中的 `status`。通过为 0，校验失败为 7。脚本执行错误也可返回 7，须核对 `errors`。若已手动另存，跳过第三条。测评时可将答案副本和 make 功能与答题端隔离。

| 输入与检查模式 | 预期 | 实测报告 |
|---|---|---|
| 原件 / base | 通过 | [base](evidence/base.json) |
| 原件 / moved | 失败，位置未变 | [unchanged](evidence/unchanged.json) |
| 改后副本 / moved | 通过，背板等右移 1.240 米 | [moved](evidence/moved.json) |
| 改后副本 / base | 失败，状态相反 | [reverse](evidence/reverse.json) |
| 脚本把原始 X 写成 2.600 / moved | 失败，求值虽被夹到 2.345，原始输入越界 | [over](evidence/over.json) |
| 改后把 Screen_blade 的阵列数量改成 24 / moved | 失败，实际只有 24 根 | [short](evidence/short.json) |

## 来源和使用范围

本单 AI 辅助原创。住宅空间、家具、灯具、陶器、庭院、抽象画和书页图形均为本项目从零构建的几何、曲线或程序节点材质。建模与复验代码为本项目编写，图像由原件渲染。使用 Blender 原生功能，无外购模型、照片、外部贴图、字体包、第三方素材库或另附的第三方代码。无真实住户、生产数据或凭证。

在依法可授权范围内，依本单及平台标准约定，允许 AI 模型训练与评测、内部分析、改写加工及改编造题。归属和生效条件依平台订单。

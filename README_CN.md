# RSDKv4 authentic menu port for S3AIR

该分支保存 Sonic 1 RSDKv4 原版菜单资源适配版源码补丁。

## 内容

- `source-parts/MainMenu.cpp.partNN`：完整修改后的 S3AIR MainMenu.cpp，按顺序拼接。
- `source-parts/MainMenu.h`：菜单触摸/动画状态字段。
- `tools/import_rsdkv4_s1_menu_assets.py`：从用户自己的解密 ZIP 中按 RSDKv4 路径哈希导入原版 PNG 和 R3D 文件。
- `tools/assemble_source.py`：将 MainMenu.cpp 分段合并为源码文件。

## 手机端流程

1. 下载此分支 ZIP。
2. 运行 `python tools/assemble_source.py .`，生成 `Oxygen/sonic3air/source/sonic3air/menu/MainMenu.cpp` 与 `MainMenu.h`。
3. 运行资源导入器，把自己的 `Sonic1_Data_rsdk_unpacked.zip` 导入 S3AIR 工程。
4. 对照你的当前 S3AIR 源码版本检查差异后再构建。

## 资源与实现说明

仓库不包含 Sonic 原版 PNG、R3D 模型或解密游戏数据。只包含可从用户本地游戏数据导入资源的工具和适配源码。

菜单渲染解析 R3D 顶点、UV、三角索引与动画帧，在 CPU 端做旋转、透视投影和深度排序，然后使用 S3AIR Drawer 绘制。该模块是菜单专用 2.5D 实现，不是通用 3D 引擎，也不代表 Mode 7 已实现。

保留 S3AIR 的主菜单入口和原生 Data Select / Act Select 路径。Android NDK 编译及设备运行尚未验证。

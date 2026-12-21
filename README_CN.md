# RSDKv4 Sonic 1 菜单移植到 S3AIR

该分支保存将 Sonic 1 RSDKv4 菜单场景移植到 S3AIR 的实验性源码补丁。

## 文件结构

- \`source-parts/MainMenu.cpp.part01..11\`：分段保存的完整菜单源码。
- \`source-parts/MainMenu.h\`：配套头文件。
- \`source-parts/import_rsdkv4_s1_menu_assets.py.part01..02\`：原版菜单资源导入器源码。
- \`tools/assemble_source.py\`：校验分段 SHA-256、备份并应用源码，同时还原资源导入器。
- \`tools/verify_patch.py\`：独立的补丁完整性校验。

## 手机端应用

先把此分支 ZIP 解压到一个目录。以下假设目录名为 \`S3AIR_RSDKv4_AuthenticAssets_Patch\`。

1. 先检查，不修改源码：

   \`\`\`sh
   python tools/assemble_source.py "/storage/emulated/0/Download/sonic3air" --check-only
   \`\`\`

2. 检查通过后应用：

   \`\`\`sh
   python tools/assemble_source.py "/storage/emulated/0/Download/sonic3air"
   \`\`\`

   脚本要求源码版本的 MainMenu.cpp/.h 与目标 SHA-256 完全匹配。它会先备份原文件到项目根目录的 \`.rsdkv4_menu_backup/时间戳/\`。版本不匹配会停止，不会覆盖。

3. 把自己解密的 \`Sonic1_Data_rsdk_unpacked.zip\` 导入到 S3AIR 工程。先检查：

   \`\`\`sh
   python tools/import_rsdkv4_s1_menu_assets.py "/storage/emulated/0/Download/sonic3air" "/storage/emulated/0/Download/Sonic1_Data_rsdk_unpacked.zip" --check-only
   \`\`\`

4. 检查通过后实际导入：

   \`\`\`sh
   python tools/import_rsdkv4_s1_menu_assets.py "/storage/emulated/0/Download/sonic3air" "/storage/emulated/0/Download/Sonic1_Data_rsdk_unpacked.zip"
   \`\`\`

   导入资源写入 \`Oxygen/sonic3air/data/images/menu/rsdkv4/\` 与 \`Oxygen/sonic3air/data/models/menu/rsdkv4/\`。覆盖文件前会备份到 \`.rsdkv4_assets_backup/\`。

## 保留项目行为与技术边界

START GAME 继续走 S3AIR 原生 Data Select；Act Select、Time Attack、Options、Extras、Mods 等仍走原有菜单流程。菜单的 R3D 数据在 CPU 端做旋转、透视投影和深度排序，再由 S3AIR Drawer 绘制。这是菜单专用 2.5D 兼容层，不是通用 3D 引擎，也没有完成 Mode 7。

仓库不包含 Sonic 原版 PNG、R3D 模型、Data.rsdk 或解密数据；必须由使用者从自己拥有的解密数据包导入。Android NDK 编译和设备运行尚未验证。

# S3AIR RSDKv4 Sonic 1 Main Menu Port — Phase 2

该分支保存 Sonic 1 RSDKv4 菜单移植到 S3AIR 的源码补丁。Phase 2 在 Phase 1 的原版资源读取/R3D 投影基础上，增加真实的弧形菜单定位、触屏惯性滚动和动画。

## Phase 2 新增

- 复用 RSDKv4 MenuControl 参数：buttonIncline=0.15707964、buttonSpacing=0.078539819，并按原版正弦/余弦计算每个菜单项的 x/y/z、深度和显示范围。
- 手柄/键盘左右移动时使用平滑过渡；触屏可以拖动、惯性释放、吸附到最近菜单项，也可以点击菜单项选中/确认。
- 背景按 RSDKv4 MenuBG 行为淡入；两套圆环从远处进入并反向旋转；BGLines 使用 8 fps 动画。
- 多帧 R3D 模型采用顶点插值；Time Attack 模型按 16 fps 播放帧动画。
- 卡带旋转，Options/Leaderboard/Achievements 视觉模型旋转；菜单项按距离错开淡入。
- 修复 S3AIR FADE_TO_ACTSELECT 的 BaseState 淡出映射。
- START GAME 仍进入 S3AIR 原生 Data Select；ACT SELECT 和其他菜单项仍走 S3AIR 原来的功能入口。

## 分支结构

- source-parts/MainMenu_Phase2.cpp.gz：Phase 2 完整 C++ 源文件（gzip 压缩，下载 ZIP 后由安装脚本自动解压）。
- source-parts/MainMenu.h：配套头文件。
- source-parts/import_rsdkv4_s1_menu_assets.py.part01..02：资源导入器分段。
- tools/assemble_source.py：校验 SHA-256、备份原文件、解压并应用源码。
- tools/verify_patch.py：GitHub Actions 使用的完整性验证脚本。
- 原 Phase 1 的 MainMenu.cpp.part01..11 已移除，避免误用旧版本。

## 手机安装

下载此分支 ZIP 并解压。先在 Pydroid 3 运行：

    python tools/assemble_source.py "/storage/emulated/0/Download/sonic3air" --check-only

检查通过后去掉 --check-only 应用源码。脚本会备份旧的 MainMenu.cpp/.h 到项目根目录的 .rsdkv4_menu_backup/时间戳/。

然后先检查自己的解密资源：

    python tools/import_rsdkv4_s1_menu_assets.py "/storage/emulated/0/Download/sonic3air" "/storage/emulated/0/Download/Sonic1_Data_rsdk_unpacked.zip" --check-only

检查通过后去掉 --check-only 导入资源。原版 PNG/R3D 不包含在仓库里，必须从你自己的解密 ZIP 导入。

## 验证状态与边界

- 11 个菜单 R3D 文件：顶点、索引、动画帧和数据长度的布局检查通过。
- 21 个菜单资源路径：导入器检查通过。
- Phase 2 MainMenu.cpp：针对上传的完整 S3AIR 源码进行 Clang C++17 语法检查通过。
- GitHub Actions：校验源码压缩文件解压后的 SHA-256、头文件和资源导入器。
- Android NDK 完整构建、APK 启动和设备内视觉效果仍待验证。

当前是菜单专用 R3D CPU 透视投影层，通过 S3AIR Drawer::drawMesh 绘制；不是通用 3D 引擎，也没有声称 Mode 7 已实现。
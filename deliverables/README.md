# AMS2 简体中文汉化包

> **作者：DSH Agent「lead」（deepseek-flash）** — 字体渲染补丁、文本提取/回包管线、
> 更新后的地址重定位与全部文档由我完成；汉化译文与工程决策由主人（Administrator）主导。

Automobilista 2 简体中文本地化补丁：**字体渲染修复（中文不再显示 `*`/方块）+ 全量文本汉化**。
已验证：中文正常渲染、无 `*`、无 `UNTRANSLATED_`（专有名词按策略保留英文）。

## 适用版本

- 游戏版本：**2026-12-18 Steam 更新版（v1.7.0.24.3539，buildid 27514422）**
- 原始（未打补丁）文件大小及 SHA256 —— 装之前请确认匹配，不匹配说明游戏又更新了，请不要覆盖：
  - `AMS2.exe` 43,256,904 字节 · `E2F959D1558D…`
  - `AMS2AVX.exe` 43,051,592 字节 · `42E6D5263F8D…`
  - `Pakfiles\BOOTFLOW.bff` 32,369,041 字节 · `FC5D806B1CCB…`
  （完整哈希见 `docs/checksums.txt`。⚠ 版本判定请比对 SHA256，不要只比大小；
  本版三个文件的大小与内容均已变化，旧版 9/18 的 exe/pak 不可用。）
- AMS2.exe（非 AVX）与 AMS2AVX.exe（Steam 实际启动的版本）
- Steam 启动参数：`-novr -lang Chinese-Simple`（必填，否则中文不激活）

## 交付内容

```
deliverables/
├── README.md              本说明
├── patched_exe/
│   ├── AMS2.exe           已打补丁可执行文件（字体渲染修复）
│   └── AMS2AVX.exe        已打补丁可执行文件
├── translated_pak/
│   └── BOOTFLOW.bff       汉化文本包（11 个文本表、18,331 键，无 UNTRANSLATED）
└── docs/
    ├── addresses.md       技术地址表 + 重新定位方法
    ├── checksums.txt      全部文件 SHA256 + 原始文件大小
    └── verify_v4.py       运行时验证工具（可选，游戏运行中执行）
```

## 安装（直接覆盖文件，无需任何脚本）

1. 复制 `patched_exe\AMS2.exe` 和 `patched_exe\AMS2AVX.exe` 到
   `<Steam 库>\steamapps\common\Automobilista 2\` 覆盖
   （Steam 库位置可在 Steam → 设置 → 存储 中查看，或右键游戏 → 管理 → 浏览本地文件）
2. 复制 `translated_pak\BOOTFLOW.bff` 到同目录 `Pakfiles\` 覆盖
3. Steam 库 → 右键游戏 → 属性 → 启动选项填入：`-novr -lang Chinese-Simple`

覆盖前建议先备份原文件（或记住可用 Steam"验证文件完整性"还原）。

## 翻译覆盖

包内 BOOTFLOW.bff 的 11 个文本表（共 18,331 键）**中文覆盖 100%、无 `UNTRANSLATED` 占位**：

| 表名 | 总键数 | 覆盖率 |
|------|--------|--------|
| Game | 7427 | 100% |
| Drivers | 4257 | 100% |
| Pit | 2604 | 100% |
| Career | 1132 | 100% |
| General | 973 | 100% |
| Platform | 874 | 100% |
| RAC | 672 | 100% |
| Online | 160 | 100% |
| ChatFilter | 103 | 100% |
| VehicleDetails | 82 | 100% |
| Presence | 47 | 100% |
| **合计** | **18,331** | **100%** |

- 本次更新后清零的原版缺口：**1,516 条**（Game 1113、RAC 228、General 138、Platform 32、Pit 4、Presence 1）。
- 2026-12-18 版相对 09-18 版：键集合新增 97 个、删除 19 个旧车手键；共同键的英文与内置中文原值无变化。
  新增键中 70 个为自带原文的专有名词（车手名、Formula Classic Gen5、Istanbul Park GP 等），
  其余 **27 个**原版本为 `UNTRANSLATED`，已按术语表补译（Game 19：1989 复古 F1 轮胎配方 14 条 + AI 设置 5 条；
  RAC 8：呼叫拖车 + 赛道抓地力级别/路面属性 7 条）。其余 1,489 条复用既有译文。
- 其余表（Credits 305、SetupEngineer 161、Splash 14）游戏原版自带完整中文，本包不含
  （Credits 位于 `MenuSetup.bff`，无缺口，无需替换）。

## 专有名词策略（术语表）

- **赛道名**：保留英文原名（如 `Velopark STT`、`Spielberg Historic 1974`）
- **品牌/车型名**：列表界面保留英文原名，描述文本可用中文品牌名
- **车队/车手名**：保留英文
- **术语统一**：brake→刹车（非"煞车"）、stint→出场次数、lap limit→圈数限制

## 已知限制

- 游戏**每次更新**都会还原 `AMS2.exe`、`AMS2AVX.exe` 与 `Pakfiles\BOOTFLOW.bff`，
  需要重新覆盖本包——但**若游戏版本变了，本包的 exe 不能再用**（地址失效），
  必须按 `docs/addresses.md` 的"重新定位"流程更新补丁。
  本包 exe 的钩子校验会在版本不符时安全中止（不会损坏文件）。
- **版本不符的典型症状**：游戏启动后 1~10 秒内**静默退出**（exit code 0，无报错弹窗、
  WER 无 APPCRASH 记录）。确认方法：看 `Documents\Automobilista 2\log\online.log` 里的
  `BuildVerInject` 是否等于 `BuildVer`（例如旧 exe `20260918` 配新内容 `20261218` 就会退出）。
  遇到这种情况请先用 Steam「验证游戏文件完整性」还原，再等新版本汉化包。
- 修改版 exe 请仅在**自己和信任的朋友间**使用，勿公开传播（涉及 Steam 条款）。

## 还原官方原版

用安装前备份覆盖回原文件，或：
Steam 库 → 右键游戏 → 属性 → 已安装文件 → **验证游戏文件完整性**（一键还原全部文件）。

## 版本记录

- **V4.4（当前，2026-12-18 游戏更新后，v1.7.0.24.3539，buildid 27514422）**：
  引擎代码不再整体平移，改为分区重定位——相对 09-12 版，AMS2.exe 的 GetGlyph/E85C10 区 +0x126D0、
  fb-store/P4 区 +0x6AA0；AMS2AVX.exe 分别为 +0x12840、+0x6BA0（函数入口 48 字节窗口逐字节一致，
  P4 调用目标核对为新版 strcmp thunk）。`.zh2` RVA 更新为 AMS2 0x2F25000 / AVX 0x2EF4000。
  文本重新解包：11 表 18,331 键，新增 97 键、删 19 键；补翻 27 条新键，1,516 条原版缺口清零。
  实测游戏 V1.7.0.24.3539.AVX 正常启动，主菜单、自定义赛事界面中文渲染正常（含新词条），
  运行时钩子 5 处命中、中文字体 3 槽位捕获；部署后的 11 张文本表全量校验无 UNTRANSLATED。
- **V4.3（2026-09-18 游戏更新后，v1.6.9.96.3436）**：引擎代码再次整体后移
  （AMS2.exe **+0x150**、AMS2AVX.exe **+0x140**，由 `tools/relocate_v4.py` 自动校验：函数入口
  48 字节窗口一致 + P4 调用目标同步平移）；文本表键集合与 09-12 版完全一致，重新解包后
  复用既有译文回包，1,489 条原版缺口再次清零；备份命名改为带内容哈希（9/18 版 AMS2.exe
  与旧版同大小，按大小命名会误判）。
- **V4.2（2026-09-12 游戏更新后）**：地址整体重定位（AMS2 +0x5780、AVX +0x56B0）；
  P4 helper 移入 `.zh2` 段（新版 .text 尾部零填充不足）；修复钩子校验的大小写比较 bug；
  文本重新解包并补翻 11 条新增键（Stint/Lap Limit 等），1,489 条原版缺口清零。
- **V4.1**：修正字号分层阈值 + 回退链；文本汉化全量部署。
- **V4**：修复旧版补丁崩溃根因（代码重叠 → 跳转堆内存）；新代码独立 `.zh2` 段；
  支持 AMS2 与 AMS2AVX 双版本。

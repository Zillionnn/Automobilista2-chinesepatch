# AMS2 简体中文汉化包

> **作者：DSH Agent「lead」（deepseek-flash）** — 字体渲染补丁、文本提取/回包管线、
> 更新后的地址重定位与全部文档由我完成；汉化译文与工程决策由主人（Administrator）主导。

Automobilista 2 简体中文本地化补丁：**字体渲染修复（中文可正常显示）+ 全量文本汉化**。
已验证（v1.7.1.0.3567）：中文正常渲染、无 `UNTRANSLATED_`（专有名词按策略保留英文）；
另有少量字形因内置中文字体子集缺字仍显示 `*`，见“已知限制”。

## 适用版本

- 游戏版本：**2026-12-30 大更新版（v1.7.1.0.3567，buildid 27797069）**
- 原始（未打补丁）文件大小及 SHA256 —— 装之前请确认匹配，不匹配说明游戏又更新了，请不要覆盖：
  - `AMS2.exe` 43,267,144 字节 · `5943E5BA32B0…`
  - `AMS2AVX.exe` 43,061,832 字节 · `2677F93F797A…`
  - `Pakfiles\BOOTFLOW.bff` 32,375,185 字节 · `17C8DA30BCDC…`
  （完整哈希见 `docs/checksums.txt`。⚠ 版本判定请比对 SHA256，不要只比大小；
  12-30 大更新的两个 exe 与 BOOTFLOW.bff 均与上一版大小、哈希不同；旧版 exe 与旧文本包均不可用。）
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
│   └── BOOTFLOW.bff       汉化文本包（11 个文本表、18,340 键，无 UNTRANSLATED）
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

包内 BOOTFLOW.bff 的 11 个文本表（共 18,340 键）**中文覆盖 100%、无 `UNTRANSLATED` 占位**：

| 表名 | 总键数 | 覆盖率 |
|------|--------|--------|
| Game | 7434 | 100% |
| Drivers | 4257 | 100% |
| Pit | 2604 | 100% |
| Career | 1132 | 100% |
| General | 975 | 100% |
| Platform | 874 | 100% |
| RAC | 672 | 100% |
| Online | 160 | 100% |
| ChatFilter | 103 | 100% |
| VehicleDetails | 82 | 100% |
| Presence | 47 | 100% |
| **合计** | **18,340** | **100%** |

- 本次更新后清零的原版缺口：**1,520 条**（Game 1116、RAC 228、General 139、Platform 32、Pit 4、Presence 1）。
- 2026-12-30 大更新相对 12-18/19 版（原 18,331 键）：**新增 9 键**（Game +7、General +2），无删除；
  共同键仅 `Game_HelpText_MandatoryPitstop` 的英文扩写，其译文已同步重写。
  - Game 新增：3 条缺译键补译——`强制进站更换轮胎配方`、`更换轮胎配方`、新规则完整帮助文本；
    4 条 1971 S5 轮胎（`Game_Tyre_VintageS51971Slick/SlickRear/Wet/WetRear`）原版带中文，
    按术语表覆写 Slick 为「光头胎」（原版为「热熔胎」）、Wet 为「雨胎」。
  - General 新增 2 键：`Le Mans 24hr Historic 1971`（按专有名词保留原名）、`S5`（原版自带）。
- 历史：2026-12-18 版新增 97 键、删 19 个旧车手键，其中 70 条自带原文、27 条补译（Game 19、RAC 8）；
  2026-12-19 小补丁未替换 `BOOTFLOW.bff`，文本包沿用至本次大更新才被替换。
- 其余表（Credits 305、SetupEngineer 161、Splash 14）游戏原版自带完整中文，本包不含
  （Credits 位于 `MenuSetup.bff`，无缺口，无需替换）。

## 专有名词策略（术语表）

- **赛道名**：保留英文原名（如 `Velopark STT`、`Spielberg Historic 1974`）
- **品牌/车型名**：列表界面保留英文原名，描述文本可用中文品牌名
- **车队/车手名**：保留英文
- **术语统一**：brake→刹车（非"煞车"）、stint→出场次数、lap limit→圈数限制

## 已知限制

- **字形覆盖（既有，V4.4.1 实测发现）**：内置 `font_phoenix_asian_*_zh-cn.bfont` 码位表只有 1,862 个，
  少数简体字不在子集内会显示为 `*`。实测设置页虚拟现实说明里的“沉浸体验”显示为“沉*体验”
  （译文源文本正确）。这是字体子集覆盖限制，不是本次补丁地址重定位造成的，后续需换完整中文字体解决。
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

- **V4.6（当前，2026-12-30 大更新后，v1.7.1.0.3567，buildid 27797069）**：
  大更新同时替换两个 exe 与 `BOOTFLOW.bff`。原版 exe 新哈希：AMS2.exe `5943E5BA32B0…`、
  AMS2AVX.exe `2677F93F797A…`；`relocate_v4.py` 测得相对 12-19 原版**整体平移**：
  AMS2.exe **+0x1F00**、AMS2AVX.exe **+0x1FF0**（glyph/fb-store 两区一致），GetGlyph/E85C10 窗口、
  三处钩子原字节、P4 两处调用点（新 thunk AMS2 `0x141B93E64` / AVX `0x141B5E884`）全部校验通过；
  `.zh2` RVA 更新为 AMS2 0x2F28000 / AVX 0x2EF6000。补丁后 exe 为 43,269,632 / 43,064,320 字节。
  文本重新解包：11 表 18,340 键（新增 9 键、原版缺口 1,520 条），补入/覆写按上节，回包 BOOTFLOW.bff 为
  31,186,523 字节、SHA256 `A462CB981A37…`，全量自检 0 UNTRANSLATED、其他语种未变。
  实测游戏 V1.7.1.0.3567.AVX：正常启动，5 个钩子命中、3 个中文字体槽位捕获，中文设置页显示正常。
- **V4.5（2026-12-19 小补丁后，v1.7.0.25.3541，buildid 27533203）**：
  小补丁把两个 exe 换回新原版（新原版 SHA256：AMS2.exe `B273F62A4404…`、AMS2AVX.exe `D3E7D382F058…`），
  但字体相关代码地址与 12-18 版完全一致——`relocate_v4.py` 测得 glyph / fb-store 两区差值均为 0，
  GetGlyph / E85C10 48 字节窗口、三处钩子原字节、P4 两处 strcmp 调用点全部校验通过，`.zh2` RVA 也不变
  （AMS2 0x2F25000 / AVX 0x2EF4000）。因此用 V4.4.1 的 r10d 入口标记版补丁重打两个 exe 即可，
  并生成新的带哈希原版备份 `*.bak-v4-orig-43256904-B273F62A` / `*-43051592-D3E7D382`。
  `BOOTFLOW.bff` 未被更新替换，文本包沿用（18,331 键、0 UNTRANSLATED）；仅重新部署了 exe。
  实测游戏 V1.7.0.25.3541.AVX：正常启动，5 个钩子命中、3 个中文字体槽位捕获，主菜单中文正常，无 UNTRANSLATED。
- **V4.4.1（2026-12-18 游戏更新后，v1.7.0.24.3539，buildid 27514422）**：
  引擎代码不再整体平移，改为分区重定位——相对 09-12 版，AMS2.exe 的 GetGlyph/E85C10 区 +0x126D0、
  fb-store/P4 区 +0x6AA0；AMS2AVX.exe 分别为 +0x12840、+0x6BA0（函数入口 48 字节窗口逐字节一致，
  P4 调用目标核对为新版 strcmp thunk）。`.zh2` RVA 更新为 AMS2 0x2F25000 / AVX 0x2EF4000。
  文本重新解包：11 表 18,331 键，新增 97 键、删 19 键；补翻 27 条新键，1,516 条原版缺口清零。
  实测游戏 V1.7.0.24.3539.AVX 正常启动，主菜单、自定义赛事界面中文渲染正常（含新词条），
  运行时钩子 5 处命中、中文字体 3 槽位捕获；部署后的 11 张文本表全量校验无 UNTRANSLATED。
  **V4.4.1 修订**：修复共享回退例程的入口判别隐患——原先用 `edi` 的 bit31 区分 GetGlyph/E85C10，
  但 E85C10 入口的 `rdi` 是字形记录指针，bit31 不保证为 1（可能用错栈帧恢复）。现改为两个
  `.zh2` 入口跳板分别设置 `r10d=1 / 0`，共享例程按 `r10d` 分支，不再依赖指针位值；
  两 exe 重新生成并实测启动、字体槽位捕获正常。新 exe 哈希见 `docs/checksums.txt`。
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

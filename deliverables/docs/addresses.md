# 关键技术地址（V4 补丁）

游戏版本：**2026-12-30 大更新版（v1.7.1.0.3567，buildid 27797069）**。基址 0x140000000（无 ASLR，已验证）。

> **2026-12-30 大更新（V4.6，当前）**
> - 相对 12-19 原版为**整体平移**（glyph 区与 fb-store 区差值相同）：AMS2.exe **+0x1F00**、AMS2AVX.exe **+0x1FF0**。
>   GetGlyph/E85C10 48B 入口窗口、三处钩子原字节、P4 两处调用点（新 strcmp thunk：AMS2 0x141B93E64、
>   AVX 0x141B5E884）与 `.zh2` RVA 全部校验通过。新 `.zh2` RVA：AMS2 **0x2F28000**、AVX **0x2EF6000**。
> - 原始 exe SHA256：AMS2 `5943E5BA32B0…`、AVX `2677F93F797A…`；补丁后见下方两表（`A35DC0EA2D31…` / `3DB6FFB74530…`）。
>   `BOOTFLOW.bff` 也被替换：原始 32,375,185 字节、SHA256 `17C8DA30BCDC…`；已重新解包/回包为新汉化包
>   （11 表 18,340 键，SHA256 `A462CB981A37…`）。
> - **V4.4.1 起入口标记**：两处钩子不再直跳共享例程，而是先经 `.zh2` 的入口跳板
>   `GLYPH_ENTRY`（`ZH2_VA+0x230`：`mov r10d,1`）与 `MEASURE_ENTRY`（`ZH2_VA+0x240`：
>   `xor r10d,r10d`），共享例程按 `r10d` 判别调用路径，**不依赖 rdi/edi 的 bit31**。
>   原因：E85C4E 入口的 rdi 是字形记录指针，其低 32 位 bit31 不保证为 1；旧判别会在
>   指针 bit31=0 时误走 GetGlyph 路径，用错栈帧恢复（`add rsp,0x40` vs `0x20`），存在崩溃隐患。
> - ⚠ 判断版本请用 SHA256（`checksums.txt` 有原始/补丁后哈希）；不要只比文件大小或时间戳。
> - 历史：2026-12-19 小补丁相对 12-18 字体地址差值 0；2026-12-18 相对 09-12 分区平移
>   （AMS2 glyph +0x126D0 / fb-store +0x6AA0；AVX +0x12840 / +0x6BA0）；2026-09-18 相对 09-12
>   整体 +0x150/+0x140；09-12 相对 1.6.9.91 是 AMS2 +0x5780 / AVX +0x56B0。

## AMS2.exe（非 AVX）

| 项目 | 2026-12-30 地址 | 说明 |
|---|---|---|
| GetGlyph | 0x140E9F490 | 字形查询主函数 |
| glyph-fb 钩子 | 0x140E9F511 | 原字节 `74 0A 0F B7 D7` → `E9` GLYPH_ENTRY（0x142F28230，置 r10d=1） |
| GetGlyph 尾声 / ret0 | 0x140E9F51F / 0x140E9F51D | |
| E85C10（测量回退） | 0x140E9F960 | 返回可渲染该字形的字体对象 |
| E85C10 钩子 | 0x140E9F99E | 原字节 `48 85 C9 74 12` → `E9` MEASURE_ENTRY（0x142F28240，r10d=0） |
| E85C10 递归 / ret0 | 0x140E9F9A3 / 0x140E9F9B5 | |
| fb-store 钩子 | 0x140F11392 | 原字节 `49 89 85 58 03 00 00` → `E9` stub + 2 NOP |
| fb-store 续 | 0x140F11399 | `lock inc [rax+0x10]` |
| P4 缓存 strcmp | 0x140F103B1 | → `E8` P4 helper（原目标 strcmp thunk 0x141B93E64） |
| P4 槽位 strcmp | 0x140F1129F | → `E8` P4 helper（原目标 strcmp thunk 0x141B93E64） |
| .zh2 段 | RVA 0x2F28000（0x800 字节） | shared@+0、stub@+0x80、**P4@+0x100**、GLYPH_ENTRY@+0x230、MEASURE_ENTRY@+0x240、slots@+0x300 |
| 字体 size 字段 | obj+0x44 | 实测：12px=19、17px=25、31px=44（行高类指标） |
| 亚洲回退字段 | obj+0x358 | 游戏自己的关联；空时走共享例程 |

原始 43,267,144 → 补丁后 43,269,632 字节（SizeOfImage 0x2F28000 → 0x2F29000）。
原始 SHA256（2026-12-30 大更新）`5943E5BA32B0001416DE03BED2A6746DDBB266AFE514045BEF39A69DB5ECBBF4`；
补丁后 SHA256（V4.6 当前）`A35DC0EA2D316412B90F6E3A5C29C84F440F4B0071616FD2450CDA0776963B83`。

## AMS2AVX.exe（AVX 版，Steam 实际启动的）

| 项目 | 2026-12-30 地址 |
|---|---|
| GetGlyph | 0x140E97710 |
| glyph-fb 钩子 | 0x140E97791（`74 0A 0F B7 D7`）→ `E9` GLYPH_ENTRY（0x142EF6230，置 r10d=1） |
| GetGlyph 尾声 / ret0 | 0x140E9779F / 0x140E9779D |
| E85C10 | 0x140E97BE0；钩子 0x140E97C1E（`48 85 C9 74 12`）→ `E9` MEASURE_ENTRY（0x142EF6240，r10d=0） |
| E85C10 递归 / ret0 | 0x140E97C23 / 0x140E97C35 |
| fb-store 钩子 | 0x140F09412（`49 89 85 58 03 00 00`）；续 0x140F09419 |
| P4 缓存 strcmp | 0x140F08431（原目标 strcmp thunk 0x141B5E884） |
| P4 槽位 strcmp | 0x140F0931F（原目标 strcmp thunk 0x141B5E884） |
| .zh2 段 | RVA 0x2EF6000（0x800 字节），布局同上（GLYPH_ENTRY 0x142EF6230 / MEASURE_ENTRY 0x142EF6240） |
| 启动引导器 | AMS2.exe 检测 CPU 支持 AVX 即转启 AMS2AVX.exe 并退出 |

原始 43,061,832 → 补丁后 43,064,320 字节（SizeOfImage 0x2EF6000 → 0x2EF7000）。
原始 SHA256（2026-12-30 大更新）`2677F93F797AFE92D3839DC31308B410C0C2E10AAC1F033174512110EF70E886`；
补丁后 SHA256（V4.6 当前）`3DB6FFB745300AB44E11FE7B8D3DA3C9907505E150B8730CE7EDC91F5DDA802D`。

## 与旧版 V4 的差异（P4 helper 位置）

旧版（2026-08 以前）把 P4 helper（303 字节）放在 `.text` 尾部的零填充空洞，
并把 `.text` 的 VirtualSize 提升到 RawSize 以便该区域保持映射。

**2026-09 起 `.text` 尾部只剩 244 字节零填充，放不下 303 字节**，因此 P4 helper 改为放进
`.zh2` 段（段大小 0x400 → 0x800，slots 由 +0x0C0 移到 +0x300），不再需要 .text VSize 修补。
两个 exe 现在使用同一套 `.zh2` 布局。

## 共享例程逻辑（两个版本相同，V4.4.1 入口标记版）

```
入口跳板（.zh2，V4.4.1 起）：
  GLYPH_ENTRY   @ZH2_VA+0x230: mov r10d,1        ; jmp shared   （来自 glyph-fb 钩子）
  MEASURE_ENTRY @ZH2_VA+0x240: xor r10d,r10d     ; jmp shared   （来自 E85C4E 钩子）
r10 是易失寄存器，且这两个钩子之后原代码都不再使用它；不要从 rdi/edi 的位值猜入口。

共享例程入口：rbx=字体, rcx=[rbx+0x358]（游戏自带关联）, rdi=字形码或字形记录, r10d=入口标记
  test rcx,rcx ; jnz done            ; 有关联直接用
  tier = f([rbx+0x44]): ≤0x17→0, ≤0x20→1, else 2
  rcx = slots[tier] ; 为空则回退 slots[1] → slots[2]
done:
  cmp rcx,rbx ; je ret0              ; 防递归（中文字体自身查自身）
  test rcx,rcx ; jz ret0
  test r10d,r10d ; jz 测量路径        ; 0=MEASURE_ENTRY，非 0=GLYPH_ENTRY
  渲染路径: movzx edx,di; call GetGlyph; jmp GetGlyph尾声
  测量路径: jmp E85C10递归点
ret0: 按 r10d 标记分别 jmp 到原版返回 0 路径
```

> V4.4 初版曾用 `test edi,edi ; js` 区分入口，这是错的：E85C4E 入口的 edi 是记录指针而非
> 形状码，bit31 可能为 0，会误走 GetGlyph 分支并用错栈帧恢复。V4.4.1 已改为入口跳板标记。

## 重新定位（游戏更新后）

```cmd
rem 0. 先用 Steam「验证游戏文件完整性」还原被覆盖的文件（拿到新原版 exe）
rem 1. 自动重定位：以最近一版原版（当前 work\orig_20261231\）为参照，
rem    扫描特征字节、按区段计算差值、校验函数窗口与 P4 调用点、算新 .zh2 RVA
python tools\relocate_v4.py
rem 2. 按输出的常量块更新 tools\patch_v4.py / tools\patch_v4_avx.py
rem 3. 打补丁（钩子字节不符会打印 ABORT 且完全不写盘，安全）
python tools\patch_v4.py
python tools\patch_v4_avx.py
```

特征字节：
- glyph-fb：`74 0A 0F B7 D7`（唯一命中）
- E85C4E：`48 8B 8B 58 03 00 00 48 85 C9 74 12`（唯一命中，钩子在匹配起点 +7）
- fb-store：`49 89 85 58 03 00 00`（唯一命中）

定位规则（2026-12-18 更新按此完成；2026-12-19 两区差值均为 0；2026-12-30 整体平移 +0x1F00 / +0x1FF0）：
- 先算 GLYPH_FB 与 FB_STORE 的字节命中差值。**若两者相同 = 整体平移**，直接对所有站点加同一差值；
  **若不同 = 分区平移**，GetGlyph/E85C10 区（含 GetGlyph 入口、尾声、ret0、E85C10 递归/ret0）
  加 GLYPH_FB 差值，fb-store/P4 区加 FB_STORE 差值。
- P4_CALL2（槽位 strcmp）：在旧版原版中取调用点前 16 / 后 20 字节为上下文（`E8 rel32` 通配），
  在新原版中唯一匹配；确认 call 目标指向新的 strcmp thunk。P4_CALL1（缓存 strcmp）与
  P4_CALL2 相距固定 0xEEE，可直接推出并校验 `E8` 与目标 thunk。
  （本次新 thunk：AMS2 0x141B93E64、AVX 0x141B5E884。）
- 校验 GetGlyph、E85C10 入口 48 字节窗口与旧版逐字节一致；校验 GLYPH_TAIL/GLYPH_RET0/
  E85C10_RECURSE/E85C10_RET0 处仍为原指令（尾声 `48 8B 5C 24 50`、`33 C0`、`48 8B D7`、`33 C0`）；
  FB_NEXT 仍为 `lock inc [rax+0x10]`（`F0 FF 40 10`）。
- `.zh2` RVA 取新版 SizeOfImage（页对齐；本次 AMS2 0x2F28000 / AVX 0x2EF6000），
  段表紧接原最后一个段头写入（原 9 个节 → 10 个），SizeOfImage 同步更新为
  `(ZH2_RVA + 0x800 + 0xFFF) & ~0xFFF`（本次 AMS2 0x2F29000 / AVX 0x2EF7000）。

补丁脚本自带校验：钩子点的原始字节不符时打印 ABORT 并**完全不写盘**，
因此版本不匹配时不会损坏 exe。

## 版本不匹配的症状（2026-09 故障复盘）

游戏更新后仍覆盖旧版 exe，启动会**静默退出（exit code 0）**，没有崩溃弹窗、
WER 里也查不到 APPCRASH。判定方法看游戏日志
`%USERPROFILE%\Documents\Automobilista 2\log\online.log`：

```
[Session][Exe Built]      Sat Sep 12 21:45:56 2026     <-- 旧版 exe
[Session][BuildVerSimple] v1.6.9.96.3436               <-- 新内容
[Session][BuildVerInject] SMSPHX.20260912.3432...      <-- exe 自带版本，与内容不一致 → 退出
```

`BuildVerInject` 与 `BuildVer` 不一致即代表 exe 版本落后，必须重新打补丁。
2026-12-18 正常版本的两者都是 `SMSPHX.20261218.3539.BLDA000.IP00`（`BuildVerSimple` = v1.7.0.24.3539）；
2026-12-19 小补丁正常版本的两者都是 `SMSPHX.20261219.3541.BLDA000.IP00`（`BuildVerSimple` = v1.7.0.25.3541）。
2026-12-30 大更新正常版本的两者都是 `SMSPHX.20261230.3567.BLDA000.IP00`（`BuildVerSimple` = v1.7.1.0.3567）。

## 崩溃历史（避免重蹈覆辙）

- **V2/V3 崩溃根因**：stub 写在 ext 尾跳指令之后 2 字节处，`49 89` 覆盖了
  `jmp 0x140E857CF` 的位移 → 变成 `jmp 0xCB2E57CF`（堆地址）→ 每次 CJK
  查询 NX 崩溃（WER 转储 `c0000005 @ cb2e57cf`）。
- **尾调用陷阱**：对 GetGlyph 用 `jmp` 尾调用时，GetGlyph 的 `ret` 会弹出
  未压栈的垃圾返回地址（堆指针）→ 必须 `call GetGlyph; jmp 尾声`。
- **跨字体字形语义**：GetGlyph 返回字形记录、E85C10 返回字体对象，两者
  契约不同，不可混用；E85C10 返回 0 会让调用方 `[rax+0xDC]` 解引用崩溃。
- **校验比较陷阱**：钩子校验必须把两侧都规范成"小写无空格"再比较，
  否则 `bytes.hex(" ")`（小写带空格）与字面量（大写）永不相等 → 永远 ABORT。

## 文本汉化（BOOTFLOW.bff）

- BOOTFLOW.bff 目录密钥：`5RHFHER9G72eQGlkxhFMln`（kap_all.py 自动扫描；12-18 起至 12-30 均未变）
- 含 11 个 .tdb 文本表（file_0035~0045），Chinese-Simple 语言块条目值格式：
  - 正常译文：UTF-16LE 文本
  - 未翻译占位：`UNTRANSLATED (hash): KeyName`
- **2026-12-30 版文本表（当前，共 18,340 键）**：
  Game 7434 / Drivers 4257 / Pit 2604 / Career 1132 / General 975 / Platform 874 / RAC 672 /
  Online 160 / ChatFilter 103 / VehicleDetails 82 / Presence 47。
- 相对 2026-12-19（同 12-18）版：**新增 9 键**（Game +7、General +2），无删除；共同键英文变化 1 处
  （`Game_HelpText_MandatoryPitstop` 扩写）。原版未翻译缺口 **1,520 条**
  （Game 1116、RAC 228、General 139、Platform 32、Pit 4、Presence 1）。
  - Game 新增 7：3 条缺译已补——`Game_MainMenu_MandatoryPitStopSwitchCompound`（强制进站更换轮胎配方）、
    `Game_MainMenu_SwitchCompound`（更换轮胎配方）、`Game_HelpText_MandatoryPitstopSwitchCompound`（完整帮助译文）；
    4 条 1971 S5 轮胎 `Game_Tyre_VintageS51971Slick/SlickRear/Wet/WetRear` 原版带中文，按术语表覆写
    Slick 为「光头胎」（原版为「热熔胎」）、Wet 为「雨胎」；另更新 `Game_HelpText_MandatoryPitstop` 全文译文。
  - General 新增 2：`General_TrackDetails_LeMans24h1971` 按专有名词策略保留原名
    `Le Mans 24hr Historic 1971`；`General_MotorsportPresets_S5` 原版自带「S5」。
  - 部署后的新 BOOTFLOW.bff（31,186,523 字节，SHA256 `A462CB981A37…`）自检：11 表 18,340 键
    `UNTRANSLATED` = 0，其他语种逐条未变。
- 历史（2026-12-18 版，18,331 键，较 09-18 新增 97 键、删 19 键，补译 27 条新增缺译；12-19 小补丁未替换
  BOOTFLOW，沿用至 12-30 大更新才被替换）。
- 汉化管线：kap_all.py 解包 → tdb_dump/tdb_extract 提取 → 补 translations.json
  → deploy.py 回填/回包/部署
- deploy.py 在 work/extract 存在时按新版 tdb 重建；extract 缺失时对
  work/translated 中的已翻译 .tdb **重新应用**当前 translations.json（幂等）
- 部署前自动把游戏原版 pak 备份到 `work/deploy/backup/BOOTFLOW.bff.bak-<哈希前8位>`
  （2026-12-30 原始包：32,375,185 字节，SHA256 `17C8DA30BCDC…`，备份名 `BOOTFLOW.bff.bak-17C8DA30`）
- 游戏更新后的标准流程：
  1. `python tools\kap_all.py BOOTFLOW`（重新解包新版 pak）
  2. `python tools\tdb_dump.py` → `python tools\tdb_extract.py`
  3. `python tools\check_missing.py`（列出需要新翻译的键，写入 need_translation.json）
  4. 补键到 `work\translations\translations.json`
  5. `python tools\deploy.py --deploy`

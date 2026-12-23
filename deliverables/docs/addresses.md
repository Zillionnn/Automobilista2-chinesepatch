# 关键技术地址（V4 补丁）

游戏版本：**2026-12-19 小补丁版（v1.7.0.25.3541，buildid 27533203）**。基址 0x140000000（无 ASLR，已验证）。

> **2026-12-19 小补丁（V4.5，当前）**
> - 相对 12-18 原版：**字体相关函数、钩子、P4 调用点逐字节相同**——`relocate_v4.py` 测得 glyph 区与
>   fb-store 区差值均为 **0**，GetGlyph/E85C10 48B 窗口、三处钩子原字节、P4 两处调用点（thunk
>   仍是 AMS2 0x141B91CA4 / AVX 0x141B5C5C4）、`.zh2` RVA 全部校验通过。因此只需重打 exe，文本包沿用。
>   原始 exe SHA256：AMS2 `B273F62A4404…`、AVX `D3E7D382F058…`；补丁后见下方两表（`2BE5F561…` / `4694D8B2…`）。
> - `BOOTFLOW.bff` 未被本次小补丁替换（仍是 12-18 文本结构，游戏目录内汉化包 SHA256 `90F716D0…`）。
>
> **2026-12-18 更新重定位结论（历史，字体地址在 12-19 小补丁仍适用）**
> - 相对 2026-09-12 版，引擎代码**不再整体平移**，分成两段：
>   - AMS2.exe：GetGlyph/E85C10 区 **+0x126D0**；fb-store/P4 strcmp 区 **+0x6AA0**
>   - AMS2AVX.exe：GetGlyph/E85C10 区 **+0x12840**；fb-store/P4 strcmp 区 **+0x6BA0**
> - 校验：GetGlyph/E85C10 入口 48 字节窗口逐字节一致；glyph-fb / E85C4E / fb-store
>   特征字节唯一命中且窗口内相对偏移不变；P4 两处调用点仍为 `E8`，目标是新版 strcmp
>   thunk（AMS2 0x141B91CA4、AVX 0x141B5C5C4）；P4_CALL2 上下文逐字节一致，P4_CALL1
>   仅邻近另一条 call 的相对位移变化。两处 P4 调用点相距 0xEEE（与旧版一致）。
> - 新 `.zh2` RVA = 新版 SizeOfImage：AMS2 **0x2F25000**、AVX **0x2EF4000**（均在原 `.bind` 之后）。
> - **V4.4.1 修订（2026-12-19）**：两处钩子不再直跳共享例程，而是先经 `.zh2` 的入口跳板
>   `GLYPH_ENTRY`（`ZH2_VA+0x230`：`mov r10d,1`）与 `MEASURE_ENTRY`（`ZH2_VA+0x240`：
>   `xor r10d,r10d`），共享例程按 `r10d` 判别调用路径，**不依赖 rdi/edi 的 bit31**。
>   原因：E85C4E 入口的 rdi 是字形记录指针，其低 32 位 bit31 不保证为 1；旧判别会在
>   指针 bit31=0 时误走 GetGlyph 路径，用错栈帧恢复（`add rsp,0x40` vs `0x20`），存在崩溃隐患。
>   V4.5 修订 exe 的 SHA256 见下方两张表（AMS2 `2BE5F561…`、AVX `4694D8B2…`）。
> - ⚠ 判断版本请用 SHA256（`checksums.txt` 有原始哈希）；不要只比文件大小或时间戳。
> - 历史：2026-09-18 版相对 09-12 版是整体平移（AMS2 +0x150 / AVX +0x140）；09-12 版相对
>   1.6.9.91 是 AMS2 +0x5780 / AVX +0x56B0。

## AMS2.exe（非 AVX）

| 项目 | 2026-12-19 地址（同 12-18） | 说明 |
|---|---|---|
| GetGlyph | 0x140E9D590 | 字形查询主函数 |
| glyph-fb 钩子 | 0x140E9D611 | 原字节 `74 0A 0F B7 D7` → `E9` GLYPH_ENTRY（0x142F25230，置 r10d=1） |
| GetGlyph 尾声 / ret0 | 0x140E9D61F / 0x140E9D61D | |
| E85C10（测量回退） | 0x140E9DA60 | 返回可渲染该字形的字体对象 |
| E85C10 钩子 | 0x140E9DA9E | 原字节 `48 85 C9 74 12` → `E9` MEASURE_ENTRY（0x142F25240，r10d=0） |
| E85C10 递归 / ret0 | 0x140E9DAA3 / 0x140E9DAB5 | |
| fb-store 钩子 | 0x140F0F492 | 原字节 `49 89 85 58 03 00 00` → `E9` stub + 2 NOP |
| fb-store 续 | 0x140F0F499 | `lock inc [rax+0x10]` |
| P4 缓存 strcmp | 0x140F0E4B1 | → `E8` P4 helper（原目标 strcmp thunk 0x141B91CA4） |
| P4 槽位 strcmp | 0x140F0F39F | → `E8` P4 helper（原目标 strcmp thunk 0x141B91CA4） |
| .zh2 段 | RVA 0x2F25000（0x800 字节） | shared@+0、stub@+0x80、**P4@+0x100**、GLYPH_ENTRY@+0x230、MEASURE_ENTRY@+0x240、slots@+0x300 |
| 字体 size 字段 | obj+0x44 | 实测：12px=19、17px=25、31px=44（行高类指标） |
| 亚洲回退字段 | obj+0x358 | 游戏自己的关联；空时走共享例程 |

原始 43,256,904 → 补丁后 43,259,392 字节（SizeOfImage 0x2F25000 → 0x2F26000）。
原始 SHA256（2026-12-19 小补丁）`B273F62A44046052EDA36BE1019A205E3811F4A6414905E406B152DC63E829BB`；
补丁后 SHA256（V4.5 当前）`2BE5F56175EFD93A9964B6C0C70B30E76CC4314F252CD19028A4AA59383D7154`。

## AMS2AVX.exe（AVX 版，Steam 实际启动的）

| 项目 | 2026-12-19 地址（同 12-18） |
|---|---|
| GetGlyph | 0x140E95720 |
| glyph-fb 钩子 | 0x140E957A1（`74 0A 0F B7 D7`）→ `E9` GLYPH_ENTRY（0x142EF4230，置 r10d=1） |
| GetGlyph 尾声 / ret0 | 0x140E957AF / 0x140E957AD |
| E85C10 | 0x140E95BF0；钩子 0x140E95C2E（`48 85 C9 74 12`）→ `E9` MEASURE_ENTRY（0x142EF4240，r10d=0） |
| E85C10 递归 / ret0 | 0x140E95C33 / 0x140E95C45 |
| fb-store 钩子 | 0x140F07422（`49 89 85 58 03 00 00`）；续 0x140F07429 |
| P4 缓存 strcmp | 0x140F06441（原目标 strcmp thunk 0x141B5C5C4） |
| P4 槽位 strcmp | 0x140F0732F（原目标 strcmp thunk 0x141B5C5C4） |
| .zh2 段 | RVA 0x2EF4000（0x800 字节），布局同上（GLYPH_ENTRY 0x142EF4230 / MEASURE_ENTRY 0x142EF4240） |
| 启动引导器 | AMS2.exe 检测 CPU 支持 AVX 即转启 AMS2AVX.exe 并退出 |

原始 43,051,592 → 补丁后 43,054,080 字节（SizeOfImage 0x2EF4000 → 0x2EF5000）。
原始 SHA256（2026-12-19 小补丁）`D3E7D382F058D2C258CA36108FB849ADEECD72DF0AF15B6D034913484892ACED`；
补丁后 SHA256（V4.5 当前）`4694D8B2726BB56EAA87F10D5F62426ACC5314FA4BA7CA1143E0D721C457A038`。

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
rem 1. 自动重定位：以最近一版原版（当前 work\orig_20261219\）为参照，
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

定位规则（2026-12-18 更新按此完成；2026-12-19 小补丁两区差值均为 0，结果为整体平移到同一地址）：
- 先算 GLYPH_FB 与 FB_STORE 的字节命中差值。**若两者相同 = 整体平移**，直接对所有站点加同一差值；
  **若不同 = 分区平移**，GetGlyph/E85C10 区（含 GetGlyph 入口、尾声、ret0、E85C10 递归/ret0）
  加 GLYPH_FB 差值，fb-store/P4 区加 FB_STORE 差值。
- P4_CALL2（槽位 strcmp）：在旧版原版中取调用点前 16 / 后 20 字节为上下文（`E8 rel32` 通配），
  在新原版中唯一匹配；确认 call 目标指向新的 strcmp thunk。P4_CALL1（缓存 strcmp）与
  P4_CALL2 相距固定 0xEEE，可直接推出并校验 `E8` 与目标 thunk。
  （本次新 thunk：AMS2 0x141B91CA4、AVX 0x141B5C5C4。）
- 校验 GetGlyph、E85C10 入口 48 字节窗口与旧版逐字节一致；校验 GLYPH_TAIL/GLYPH_RET0/
  E85C10_RECURSE/E85C10_RET0 处仍为原指令（尾声 `48 8B 5C 24 50`、`33 C0`、`48 8B D7`、`33 C0`）；
  FB_NEXT 仍为 `lock inc [rax+0x10]`（`F0 FF 40 10`）。
- `.zh2` RVA 取新版 SizeOfImage（页对齐；本次 AMS2 0x2F25000 / AVX 0x2EF4000），
  段表紧接原最后一个段头写入（原 9 个节 → 10 个），SizeOfImage 同步更新为
  `(ZH2_RVA + 0x800 + 0xFFF) & ~0xFFF`（本次 AMS2 0x2F26000 / AVX 0x2EF5000）。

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

- BOOTFLOW.bff 目录密钥：`5RHFHER9G72eQGlkxhFMln`（kap_all.py 自动扫描；2026-12-18 版与 12-19 小补丁均未变）
- 含 11 个 .tdb 文本表（file_0035~0045），Chinese-Simple 语言块条目值格式：
  - 正常译文：UTF-16LE 文本
  - 未翻译占位：`UNTRANSLATED (hash): KeyName`
- **2026-12-18 版文本表（共 18,331 键）**：
  Game 7427 / Drivers 4257 / Pit 2604 / Career 1132 / General 973 / Platform 874 / RAC 672 /
  Online 160 / ChatFilter 103 / VehicleDetails 82 / Presence 47。
- 2026-12-19 小补丁**未替换 `BOOTFLOW.bff`**（游戏目录仍为 12-18 部署的汉化包，SHA256 `90F716D0…`），
  11 表 18,331 键沿用；本次只重打两个 exe，无需重新解包/回包文本。
- 相对 2026-09-18 版的键集合变化：**新增 97 键**（Drivers +67、Game +20、Career +1、General +1、RAC +8），
  **删除 19 个旧 Drivers 车手键**；共同键的 English / Chinese-Simple 原值均无变化。
  - 新增 97 键中 70 条为自带原名中文的专有名词（车手名、Formula Classic Gen5、Istanbul Park GP 等），
    不列入 UNTRANSLATED；其余 **27 条**原版是 UNTRANSLATED，已在 `translations.json` 补译：
    - Game 19：`Game_Tyre_VintageFormula1989SlickB/C/D` 及 Rear（B=硬、C=中、D=软）、
      `Game_Tyre_FormulaClassic1986/1988/1990/1991Qual` 及 Rear（排时光头胎）、
      `Game_UI_OpponentAggressionAI/Player/AIP`、`Game_UI_SkillDryWet`、`Game_UI_SkillThrottleBrake`
    - RAC 8：`RAC_Controls_CallForTow`（呼叫拖车）、`RAC_TrackGrip_VeryLow/Low/Standard/High/VeryHigh`、
      `RAC_TrackGrip_SurfaceGrip`（路面抓地力）、`RAC_TrackGrip_SurfaceAbrasiveness`（路面磨损性）
- 2026-12-18 原版未翻译缺口 **1,516 条**（Game 1113、RAC 228、General 138、Platform 32、Pit 4、Presence 1），
  重新解包后复用既有 1,489 条译文、补入 27 条新译文，部署后的包内再次清零（0 条 UNTRANSLATED）。
- 汉化管线：kap_all.py 解包 → tdb_dump/tdb_extract 提取 → 补 translations.json
  → deploy.py 回填/回包/部署
- deploy.py 在 work/extract 存在时按新版 tdb 重建；extract 缺失时对
  work/translated 中的已翻译 .tdb **重新应用**当前 translations.json（幂等）
- 部署前自动把游戏原版 pak 备份到 `work/deploy/backup/BOOTFLOW.bff.bak-<哈希前8位>`
  （本次原始包：32,369,041 字节，SHA256 `FC5D806B1CCBE8C8…`，备份名 `BOOTFLOW.bff.bak-FC5D806B`）
- 游戏更新后的标准流程：
  1. `python tools\kap_all.py BOOTFLOW`（重新解包新版 pak）
  2. `python tools\tdb_dump.py` → `python tools\tdb_extract.py`
  3. `python tools\check_missing.py`（列出需要新翻译的键，写入 need_translation.json）
  4. 补键到 `work\translations\translations.json`
  5. `python tools\deploy.py --deploy`

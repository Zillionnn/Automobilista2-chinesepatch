# -*- coding: utf-8 -*-
"""relocate_v4.py — 游戏更新后自动重定位 V4 字体补丁地址。

用法:
    python tools\\relocate_v4.py                        # 以 work/orig_20261231 为参照，对照游戏目录当前 exe
    python tools\\relocate_v4.py --new <new.exe>        # 只分析一个 exe（按文件名含 AVX 与否选配置）
    python tools\\relocate_v4.py --new <new.exe> --old <old_original.exe>   # 指定旧原版作参照

原理（见 deliverables/docs/addresses.md「重新定位」）:
  1. 在旧版原版 exe 与新 exe 中分别用特征字节定位三个锚点（均唯一命中）：
       glyph-fb  `74 0A 0F B7 D7`
       E85C4E    `48 8B 8B 58 03 00 00 48 85 C9 74 12`（钩子在命中起点 +7）
       fb-store  `49 89 85 58 03 00 00`
  2. 计算 GLYPH_FB 差值 d_g 与 FB_STORE 差值 d_f。
     - d_g == d_f：整体平移，所有站点加 d_g。
   - d_g != d_f：分区平移（2026-12-18 版就是这种情况；12-19 两区差值为 0；12-30 整体 +0x1F00/+0x1FF0）。GetGlyph/E85C10 区加 d_g；
       fb-store 区加 d_f。
  3. 校验 GetGlyph / E85C10 入口 48 字节窗口与旧版逐字节一致；校验尾声/返回/递归等
     落点字节仍为原指令。
  4. P4 两处 strcmp 调用点：P4_CALL2 用「前 16 + call E8 rel32 通配 + 后 20 字节」上下文
     在新版中唯一匹配；P4_CALL1 与 P4_CALL2 相距固定 0xEEE（与旧版一致），直接推出。
     两者都应仍为 E8，且 call 目标相同（新版 strcmp thunk）。
  5. 新 .zh2 段 RVA = 新版 SizeOfImage（页对齐，原节之后）；输出可直接粘贴的常量块。

安全：本脚本只读 exe，不写任何文件。补丁脚本自己的钩子校验会在不匹配时安全中止。
"""
import argparse
import os
import re
import struct
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = 0x140000000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = r"F:\SteamLibrary\steamapps\common\Automobilista 2"
ORIG_DIR = os.path.join(ROOT, "work", "orig_20261231")

# 最近一版原版（2026-12-30 大更新版，v1.7.1.0.3567）的 pristine exe 与常量
# （相对 12-19 原版整体平移 +0x1F00 / +0x1FF0）。下次更新用它作参照；若 --old 给了别的原版，请同时改这些常量。
CURRENT = {
    "AMS2.exe": {
        "path": os.path.join(ORIG_DIR, "AMS2.exe"),
        "GLYPH_FB": 0x140E9F511,
        "E85C4E": 0x140E9F99E,
        "FB_STORE": 0x140F11392,
        "GETGLYPH": 0x140E9F490,
        "GLYPH_TAIL": 0x140E9F51F,
        "GLYPH_RET0": 0x140E9F51D,
        "E85C10_RECURSE": 0x140E9F9A3,
        "E85C10_RET0": 0x140E9F9B5,
        "P4_CALL1": 0x140F103B1,
        "P4_CALL2": 0x140F1129F,
        "ZH2_RVA": 0x2F28000,
    },
    "AMS2AVX.exe": {
        "path": os.path.join(ORIG_DIR, "AMS2AVX.exe"),
        "GLYPH_FB": 0x140E97791,
        "E85C4E": 0x140E97C1E,
        "FB_STORE": 0x140F09412,
        "GETGLYPH": 0x140E97710,
        "GLYPH_TAIL": 0x140E9779F,
        "GLYPH_RET0": 0x140E9779D,
        "E85C10_RECURSE": 0x140E97C23,
        "E85C10_RET0": 0x140E97C35,
        "P4_CALL1": 0x140F08431,
        "P4_CALL2": 0x140F0931F,
        "ZH2_RVA": 0x2EF6000,
    },
}

SIG_GLYPH_FB = "74 0A 0F B7 D7"
SIG_E85C4E = "48 8B 8B 58 03 00 00 48 85 C9 74 12"
SIG_FB_STORE = "49 89 85 58 03 00 00"
P4_PAIR_DISTANCE = 0xEEE          # P4_CALL2 - P4_CALL1（AMS2/AVX 两个版本一致）
E85_ENTRY_FROM_HOOK = 0x3E        # E85C4E - E85C10 入口


class PE:
    def __init__(self, path):
        self.path = path
        self.data = open(path, "rb").read()
        d = self.data
        e = struct.unpack_from("<I", d, 0x3C)[0]
        self.nsec = struct.unpack_from("<H", d, e + 6)[0]
        optsize = struct.unpack_from("<H", d, e + 20)[0]
        self.opt = e + 24
        self.size_of_image = struct.unpack_from("<I", d, self.opt + 56)[0]
        self.sec_tab = self.opt + optsize
        self.secs = []
        for i in range(self.nsec):
            o = self.sec_tab + i * 40
            name = d[o:o + 8].rstrip(b"\x00").decode("latin1")
            vsize, va, rsize, roff = struct.unpack_from("<IIII", d, o + 8)
            self.secs.append(dict(name=name, va=va, vsize=vsize, rsize=rsize, roff=roff))

    def va2file(self, va):
        rva = va - BASE
        for s in self.secs:
            if s["va"] <= rva < s["va"] + max(s["vsize"], s["rsize"]):
                return s["roff"] + (rva - s["va"])
        return None

    def file2va(self, f):
        for s in self.secs:
            if s["roff"] <= f < s["roff"] + s["rsize"]:
                return BASE + s["va"] + (f - s["roff"])
        return None

    def find(self, pattern):
        """C 级搜索：无通配符用 bytes.find，有通配符用正则（DOTALL）。"""
        toks = pattern.split()
        pb = [None if t == "??" else int(t, 16) for t in toks]
        if all(b is not None for b in pb):
            needle = bytes(pb)
            out, i = [], self.data.find(needle)
            while i != -1:
                out.append(i)
                i = self.data.find(needle, i + 1)
            return out
        rx = re.compile(b"".join(b"." if b is None else re.escape(bytes([b]))
                                 for b in pb), re.DOTALL)
        return [m.start() for m in rx.finditer(self.data)]

    def va_find(self, pattern):
        return [self.file2va(f) for f in self.find(pattern)]

    def call_target(self, va):
        f = self.va2file(va)
        if f is None or self.data[f] != 0xE8:
            return None
        rel = struct.unpack_from("<i", self.data, f + 1)[0]
        return va + 5 + rel

    def window(self, va, n=48):
        f = self.va2file(va)
        if f is None:
            return b""
        return self.data[f:f + n]

    def at(self, va, n):
        f = self.va2file(va)
        if f is None:
            return b""
        return self.data[f:f + n]

    @property
    def has_zh2(self):
        return any(s["name"] == ".zh2" for s in self.secs)


def _align(v, a=0xFFF):
    return (v + a) & ~a


def analyse(name, old_cfg, new_path):
    print("=" * 78)
    print("%s" % name)
    print("  参照原版: %s" % old_cfg["path"])
    print("  新版本:   %s" % new_path)
    if not os.path.exists(old_cfg["path"]):
        print("  !! 参照原版不存在：%s" % old_cfg["path"])
        print("     请用 --old <原版exe> 指定最近一版原版（并确认常量与之配套）。")
        return None
    if not os.path.exists(new_path):
        print("  !! 新版本 exe 不存在：%s" % new_path)
        return None
    old = PE(old_cfg["path"])
    new = PE(new_path)
    ok = True

    print("  [sections] old SizeOfImage=%X  new SizeOfImage=%X" % (
        old.size_of_image, new.size_of_image))
    if new.has_zh2:
        print("  !! 新 exe 已含 .zh2（已被打过补丁）。重定位需要原始未打补丁的新 exe。")
        return None

    # ---- 1. 三个锚点 -------------------------------------------------------
    anchors_old = {}
    anchors_new = {}
    for key, sig in (("GLYPH_FB", SIG_GLYPH_FB), ("E85C4E", SIG_E85C4E),
                     ("FB_STORE", SIG_FB_STORE)):
        ho, hn = old.va_find(sig), new.va_find(sig)
        if len(ho) != 1 or len(hn) != 1:
            print("  !! %s 特征命中数异常: old=%d new=%d" % (key, len(ho), len(hn)))
            return None
        anchors_old[key], anchors_new[key] = ho[0], hn[0]
        print("  %-9s old=%X  new=%X  delta=%+#x" % (
            key, ho[0], hn[0], hn[0] - ho[0]))
    if anchors_old["E85C4E"] + 7 != old_cfg["E85C4E"]:
        print("  !! 参照常量 E85C4E 与特征命中不一致：签名@%X +7 != cfg %X" % (
            anchors_old["E85C4E"], old_cfg["E85C4E"]))
        return None

    d_g = anchors_new["GLYPH_FB"] - anchors_old["GLYPH_FB"]
    d_e = anchors_new["E85C4E"] - anchors_old["E85C4E"]
    d_f = anchors_new["FB_STORE"] - anchors_old["FB_STORE"]
    if d_e != d_g:
        print("  !! E85C4E 特征差值 %+#x 与 glyph-fb 差值 %+#x 不一致，停止。" % (d_e, d_g))
        return None
    uniform = (d_g == d_f)
    print("  ==> glyph 区差值 = %+#x；fb-store 区差值 = %+#x  => %s" % (
        d_g, d_f, "整体平移（统一差值）" if uniform else "分区平移（非统一差值）"))

    # ---- 2. 派生地址 -------------------------------------------------------
    out = {}
    for key in ("GETGLYPH", "GLYPH_TAIL", "GLYPH_RET0", "E85C10_RECURSE", "E85C10_RET0"):
        out[key] = old_cfg[key] + d_g
    out["GLYPH_FB"] = anchors_new["GLYPH_FB"]
    out["E85C4E"] = anchors_new["E85C4E"] + 7
    out["FB_STORE"] = anchors_new["FB_STORE"]
    out["FB_NEXT"] = out["FB_STORE"] + 7

    # ---- 3. 结构校验 -------------------------------------------------------
    same_g = old.window(old_cfg["GETGLYPH"]) == new.window(out["GETGLYPH"])
    ok &= same_g
    print("  [check] GetGlyph @%X 48B窗口 %s" % (
        out["GETGLYPH"], "identical OK" if same_g else "DIFFERENT !!"))

    old_e85 = old_cfg["E85C4E"] - E85_ENTRY_FROM_HOOK
    new_e85 = out["E85C4E"] - E85_ENTRY_FROM_HOOK
    same_e = old.window(old_e85) == new.window(new_e85)
    ok &= same_e
    print("  [check] E85C10 @%X 48B窗口 %s" % (
        new_e85, "identical OK" if same_e else "DIFFERENT !!"))

    checks = (
        (out["GLYPH_FB"], "74 0A 0F B7 D7", "glyph-fb 原字节"),
        (out["E85C4E"], "48 85 C9 74 12", "E85C4E 原字节"),
        (out["FB_STORE"], "49 89 85 58 03 00 00", "fb-store 原字节"),
        (out["GLYPH_TAIL"], "48 8B 5C 24 50", "GetGlyph 尾声"),
        (out["GLYPH_RET0"], "33 C0", "GetGlyph ret0"),
        (out["E85C10_RECURSE"], "48 8B D7", "E85C10 递归点"),
        (out["E85C10_RET0"], "33 C0", "E85C10 ret0"),
        (out["FB_NEXT"], "F0 FF 40 10", "fb-store 续 lock inc"),
    )
    for va, expect, label in checks:
        got = new.at(va, len(bytes.fromhex(expect)))
        good = got == bytes.fromhex(expect)
        ok &= good
        print("  [check] %-22s @%X %s %s" % (
            label, va, got.hex(" "), "OK" if good else "MISMATCH !!"))

    # ---- 4. P4 strcmp 调用点 ----------------------------------------------
    # P4_CALL2：用旧版上下文（call rel32 通配）在新版中唯一匹配
    o2 = old_cfg["P4_CALL2"]
    fo2 = old.va2file(o2)
    pre = old.data[fo2 - 16:fo2]
    post = old.data[fo2 + 5:fo2 + 25]
    rx = re.compile(re.escape(pre) + b"\xe8...." + re.escape(post), re.DOTALL)
    ms = list(rx.finditer(new.data))
    if len(ms) != 1:
        print("  !! P4_CALL2 上下文匹配数 = %d（预期 1），需人工核对。" % len(ms))
        return None
    n2 = new.file2va(ms[0].start() + 16)
    if n2 is None:
        print("  !! P4_CALL2 匹配结果不在任何节内")
        return None
    out["P4_CALL2"] = n2
    # P4_CALL1 与 P4_CALL2 固定相距 0xEEE（与旧版一致）
    if old_cfg["P4_CALL2"] - old_cfg["P4_CALL1"] != P4_PAIR_DISTANCE:
        print("  !! 旧版 P4 两点距离不是 %+#x" % P4_PAIR_DISTANCE)
        return None
    out["P4_CALL1"] = n2 - P4_PAIR_DISTANCE

    t_old = old.call_target(old_cfg["P4_CALL2"])
    t_new = new.call_target(out["P4_CALL2"])
    t1_new = new.call_target(out["P4_CALL1"])
    p4ok = (t_new is not None and t_new == t1_new and t_old is not None)
    ok &= p4ok
    print("  [check] P4 strcmp 新 thunk = %s（旧 %s）" % (
        hex(t_new) if t_new else "?", hex(t_old) if t_old else "?"))
    print("  [check] P4_CALL1 @%X -> %s ; P4_CALL2 @%X -> %s  %s" % (
        out["P4_CALL1"], hex(t1_new) if t1_new else "?",
        out["P4_CALL2"], hex(t_new) if t_new else "?",
        "OK" if p4ok else "MISMATCH !!"))
    # P4_CALL1 附近前一条 call 的相对位移可能随目标函数分区移动而变（本次即如此），
    # 所以只检查紧邻 4 字节与 call 后 8 字节不变（足够确认同一条 strcmp 调用点）。
    fo1, fn1 = old.va2file(old_cfg["P4_CALL1"]), new.va2file(out["P4_CALL1"])
    ctx_ok = old.data[fo1 - 4:fo1] == new.data[fn1 - 4:fn1] and \
             old.data[fo1 + 5:fo1 + 13] == new.data[fn1 + 5:fn1 + 13]
    ok &= ctx_ok
    print("  [check] P4_CALL1 紧邻字节 %s" % ("OK" if ctx_ok else "MISMATCH !!"))

    # ---- 5. 新 .zh2 RVA ---------------------------------------------------
    zh2 = new.size_of_image
    if zh2 & 0xFFF:
        print("  [warn] 新 SizeOfImage 未页对齐（%X），向上对齐" % zh2)
        zh2 = (zh2 + 0xFFF) & ~0xFFF
    sec_end = max(s["va"] + max(s["vsize"], s["rsize"]) for s in new.secs)
    if zh2 < sec_end:
        ok = False
        print("  !! SizeOfImage %X 小于最后一个节 end %X" % (zh2, sec_end))
    out["ZH2_RVA"] = zh2
    new_soi = _align(zh2 + 0x800)
    print("  [zh2] RVA=%X  .bind end~%X  SizeOfImage %X -> %X (+%.1f KB)" % (
        zh2, sec_end, new.size_of_image, new_soi, (new_soi - new.size_of_image) / 1024.0))

    print("\n  ---- 常量块（复制到 patch 脚本）----")
    for key in ("P4_CALL1", "P4_CALL2", "GLYPH_FB", "E85C4E", "FB_STORE", "FB_NEXT",
                "GETGLYPH", "GLYPH_TAIL", "GLYPH_RET0", "E85C10_RECURSE", "E85C10_RET0"):
        print("    %-15s = 0x%X" % (key, out[key]))
    print("    ZH2_RVA         = 0x%X" % out["ZH2_RVA"])
    print("    （E85C10 入口 = 0x%X；P4 strcmp thunk = 0x%X）" % (
        new_e85, t_new or 0))
    verdict = "可用，" + ("整体平移" if uniform else "分区平移") if ok else "需要人工核对！"
    print("\n  结论: %s  (glyph delta %+#x, fb-store delta %+#x)" % (verdict, d_g, d_f))
    out["_ok"] = ok
    out["_delta_g"] = d_g
    out["_delta_f"] = d_f
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", help="只分析这一个新原版 exe（按文件名含 AVX 与否选配置）")
    ap.add_argument("--old", help="旧原版 exe（参照；配合 --new 使用）")
    args = ap.parse_args()

    results = {}
    if args.new:
        name = "AMS2AVX.exe" if "avx" in os.path.basename(args.new).lower() else "AMS2.exe"
        cfg = dict(CURRENT[name])
        if args.old:
            cfg["path"] = args.old
        results[name] = analyse(name, cfg, args.new)
    else:
        for name, cfg in CURRENT.items():
            results[name] = analyse(name, cfg, os.path.join(GAME, name))

    print("\n" + "=" * 78)
    for name, r in results.items():
        if r is None:
            print("%s: 定位失败" % name)
        else:
            print("%s: glyph=%+#x fb-store=%+#x %s" % (
                name, r["_delta_g"], r["_delta_f"], "OK" if r["_ok"] else "CHECK"))
    return 0 if all(r is not None and r["_ok"] for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

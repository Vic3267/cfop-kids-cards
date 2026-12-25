"""驗算每條公式，並和公開公式表、老師頁面的圖比對。有錯就列出並以 1 結束。"""
import sys

from cube import FACES, NAME, case, inverse, moved, recolor, run, solved, tokens, u_turns
from data import CROSS, F2L, NICK, OLL, PLL, TWO_LOOK, V_OLL, V_PLL

LL = {(x, 1, z) for x in (-1, 0, 1) for z in (-1, 0, 1)}
SLOT = {(1, -1, 1), (1, 0, 1)}

# jperm.net 2026-12-26 抓取，只作核對用
REF_OLL = """1 R U2 R2 F R F' U2 R' F R F'
2 r U r' U2 r U2 R' U2 R U' r'
3 r' R2 U R' U r U2 r' U M'
4 M U' r U2 r' U' R U' R' M'
5 l' U2 L U L' U l
6 r U2 R' U' R U' r'
7 r U R' U R U2 r'
8 l' U' L U' L' U2 l
9 R U R' U' R' F R2 U R' U' F'
10 R U R' U R' F R F' R U2 R'
11 r U R' U R' F R F' R U2 r'
12 M' R' U' R U' R' U2 R U' R r'
13 F U R U' R2 F' R U R U' R'
14 R' F R U R' F' R F U' F'
15 l' U' l L' U' L U l' U l
16 r U r' R U R' U' r U' r'
17 F R' F' R2 r' U R U' R' U' M'
18 r U R' U R U2 r2 U' R U' R' U2 r
19 r' R U R U R' U' M' R' F R F'
20 r U R' U' M2 U R U' R' U' M'
21 R U2 R' U' R U R' U' R U' R'
22 R U2 R2 U' R2 U' R2 U2 R
23 R2 D' R U2 R' D R U2 R
24 r U R' U' r' F R F'
25 F' r U R' U' r' F R
26 R U2 R' U' R U' R'
27 R U R' U R U2 R'
28 r U R' U' r' R U R U' R'
29 R U R' U' R U' R' F' U' F R U R'
30 F R' F R2 U' R' U' R U R' F2
31 R' U' F U R U' R' F' R
32 L U F' U' L' U L F L'
33 R U R' U' R' F R F'
34 R U R2 U' R' F R U R U' F'
35 R U2 R2 F R F' R U2 R'
36 L' U' L U' L' U L U L F' L' F
37 F R' F' R U R U' R'
38 R U R' U R U' R' U' R' F R F'
39 L F' L' U' L U F U' L'
40 R' F R U R' U' F' U R
41 R U R' U R U2 R' F R U R' U' F'
42 R' U' R U' R' U2 R F R U R' U' F'
43 F' U' L' U L F
44 F U R U' R' F'
45 F R U R' U' F'
46 R' U' R' F R F' U R
47 R' U' R' F R F' R' F R F' U R
48 F R U R' U' R U R' U' F'
49 r U' r2 U r2 U r2 U' r
50 r' U r2 U' r2 U' r2 U r'
51 F U R U' R' U R U' R' F'
52 R U R' U R U' B U' B' R'
53 l' U2 L U L' U' L U L' U l
54 r U2 R' U' R U R' U' R U' r'
55 R' F R U R U' R2 F' R2 U' R' U R U R'
56 r' U' r U' R' U R U' R' U R r' U r
57 R U R' U' M' U R U' r'"""

REF_PLL = """Aa x L2 D2 L' U' L D2 L' U L'
Ab x' L2 D2 L U L' D2 L U' L
F R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R
Ga R2 U R' U R' U' R U' R2 U' D R' U R D'
Gb R' U' R U D' R2 U R' U R U' R U' R2 D
Gc R2 U' R U' R U R' U R2 U D' R U' R' D
Gd R U R' U' D R2 U' R U' R' U R' U R2 D'
Ja x R2 F R F' R U2 r' U r U2
Jb R U R' F' R U R' U' R' F R2 U' R'
Ra R U' R' U' R U R D R' U' R D' R' U2 R'
Rb R2 F R U R U' R' F' R U2 R' U2 R
T R U R' U' R' F R2 U' R' U' R U R' F'
E x' L' U L D' L' U' L D L' U' L D' L' U L D
Na R U R' U R U R' F' R U R' U' R' F R2 U' R' U2 R U' R'
Nb R' U R U' R' F' U' F R U R' F R' F' R U' R
V R' U R' U' y R' F' R2 U' R' U R' F R F
Y F R U' R' U' R U R' F' R U R' U' R' F R F'
H M2 U M2 U2 M2 U M2
Ua M2 U M U2 M' U M2
Ub M2 U' M U2 M' U' M2
Z M' U M2 U M2 U M' U2 M2"""

# speedcubedb.com 2026-12-26 抓取的 setup（從完成狀態做出該情況）
REF_F2L = """F R' F' R|R' F R F'|F' U F|R U' R'|R U R' U2' R U' R' U|F' U' F U2' F' U F U'|R U R' U2' R U2' R' U|r' U' R2 U' R2' U2' r|F' U F U' R U R' U|R U' R' U' R U' R' U|F' U F U' R U2' R' U|R U R' U2' R U R' U' R U R'|r U2' R' U R U' R' U M|R U' R' U' R U R' U|R U R' U' R U R' U2' R U' R'|F' U F U2' R U R'|R U' R' U R U2' R'|R U R' U' R U R' F R' F' R|R U R' U' R U2' R' U'|R U R' F R' F' R2' U R' U|R U' R' U2' R U R'|F' L' U2' L F|R U' R' U R U' R' U2' R U' R'|R U R' F R U R' U' F'|F' R U R' U' R' F R|F' U' F U R U R' U'|R U R' U' R U R'|R' F R F' U R U' R'|F R' F' R F R' F' R|R U' R' U R U' R'|R U R' F R' F' R U|R U' R' U R U' R' U R U' R'|R U R' U2' R U R' U|R U' R' U2' R U' R' U'|F' U F U' R U' R' U|R U' R' U2' F R' F' R U2'|R U' R U2' F R2' F' U2' R2'|R U' R' U R U2' R' U R U' R'|R U' R' U' R U R' U2' R U' R'|R U R' F U R U' R' F' R U R'|R F U R U' R' F' U' R'""".split("|")

# 老師頁面的圖：黃色貼紙位置。U 面由後到前；側面 B、F 由左到右，L、R 由後到前。
# O7 老師的圖串串在前後，但照他的公式（右小魚兩次）解不開，實測串串要在左右，這裡用改正後的值。
TEACHER_OLL = {
    "O1": ("...YYY...", ""), "O2": (".Y.YY....", ""), "O3": ("....Y....", ""),
    "O4": (".Y.YYYYY.", "B0 R0 F2"), "O5": (".Y.YYY.YY", "B2 L0 F0"),
    "O6": (".Y.YYYYYY", "B0 B2"), "O7": (".Y.YYY.Y.", "L0 L2 R0 R2"),
    "O8": (".Y.YYY.Y.", "B2 L0 L2 F2"), "O9": (".YYYYY.YY", "B0 F0"),
    "O10": ("YY.YYY.YY", "R0 F0"),
}
TEACHER_PLL = {   # B L R F 三格；. 是灰色
    "P1": ("R.B", "G.G", "O.R", "O.B"), "P2": ("G.B", "O.R", "O.R", "G.B"),
    "P3": ("GGG", "ORO", "RBR", "BOB"), "P4": ("GGG", "OBO", "ROR", "BRB"),
    "P5": ("GBG", "ORO", "ROR", "BGB"), "P6": ("GRG", "OBO", "RGR", "BOB"),
}
COLOR = {"U": "Y", "D": "W", "F": "B", "B": "G", "R": "R", "L": "O"}


def side(s, f):
    pos = {"B": [(x, 1, -1) for x in (-1, 0, 1)], "F": [(x, 1, 1) for x in (-1, 0, 1)],
           "L": [(-1, 1, z) for z in (-1, 0, 1)], "R": [(1, 1, z) for z in (-1, 0, 1)]}[f]
    return [s[(p, FACES[f])][0] for p in pos]


def top(s):
    return [s[((x, 1, z), (0, 1, 0))][0] for z in (-1, 0, 1) for x in (-1, 0, 1)]


def oll_key(s):
    return "".join("Y" if s[k][0] == "U" else "." for k in sorted(s) if k[0][1] == 1)


def same(a, b, key=lambda s: tuple(sorted(s.items()))):
    return key(a) in {key(t) for t in u_turns(b)}


def rots(s):
    """整顆方塊換四個方向拿（顏色跟著改名），PLL 比對用。"""
    out = []
    for k in range(4):
        out.append(recolor(run(s, ["y"] * k)))
    return out


def best_auf(alg):
    """公式做完頂層可能還要對齊；挑移動塊數最少的畫法（箭頭才看得懂）。"""
    alg += {"x": " x'", "x'": " x"}.get(tokens(alg)[0], "")      # 整顆轉過的先轉回來，才量得到頂層
    opts = [(len(moved(case(alg + " U" * k))), k) for k in range(4)]
    n, k = min(opts)
    return case(alg + " U" * k), k


def pll_same(a, b):
    ka = {tuple(sorted(t.items())) for t in u_turns(a)}
    return any(tuple(sorted(t.items())) in ka for r in rots(b) for t in u_turns(r))


def f2l_key(s):
    return tuple(sorted((k, v) for k, v in s.items() if v[1] in SLOT))


def check_video():
    """影片公式：和第一階段同一編號的要是同一個情況，而且不動到下面兩層。"""
    ref, bad = {c[0]: c[3] for c in TWO_LOOK}, []
    for n, a in V_OLL:
        s = run(solved(), a)
        if any(c != solved()[k] for k, c in s.items() if k[0][1] < 1):
            bad.append(f"影片 {n} 動到下面兩層")
        if oll_key(case(ref[n])) not in {oll_key(r) for r in rots(case(a))}:
            bad.append(f"影片 {n} 和第一階段不是同一個情況")
    t = {n: a for n, _, _, a, _, _ in PLL}["T"]
    return bad + [f"影片 {c[0]} 不是 T Perm" for c in V_PLL if not pll_same(case(c[3]), case(t))]


def check():
    bad = []

    def ok(c, msg):
        if not c:
            bad.append(msg)

    ref = {int(l.split(" ", 1)[0]): l.split(" ", 1)[1] for l in REF_OLL.splitlines()}
    ok([o[0] for o in OLL] == list(range(1, 58)), "OLL 編號不是 1–57")
    seen = {}
    for n, _, alg in OLL:
        s = case(alg)
        ok(moved(s) <= LL, f"OLL {n} 動到前兩層")
        ok(moved(case(ref[n])) <= LL, f"對照表 OLL {n} 動到前兩層")
        ok(same(s, case(ref[n]), oll_key), f"OLL {n} 和公開公式表不是同一情況")
        k = min(oll_key(t) for t in u_turns(s))
        ok(k not in seen, f"OLL {n} 和 OLL {seen.get(k)} 重複")
        seen[k] = n
    ok(len(seen) == 57, f"OLL 只有 {len(seen)} 種")

    refp = {l.split(" ", 1)[0]: l.split(" ", 1)[1] for l in REF_PLL.splitlines()}
    ok(len(PLL) == 21 and {p[0] for p in PLL} == set(refp), "PLL 不是完整 21 種")
    for i, p in enumerate(PLL):
        s = case(p[3])
        ok(moved(s) <= LL, f"PLL {p[0]} 動到前兩層")
        ok(set(top(s)) == {"U"}, f"PLL {p[0]} 頂面不是全黃")
        ok(pll_same(s, case(refp[p[0]])), f"PLL {p[0]} 和公開公式表不是同一情況")
        for q in PLL[:i]:
            ok(not pll_same(s, case(q[3])), f"PLL {p[0]} 和 {q[0]} 重複")

    ok([f[0] for f in F2L] == list(range(1, 42)), "F2L 編號不是 1–41")
    seenf = {}
    ok(sorted(f[1] for f in F2L) == list(range(1, 42)), "F2L 對照編號不是 1–41 各一次")
    ends = {"R U' R'": "Pair", "L' U L": "Pair", "R' U R": "Pair", "R U R'": "分離", "L' U' L": "分離", "R' U' R": "分離"}
    for n, _, _, _, alg, kind, memo in F2L:                       # 基本型看公式最後三步
        end = ends.get(" ".join(tokens(alg)[-3:]), kind)
        ok(kind == end, f"F{n} 寫 {kind}，公式結尾是 {end}")
        ok(not ("組成 Pair" in memo and end != "Pair" or "組成分離" in memo and end != "分離"), f"F{n} 備註和公式結尾不同")
    for n, std, _, _, alg, _, _ in F2L:
        s = case(alg)
        ok(moved(s) <= LL | SLOT, f"F2L {n} 動到別的地方")
        r = recolor(run(solved(), REF_F2L[std - 1]))
        ok(same(s, r, f2l_key), f"F2L {n} 和公開公式表不是同一情況")
        k = min(f2l_key(t) for t in u_turns(s))
        ok(k not in seenf, f"F2L {n} 和 F2L {seenf.get(k)} 重複")
        seenf[k] = n
        corner = next(p for (p, _), v in s.items() if v[1] == (1, -1, 1))
        ok(corner in ((1, 1, 1), (1, -1, 1)), f"F2L {n} 的角塊不在看得到的位置 {corner}")

    for c in TWO_LOOK:
        no, alg = c[0], c[3]
        s = case(alg)
        ok(moved(s) <= LL, f"{no} 動到前兩層")
        if no in TEACHER_OLL:
            t = "".join("Y" if v == "U" else "." for v in top(s))
            want, sides = TEACHER_OLL[no]
            if no in ("O1", "O2", "O3"):       # 老師圖只標邊塊
                t = "".join(ch if i % 2 or i == 4 else "." for i, ch in enumerate(t))
                got = ""
            else:
                got = " ".join(f"{f}{i}" for f in "BLRF" for i, v in enumerate(side(s, f)) if v == "U")
                sides = " ".join(sorted(sides.split(), key=lambda q: ("BLRF".index(q[0]), q[1])))
            ok((t, got) == (want, sides), f"{no} 和老師的圖不同：{t} {got}｜老師 {want} {sides}")
        else:
            s, _ = best_auf(alg)
            got = tuple("".join(COLOR[v] for v in side(s, f)) for f in "BLRF")
            if no in ("P1", "P2"):
                got = tuple(g[0] + "." + g[2] for g in got)
            # 顏色整組換（換一面當前面）辨認方式相同，算一致
            ring = "BRGO"
            alts = [tuple("".join(ring[(ring.index(c) + k) % 4] if c in ring else c for c in g) for g in got)
                    for k in range(4)]
            ok(TEACHER_PLL[no] in alts, f"{no} 和老師的圖不同：{got}｜老師 {TEACHER_PLL[no]}")

    alg = {c[0]: c[3] for c in TWO_LOOK}
    full = {o[0]: o[2] for o in OLL}
    for n, no in NICK.items():
        ok(same(case(full[n]), case(alg[no]), oll_key), f"OLL {n} 和 {no} 不是同款")

    for c in CROSS:
        s = case(c[3])
        crossed = {(x, -1, z) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        off = {v[1] for k, v in s.items() if v[1] in crossed and v != solved()[k]}
        ok(off == {(0, -1, 1)}, f"十字 {c[0]} 動到其他十字邊塊 {off}")
    return bad


if __name__ == "__main__":
    b = check()
    print("\n".join(b) if b else f"全過：F2L {len(F2L)}、OLL {len(OLL)}、PLL {len(PLL)}、兩段式 {len(TWO_LOOK)}、十字 {len(CROSS)}")
    sys.exit(bool(b))

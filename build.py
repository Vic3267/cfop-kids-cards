"""產生 A4 講義與公式卡 PDF。先驗算，不過就不輸出。用法：python build.py [檔名關鍵字，例：公式卡]"""
import html
import math
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import verify
from cube import FACES, case, moved, run, solved, tokens
from data import (CORNER, CROSS, EDGE, F2L, F2L_GROUP, KIND, NICK, OLL, OLL_MEMO, PCORNER, PEDGE, PLL, SHAPE_EN)
from data import V_DRILL, V_F2L, V_OLL, V_PLL

HERE = Path(__file__).parent
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
HEX = {"U": "#FFD91A", "D": "#FFFFFF", "F": "#1F6FE0", "B": "#1FA84A", "R": "#E5322D", "L": "#FF8A1F"}
GREY = "#C9CDD3"
INK = "#1B2333"
SRC = "github.com/Vic3267/cfop-kids-cards"
PRO_MOVES = [("D", "Bottom to the right", "底層往右"), ("D'", "Bottom to the left", "底層往左"), 
             ("S", "Middle turns like F", "中層跟 F 同方向"), ("x", "Whole cube up", "整顆往上翻"), ("x'", "Whole cube down", "整顆往下翻"),
             ("y", "Whole cube to the left", "整顆往左轉"), ("y'", "Whole cube to the right", "整顆往右轉"),
             ("l", "Left two layers down", "左邊兩層往下"), ("l'", "Left two layers up", "左邊兩層往上"), ("f'", "Two layers back", "前面兩層逆時針")]


# ---------------------------------------------------------------- 圖
def poly(pts, fill, w=1.6, stroke=INK):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'


def head(p, q, size, col):
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    pts = [q] + [(q[0] - size * math.cos(a + d), q[1] - size * math.sin(a + d)) for d in (.5, -.5)]
    return poly(pts, col, .6, col)


def line(pts, col, w, size, both=False):
    """折線加箭頭；線縮短一點，箭頭才會尖。"""
    def cut(p, q, k):
        d = math.dist(p, q) or 1
        return (q[0] - (q[0] - p[0]) * k / d, q[1] - (q[1] - p[1]) * k / d)
    body = pts[:-1] + [cut(pts[-2], pts[-1], size * .7)]
    if both:
        body[0] = cut(body[1], pts[0], size * .7)
    d = " ".join(f"{x:.2f},{y:.2f}" for x, y in body)
    s = (f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}" '
         f'stroke-linecap="round" stroke-linejoin="round"/>') + head(pts[-2], pts[-1], size, col)
    return s + (head(pts[1], pts[0], size, col) if both else "")


def svg(body, box, cls="pic"):
    return f'<svg class="{cls}" viewBox="{box}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def iso(color, extra=""):
    """斜角圖。color(p, face) 回傳顏色。看得到上、前、右三面。"""
    def pt(x, y, z):
        return ((x - z) * 17.3, (x + z) * 10 - y * 20)
    s = ""
    for x in range(3):
        for z in range(3):
            s += poly([pt(x, 3, z), pt(x + 1, 3, z), pt(x + 1, 3, z + 1), pt(x, 3, z + 1)],
                      color((x - 1, 1, z - 1), "U"))
        for y in range(3):
            s += poly([pt(x, y, 3), pt(x + 1, y, 3), pt(x + 1, y + 1, 3), pt(x, y + 1, 3)],
                      color((x - 1, y - 1, 1), "F"))
    for z in range(3):
        for y in range(3):
            s += poly([pt(3, y, z), pt(3, y, z + 1), pt(3, y + 1, z + 1), pt(3, y + 1, z)],
                      color((1, y - 1, z - 1), "R"))
    if callable(extra):
        s += extra(pt)
    return svg(s, "-56 -64 112 128")


def pic_solved(done):
    def c(p, f):
        return HEX[f] if done(p) else GREY
    return iso(c)


def pic_state(s, show):
    def c(p, f):
        col, home = s[(p, FACES[f])]
        return HEX[col] if show(home) else GREY
    return iso(c)


def pic_f2l(alg):
    pair = {(1, -1, 1), (1, 0, 1)}
    return pic_state(case(alg), lambda h: h in pair or h[1] == -1 or (h[1] == 0))


def pic_cross(alg):
    return pic_state(case(alg), lambda h: h == (0, -1, 1) or sum(map(abs, h)) == 1)


def pale(c):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x * .22 + 255 * .78):02X}" for x in v)


def move_path(m):
    """箭頭走的路（方塊座標 0–3）。"""
    base, back = m.rstrip("'2"), "'" in m
    if base in "RLMrlx":
        x = {"R": 2.5, "L": .5, "M": 1.5, "r": 2, "l": 1, "x": 1.5}[base]
        path, rev = [(x, .35, 3), (x, 3, 3), (x, 3, .5)], back != (base in "LMl")
    elif base == "U":
        path, rev = [(3, 2.5, .5), (3, 2.5, 3), (.35, 2.5, 3)], back
    elif base == "y":
        path, rev = [(3, 1.5, .5), (3, 1.5, 3), (.35, 1.5, 3)], back
    elif base == "D":
        path, rev = [(.35, .5, 3), (3, .5, 3), (3, .5, .5)], back
    elif base == "S":
        path, rev = [(.35, 3, 1.5), (3, 3, 1.5), (3, .35, 1.5)], back
    else:
        path = [(1.5 + 1.02 * math.cos(math.radians(a)), 1.5 + 1.02 * math.sin(math.radians(a)), 3)
                for a in range(215, -46, -10)]
        rev = back
    return path[::-1] if rev else path


def arrow_ok(m):
    """箭頭從哪一面指到哪一面，模擬轉 90 度後顏色就要從那一面跑到那一面。"""
    path, q = move_path(m), m.rstrip("2")
    if q[0] in "Ff":        # 正面的圓弧：順時針＝上面的黃色跑到右邊
        (ax, ay, _), (bx, by, _) = path[0], path[1]
        clock = (ax - 1.5) * (by - 1.5) - (ay - 1.5) * (bx - 1.5) < 0
        return run(solved(), q)[((1, 0, 1), FACES["R"])][0] == ("U" if clock else "D")
    side = {0: "R", 1: "U", 2: "F"}

    def cell(pt):
        return tuple(min(int(v), 2) - 1 for v in pt), side[[i for i in range(3) if pt[i] == 3][0]]
    (_, f0), (p1, f1) = cell(path[0]), cell(path[-1])
    return run(solved(), q)[(p1, FACES[f1])][0] == f0


def pic_move(m):
    base = m.rstrip("'2")
    inlayer = {"R": lambda p: p[0] == 1, "L": lambda p: p[0] == -1, "M": lambda p: p[0] == 0,
               "U": lambda p: p[1] == 1, "F": lambda p: p[2] == 1, "f": lambda p: p[2] >= 0, "r": lambda p: p[0] >= 0,
               "l": lambda p: p[0] <= 0, "D": lambda p: p[1] == -1, "S": lambda p: p[2] == 0, "x": lambda p: True, "y": lambda p: True}[base]

    def arrow(pt):
        pts = [pt(*p) for p in move_path(m)]
        two = f'<text x="40" y="-46" font-size="19" font-weight="900" text-anchor="middle" fill="{INK}">×2</text>' if "2" in m else ""
        return line(pts, "#FFFFFF", 7.5, 15) + line(pts, INK, 3.6, 11) + two
    return iso(lambda p, f: HEX[f] if inlayer(p) else pale(HEX[f]), arrow)


def pic_after(m):
    """轉完的樣子：從完成的方塊實際轉一次。"""
    st = run(solved(), m)
    return iso(lambda p, f: HEX[st[(p, FACES[f])][0]])


def pic_top(s, mode, edges_grey=False):
    """從上往下看。mode: oll / edge（只看邊塊）/ pll。"""
    g, t, o = 22, 9, 14
    out = ""

    def col(p, f):
        c = s[(p, FACES[f])][0]
        if mode == "pll":
            if f != "U" and edges_grey and sum(map(abs, p)) == 2:
                return GREY
            return HEX[c]
        if mode == "edge" and sum(map(abs, p)) == 3:
            return GREY
        return HEX["U"] if c == "U" else GREY
    for z in range(3):
        for x in range(3):
            X, Y = o + x * g, o + z * g
            out += poly([(X, Y), (X + g, Y), (X + g, Y + g), (X, Y + g)], col((x - 1, 1, z - 1), "U"), 1.8)
    e, k = 3 * g, 2.5
    for i in range(3):
        a, b = o + i * g, o + i * g + g
        a2, b2 = a + (k if i == 0 else 0), b - (k if i == 2 else 0)
        n = i - 1
        out += poly([(a, o - 1.5), (b, o - 1.5), (b2, o - 1.5 - t), (a2, o - 1.5 - t)], col((n, 1, -1), "B"), 1.4)
        out += poly([(a, o + e + 1.5), (b, o + e + 1.5), (b2, o + e + 1.5 + t), (a2, o + e + 1.5 + t)], col((n, 1, 1), "F"), 1.4)
        out += poly([(o - 1.5, a), (o - 1.5, b), (o - 1.5 - t, b2), (o - 1.5 - t, a2)], col((-1, 1, n), "L"), 1.4)
        out += poly([(o + e + 1.5, a), (o + e + 1.5, b), (o + e + 1.5 + t, b2), (o + e + 1.5 + t, a2)], col((1, 1, n), "R"), 1.4)
    if mode == "pll":
        to = {p: s[(p, (0, 1, 0))][1] for p in moved(s)}
        if edges_grey:
            to = {p: q for p, q in to.items() if sum(map(abs, p)) == 3}

        def ctr(p, q):
            a = (o + (p[0] + 1.5) * g, o + (p[2] + 1.5) * g)
            b = (o + (q[0] + 1.5) * g, o + (q[2] + 1.5) * g)
            d = math.dist(a, b)
            m = 3.5 / d
            return ((a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m),
                    (b[0] - (b[0] - a[0]) * m, b[1] - (b[1] - a[1]) * m))
        for p, q in to.items():
            if p == q:
                continue
            swap = to.get(q) == p
            if swap and p > q:
                continue
            out += line(list(ctr(p, q)), INK, 2.2, 7.5, both=swap)
    out += f'<text x="47" y="101.5" font-size="8.5" font-weight="700" text-anchor="middle" fill="#3E4A60">Front</text>'
    return svg(out, "0 0 94 104")


# ---------------------------------------------------------------- 公式文字
FACE_CLS = {"R": "cR", "r": "cR", "U": "cU", "u": "cU", "F": "cF", "f": "cF", "L": "cL", "l": "cL"}
ZH = {"R": "上 下 上上", "U": "左 右 左左", "F": "順 逆 順順", "L": "下 上 下下",
      "D": "底拉 底推 底拉拉", "M": "M 中 中中"}        # 老師沒有中文唸法的（M、S、x、y）照他寫英文字母
TRIG = ["R U R' U'", "r U R' U'", "F R' F' R", "R' F R F'", "R U' R' U", "U R U' R'", "R' U' R U", "L' U' L U'",
        "R U2 R'", "R' U2 R", "F' U2 F", "F' U' F", "F' U F", "R U' R'", "R U R'", "R' U' R", "R' U R", "r U r'",
        "r U' r'", "r' U' r", "r' U r"]


def group(alg):
    """切成小組。有括號照括號；沒有就用常見手順自動切。"""
    if "(" in alg:
        out = []
        for part in alg.replace("(", "|(").replace(")", "|").split("|"):
            if part.startswith("("):
                out.append(tokens(part))
            else:
                out += [[t] for t in tokens(part)]
        return out
    ts, out, loose = tokens(alg), [], []
    while ts:
        for tr in TRIG:
            w = tr.split()
            if ts[:len(w)] == w:
                if loose:
                    out.append(loose)
                    loose = []
                out.append(w)
                ts = ts[len(w):]
                break
        else:
            loose.append(ts.pop(0))
            if len(loose) == 3:
                out.append(loose)
                loose = []
    return out + ([loose] if loose else [])


# 老師的唸法和公式切法不同的，中文口訣照老師；轉出來的結果必須和公式一樣（產檔前會檢查）。
CHANT = {"R U2 R' U' R U R' U' R U' R'": "(R U2' R' U') (R U R' U') (R U' R')",
         "M2 U' M2 U' M' U2 M2 U2 M'": "(M2 U') (M2 U') (M' U2' M') (M' U2' M')",
         "L' U' L U' L' U2 L": "(L' U' L U' L' U2' L)",
         "R' U' R U' R' U2 R R U R' U R U2 R'": "(R' U' R U' R' U2' R) (R U R' U R U2 R')",
         "R U2 R2 U' R2 U' R2 U2 R": "(R U2') (R2 U') (R2 U') (R2 U') (U' R)",
         "R2 U R U R' U' R' U' R' U R'": "R (R U R U) (R' U' R' U') (R' U R')",
         "R U' R U R U R U' R' U' R2": "(R U' R) (U R U R) (U' R' U' R') R'"}


def zh_token(t):
    b = t[0]
    if t == "U2'":
        return "右右"
    if b in "xyS" or t == "M":
        return t.replace("'", "’")
    k = b.upper() if b in "rlf" else b
    w = ZH[k].split()[2 if "2" in t else 1 if t.endswith("'") else 0]
    return "".join(c + "*" for c in w) if b in "rlf" else w


def wrap(alg, f, cls):
    gs = []
    for g in group(alg):
        # 一組超過 5 步（整條小魚）在同一個底色裡分兩行，字才夠大
        inner = " ".join(("<br>" if len(g) > 5 and k == 4 else "") + f'<i class="{FACE_CLS.get(t[0], "cX")}{" lh" if t[0] in "Ll" and cls == "zh" else ""}">{f(t)}</i>'
                         for k, t in enumerate(g))
        gs.append(f'<span class="g{"" if len(g) > 1 else " one"}">{inner}</span>')
    return f'<div class="alg {cls}">{" ".join(gs)}</div>'


def en(alg):
    return wrap(alg, lambda t: html.escape(t.replace("'", "’")), "en")


def zh(alg):
    return wrap(CHANT.get(" ".join(tokens(alg)), alg), zh_token, "zh")


# 講義裡指定斷行的口訣：每行幾組
ROWS = {"M2 U' M2 U' M' U2 M2 U2 M'": (2, 1, 1)}


def zh_rows(alg):
    s, rows = zh(alg), ROWS.get(" ".join(tokens(alg)))
    if not rows:
        return s
    gs = s.split(' <span class="g')
    if len(gs) != sum(rows):
        sys.exit(f"指定斷行和組數不合：{alg}")
    ends = {sum(rows[:i + 1]) for i in range(len(rows) - 1)}
    return "".join(("<br>" if i in ends else " " if i else "") + ('<span class="g' if i else "") + g for i, g in enumerate(gs))


# ---------------------------------------------------------------- 共用內容
def two_look_pic(c):
    no, alg = c[0], c[3]
    if no in ("O1", "O2", "O3"):
        return pic_top(case(alg), "edge")
    if no.startswith("O"):
        return pic_top(case(alg), "oll")
    return pic_top(verify.best_auf(alg)[0], "pll", no in ("P1", "P2"))


FOUR = [("C", "Cross", "十字", "Make a white cross.", "先做白色十字", lambda p: p[1] < 1 and (p[1] == 0 and sum(map(abs, p)) == 1 or p[1] == -1 and sum(map(abs, p)) < 3)),
        ("F", "F2L", "前兩層", "Fill in two layers.", "完成前兩層", lambda p: p[1] < 1),
        ("O", "OLL", "頂面變黃", "Make the top yellow.", "把頂面變成全黃", None),
        ("P", "PLL", "排好頂層", "Put the top in place.", "把頂層排到對的位置", lambda p: True)]


def step_pic(i):
    if i == 2:
        return iso(lambda p, f: HEX[f] if p[1] < 1 or f == "U" else GREY)
    return pic_solved(FOUR[i][5])


MOVES = [("R", "Right side up", "右邊往上"), ("R'", "Right side down", "右邊往下"), ("R2", "Right up, two times", "右邊往上兩次"),
         ("U", "Top row to the left", "頂層往左"), ("U'", "Top row to the right", "頂層往右"), ("U2", "Top left, two times", "頂層往左兩次"),
         ("F", "Front turns like a clock", "前面順時針"), ("F'", "Front turns backwards", "前面逆時針"),
         ("L'", "Left side up", "左邊往上"), ("L", "Left side down", "左邊往下"),
         ("r", "Two layers up", "右邊兩層往上"), ("r'", "Two layers down", "右邊兩層往下"),
         ("M", "Middle down", "中間往下"), ("M'", "Middle up", "中間往上"), ("M2", "Middle down, twice", "中間往下兩次")]
# 代號卡用「推」「拉」分方向；公式口訣照老師唸「中」
MOVE_WORD = {"M": "推", "M'": "拉", "M2": "推推"}
MNO = {m[0]: f"M{i + 1}" for i, m in enumerate(MOVES + PRO_MOVES)}


def move_tip(m):
    """代號的規則：小寫、左手、2、撇號。"""
    if m[0] in "rlf":
        return "Small letter: two layers", "有 * 就是兩層一起轉"
    if m[0] == "L":
        return "Left hand", "有底線就是用左手"
    if m[0] == "M":
        return {"M": ("Push it down", "用推的"), "M'": ("Pull it up", "公式唸「中」"), "M2": ("2 = two times", "拉拉也一樣<br>公式唸<br>「中中」")}[m]
    if m == "U2":
        return "2 = two times", "轉兩次，右右也一樣"
    if "2" in m:
        return "2 = two times", "有 2 就轉兩次"
    if "'" in m:
        return "The other way", "反方向轉"
    return "", ""


F2L_EN = {1: "Right-hand pair", 2: "Left-hand pair", 3: "Right-hand split", 4: "Left-hand split"}


def f2l_text(f):
    """回傳（編號, 英文名, 中文名, 公式, 英文提示, 中文備註）。"""
    n, _, g, name, a, kind, memo = f
    tip = "" if n < 5 else "Makes a pair" if kind == "Pair" else "Makes a split pair"
    return f"F{n}", F2L_EN.get(n, F2L_GROUP[g][1]), name, a, tip, memo

CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:'Noto Sans TC','Microsoft JhengHei',sans-serif;color:#1B2333}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page}
.page:last-child{break-after:auto}
svg{display:block}i{font-style:normal}
.alg{font-weight:800;line-height:1.35}.alg .g{display:inline-block;white-space:nowrap;background:#E3E9F3;outline:.2mm solid #9FADC4;outline-offset:-.2mm;border-radius:1.6mm;padding:0 1.3mm;margin:.45mm .1mm}
.alg .g.one{background:none;outline:none;padding:0 .7mm}
.zh{font-family:Verdana,'Noto Sans TC',sans-serif}
.en{font-family:Verdana,'Noto Sans TC',sans-serif;font-weight:700}
.cR{color:#D0211C}.cU{color:#8F6400}.cF{color:#155BC2}.cL{color:#D35F00}.cX{color:#7A2C9E}
.lh{text-decoration:underline;text-underline-offset:.8mm}
"""


OVERFLOW_JS = """<div id="chk"></div><script>
const bad=[];document.querySelectorAll('.page').forEach((p,i)=>{const P=p.getBoundingClientRect(),lim=P.top+P.height*(283/297);
 if(p.querySelector('.sheet')){p.querySelectorAll('.card').forEach(c=>{const C=c.getBoundingClientRect(),pad=C.width*1.5/95;
   c.querySelectorAll('.g,.hint,.bar span,.list,.cells div,.mv div,.mv b,svg').forEach(e=>{const r=e.getBoundingClientRect();
   if(r.left<C.left+pad||r.right>C.right-pad||r.bottom>C.bottom-pad)bad.push('p'+(i+1)+':'+c.innerText.slice(0,18).replace(/\\s+/g,' '))});
   const hit=(a,b,g)=>a.left<b.right+g&&a.right>b.left-g&&a.top<b.bottom+g&&a.bottom>b.top-g,H=c.querySelector('.hole').getBoundingClientRect();c.querySelectorAll('.bar,.kind,.g,.hint,.list,.cells,.mv p,.mv b,.lines p,svg:not(.hole)').forEach(e=>{const r=e.getBoundingClientRect();if(r.height&&hit(r,H,pad*.9))bad.push('p'+(i+1)+' hole:'+c.innerText.slice(0,18));});const bs=[...c.querySelectorAll('.bar>span')].map(e=>e.getBoundingClientRect());if(bs[0].right+4>bs[1].left)bad.push('p'+(i+1)+' bar:'+c.innerText.slice(0,18));const br=c.querySelector('.bar').getBoundingClientRect();if(bs.some(r=>r.top<br.top-1||r.bottom>br.bottom+1))bad.push('p'+(i+1)+' cut:'+c.innerText.slice(0,18));if(!c.querySelector('.body svg'))bad.push('p'+(i+1)+' nopic:'+c.innerText.slice(0,18));const pc=c.querySelector('.body>.pic');if(pc)c.querySelectorAll('.g,.kind').forEach(e=>{if(hit(e.getBoundingClientRect(),pc.getBoundingClientRect(),0))bad.push('p'+(i+1)+' pic:'+c.innerText.slice(0,18))});const m=c.querySelector('.mid'),h=c.querySelector('.hint');if(m&&m.scrollHeight>m.clientHeight+1)bad.push('p'+(i+1)+' mid:'+c.innerText.slice(0,18).replace(/\\s+/g,' '))})}
 else p.querySelectorAll('.box,.tip,table,.p').forEach(e=>{const r=e.getBoundingClientRect();if(r.bottom>lim)bad.push('p'+(i+1)+' bottom '+e.innerText.slice(0,15).replace(/\\s+/g,' '))});
 p.querySelectorAll('.bd>[data-fit]').forEach(t=>{const B=t.parentElement,T=t.getBoundingClientRect();if(t.scrollHeight>B.clientHeight+1||[...t.querySelectorAll('.g')].some(g=>{const r=g.getBoundingClientRect();return r.right>T.right+2||r.left<T.left-2}))bad.push('p'+(i+1)+' fit '+t.closest('.box').innerText.slice(0,18).replace(/\\s+/g,' '))});
 if(p.scrollWidth>p.clientWidth+2||p.scrollHeight>p.clientHeight+2)bad.push('p'+(i+1)+' page');
 p.querySelectorAll('.box').forEach(b=>{if([b,b.querySelector('.bd')].some(e=>e.scrollHeight>e.clientHeight+3))bad.push('p'+(i+1)+' tall '+b.innerText.slice(0,18).replace(/\\s+/g,' '));const t=b.innerText.slice(0,18).replace(/\\s+/g,' '),q=b.querySelector('.bd>.pic'),L=q&&q.getBoundingClientRect(),z=[...b.querySelectorAll('.bar>span')].map(e=>e.getBoundingClientRect());const B=b.getBoundingClientRect();b.querySelectorAll('svg,.cells>div').forEach(e=>{const r=e.getBoundingClientRect();if(r.right>B.right-2||r.left<B.left+2)bad.push('p'+(i+1)+' side '+t)});if(z[0].right+4>z[1].left)bad.push('p'+(i+1)+' bar '+t);if(L&&L.left>B.left+B.width/2)b.querySelectorAll('.g').forEach(e=>{if(e.getBoundingClientRect().right>L.left+1)bad.push('p'+(i+1)+' pic '+t)})});p.querySelectorAll('.box .g').forEach(e=>{const r=e.getBoundingClientRect(),b=e.closest('.box').getBoundingClientRect();if(r.right>b.right-3)bad.push('p'+(i+1)+' wide '+e.innerText)})});
document.getElementById('chk').textContent=bad.length?[...new Set(bad)].join(' | ').replace(/[<>]/g,' '):'OK';</script>"""


def to_pdf(name, body, css):
    doc = f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{name}</title><style>{CSS}{css}</style><body>{body}</body></html>'
    out = HERE / f"{name}.pdf"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        src = Path(td) / "p.html"
        src.write_text(doc, encoding="utf-8")
        chk = Path(td) / "c.html"
        chk.write_text(doc.replace("</body>", OVERFLOW_JS + "</body>"), encoding="utf-8")
        dom = subprocess.run([EDGE_EXE, "--headless", "--disable-gpu", f"--user-data-dir={td}\\u", "--dump-dom", chk.as_uri()],
                             check=True, capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
        got = dom.split('id="chk">')[-1].split("<")[0]
        if got != "OK":
            sys.exit(f"{name} 版面超出：{got[:600]}")
        tmp = Path(td) / "p.pdf"
        subprocess.run([EDGE_EXE, "--headless", "--disable-gpu", f"--user-data-dir={td}\\u", "--no-pdf-header-footer",
                        f"--print-to-pdf={tmp}", src.as_uri()], check=True, capture_output=True, timeout=180)
        out.write_bytes(tmp.read_bytes())
    print(out.name, f"{out.stat().st_size / 1e6:.1f} MB")


# ---------------------------------------------------------------- 公式卡
# 橫式長條 95×54 mm，左上角打洞串鐵環；圖案和編號在另一側，扇開就看得到。
PER = 10
CARD_CSS = """
.sheet{position:absolute;left:10mm;top:13.5mm;width:190mm;height:270mm;display:grid;grid-template-columns:repeat(2,95mm);grid-template-rows:repeat(5,54mm)}
.card{position:relative;outline:.15mm dashed #9AA3B2;padding:2.5mm;overflow:hidden;display:flex;flex-direction:column}
.card.back{outline:none}
.hole{position:absolute;left:5mm;top:5mm;width:6mm;height:6mm}.back .hole{left:auto;right:5mm;visibility:hidden}      /* 不印，只用來檢查洞的位置有留白 */
.reg{position:absolute;width:4mm;height:4mm}
.bar{height:8mm;margin-left:11mm;border-radius:2mm;color:#fff;font-weight:800;font-size:12pt;display:flex;align-items:center;justify-content:space-between;padding:0 2.5mm;flex:none;white-space:nowrap}
.back .bar{font-size:14pt;margin:0 11mm 0 0}.bar small{font-size:9.5pt;font-weight:700;margin:0 1.5mm}
.body{flex:1;min-height:0;display:flex;gap:2mm;padding-top:2.2mm}
.txt{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;text-align:center}
.body>.pic{width:34mm;height:37mm;flex:none;align-self:center}.back .body>.pic{width:30mm;height:33mm}
.mid{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;align-items:center;width:100%}
.hint{flex:none;font-size:9.5pt;line-height:1.3;color:#3E4A60}.back .hint{font-size:10.5pt}
.card .alg{line-height:1.25}
.cells{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:1mm;width:100%;text-align:center}
.cells svg{width:21.5mm;height:23mm;margin:0 auto}.cells b{font-size:15pt;font-family:Verdana;line-height:1.15}
.cells div{font-size:9.5pt;line-height:1.2}.back .cells svg{width:21mm;height:23mm}.back .cells b{font-size:15pt;white-space:nowrap}.back .cells div{font-size:10pt}
.steps svg,.back .steps svg{width:21mm;height:23.5mm}.steps div,.back .steps div{font-size:10pt;font-weight:800;white-space:nowrap}
.mv{display:grid;grid-template-columns:24mm 30mm 4mm 30mm;align-items:center;justify-content:center;width:100%;text-align:center}
.mv svg,.back .mv svg{width:30mm;height:33mm}.mv p{font-size:9pt;font-weight:700;color:#3E4A60;line-height:1.1}.back .mv p{font-size:10pt}
.mv .ar{font-size:15pt;font-weight:900;color:#5A657A}.mv .lt b{display:block;font-family:Verdana,'Noto Sans TC';font-weight:900;line-height:1.15;white-space:nowrap}.mv .lt p{margin-top:1.5mm;line-height:1.25}
.list{text-align:left;font-size:11.5pt;line-height:1.5;width:100%;padding:0 1mm}.list b{font-size:12pt}
.lines{width:100%}.lines p{height:11mm;border-bottom:.25mm solid #B4BCCA}
.foot{position:absolute;left:0;right:0;bottom:5mm;text-align:center;font-size:8pt;color:#6A7488}
"""
# 每條公式放到格子裡最大；最後一行只剩一個代號時，字縮小一點換成好看的分行。
FIT_JS = """<script>
document.querySelectorAll('.mid[data-fit]').forEach(m=>{const a=m.querySelector('.alg'),gs=[...a.querySelectorAll('.g')],M=m.getBoundingClientRect();
 let first=0,pick=0;
 for(let s=+m.dataset.fit;s>=10;s-=.5){if(first&&(s<first*.78||s<13))break;m.style.fontSize=s+'pt';
  const R=gs.map(g=>g.getBoundingClientRect());
  if(a.offsetHeight>M.height||R.some(r=>r.left<M.left||r.right>M.right))continue;
  if(!first)first=s;
  const low=Math.max(...R.map(r=>r.top)),top=Math.min(...R.map(r=>r.top)),n=gs.filter((g,i)=>R[i].top>low-4).reduce((k,g)=>k+g.querySelectorAll('i').length,0);
  if(low-top<4||n>1){pick=s;break}}
 m.style.fontSize=(pick||first||10)+'pt'});
</script>"""
DECK = {"start": "#2456B8", "C": "#4A5568", "F": "#16803A", "O": "#A87400", "P": "#B3261E"}
# 對位十字：正反面在同一個位置，對著光看有沒有疊在一起
REG = "".join(f'<svg class="reg" style="left:{x}mm;top:{y}mm" viewBox="-2 -2 4 4"><path d="M-1.7 0H1.7M0 -1.7V1.7" stroke="#1B2333" stroke-width=".2"/>'
              '<circle r="1" fill="none" stroke="#1B2333" stroke-width=".2"/></svg>' for x in (5.5, 200.5) for y in (8, 285))
HOLE = ('<svg class="hole" viewBox="-3 -3 6 6"><circle r="2.88" fill="#fff" stroke="#5A657A" stroke-width=".24"/>'
        '<path d="M-1.2 0H1.2M0 -1.2V1.2" stroke="#5A657A" stroke-width=".2"/></svg>')


def fs(alg, big, mid, small):
    n = len(tokens(alg))
    return big if n <= 8 else mid if n <= 13 else small


def plain(col, deck, deck_zh, no, title, title_zh, body, body_zh, pic=""):
    """一張卡的正反面。正面：洞在左、圖在右；背面左右相反。"""
    f = (f'<div class="card">{HOLE}<div class="bar" style="background:{col}"><span>{title}</span><span><small>{deck}</small>{no}</span></div>'
         f'<div class="body"><div class="txt">{body}</div>{pic}</div></div>')
    b = (f'<div class="card back">{HOLE}<div class="bar" style="background:{col}"><span>{no}<small>{deck_zh}</small></span><span>{title_zh}</span></div>'
         f'<div class="body">{pic.replace(">Front<", ">前面<")}<div class="txt">{body_zh}</div></div></div>')
    return f, b


def card(col, deck, deck_zh, no, name, name_zh, pic, alg, hint, hint_zh, last=False, kind=""):
    nxt = "O4–O10" if no in ("O1", "O2", "O3") else "P3–P6" if no in ("P1", "P2") else ""
    if nxt:
        hint += f"<br><b>Next: {nxt}</b>"
    if len(name_zh) > 9:
        name_zh = f'<span style="font-size:{11.5 if len(name_zh) < 14 else 10}pt">{name_zh}</span>'
    if len(hint_zh) > 24:
        hint_zh = f'<span style="font-size:9pt">{hint_zh}</span>'
    z = "<br>".join(x for x in (hint_zh, f"<b>接著做 {nxt}</b>" if nxt else "最後轉頂層，把顏色對齊" if last else "") if x)
    return plain(col, deck, kind or deck_zh, no, name, name_zh,
                 f'<div class="mid" data-fit="23">{en(alg)}</div>' + (f'<div class="hint">{hint}</div>' if hint else ""),
                 f'<div class="mid" data-fit="27">{zh(alg)}</div>' + (f'<div class="hint">{z}</div>' if z else ""), pic)


def move_zh(m):
    """左手的口訣和公式一樣加底線，小朋友才對得起來。"""
    return f'<u class="lh">{zh_token(m)}</u>' if m[0] in "Ll" else MOVE_WORD.get(m, zh_token(m))


def moves_card(m, e, z):
    """一個代號一張：左邊大字，中間怎麼轉，右邊轉完的樣子。"""
    k, q, zt = FACE_CLS.get(m[0], "cX"), m.replace("'", "’"), MOVE_WORD.get(m, zh_token(m))
    size = {1: 40, 2: 30}.get(len(zt), 20)
    te, tz = move_tip(m)

    def side(big, pt, small, tip, a, b):
        return (f'<div class="mid"><div class="mv"><div class="lt"><b class="{k}" style="font-size:{pt}pt">{big}</b>{small}<p>{tip}</p></div>'
                f'<div>{pic_move(m)}<p>{a}</p></div><div class="ar">→</div><div>{pic_after(m)}<p>{b}</p></div></div></div>')
    return plain(DECK["start"], "Moves", "代號", MNO[m], e, z, side(q, 38, "", te, "Turn", "After"),
                 side(move_zh(m), size, f'<b class="{k}" style="font-size:18pt">{q}</b>' if zt != q else "", tz, "這樣轉", "轉完"))


def cover(col, t, tz, no, title, title_zh, pic, msg, msgz):
    return plain(col, t, tz, no, title, title_zh, f'<div class="mid"><div class="list">{msg}</div></div>',
                 f'<div class="mid"><div class="list">{msgz}</div></div>', pic)


def stage1_cards():
    """目前上課學的：先熟悉轉動代號，再兩段式 OLL、PLL。"""
    out = [moves_card(*m) for m in MOVES]
    for c in EDGE + CORNER + PCORNER + PEDGE:
        o = c[0][0] == "O"
        out.append(card(DECK[c[0][0]], "OLL" if o else "PLL", "頂面變黃" if o else "排好頂層", c[0], c[2], c[1],
                        two_look_pic(c), c[3], c[5], c[4], not o, KIND[c[0]]))
    return out


SAME_PLL = {n: c[0] for c in PCORNER + PEDGE for n, _, _, a, _, _ in PLL if tokens(a) == tokens(c[3])}


def same_oll(n):
    """回傳（英文名, 中文名, 英文提示, 中文提示）；公式不同就講清楚是同形狀、新公式。"""
    c = {x[0]: x for x in CORNER}[NICK[n]]
    if tokens(dict((k, a) for k, _, a in OLL)[n]) == tokens(c[3]):
        return c[2], c[1], f"Same as {c[0]}", f"{OLL_MEMO[n]}（和 {c[0]} 一樣）"
    return c[2], c[1], f"Same shape as {c[0]}, new moves", f"{OLL_MEMO[n]}（和 {c[0]} 同形狀）"


def stage2_cards():
    s = DECK["start"]
    out = [plain(s, "CFOP", "四步驟", "★", "4 Steps of CFOP", "CFOP 四個步驟",
                 '<div class="mid"><div class="cells steps">' + "".join(
                     f'<div>{step_pic(i)}{i + 1}. {FOUR[i][1]}</div>' for i in range(4)) + "</div></div>"
                 '<div class="hint">Hold it like this: yellow on top, blue in front.</div>',
                 '<div class="mid"><div class="cells steps">' + "".join(
                     f'<div>{step_pic(i)}{i + 1}. {FOUR[i][2]}</div>' for i in range(4)) + "</div></div>"
                 '<div class="hint">拿法：黃色朝上、藍色朝自己</div>')]
    out += [moves_card(*m) for m in PRO_MOVES]
    for no, e, z, a in [(c[0], c[2], c[1], c[3]) for c in CROSS]:
        out.append(card(DECK["C"], "Cross", "十字", no, e, z, pic_cross(a), a, "White and blue go to the bottom front.", "白藍邊塊放到前面底下"))

    out.append(cover(DECK["F"], "F2L", "前兩層", "ALL", "All 41 F2L", "前兩層 41 張", step_pic(1), "Fill in two layers.<br>Learn one card a day.",
                     "角塊和邊塊配成一對，再一起放進右前方的空位。<br>一天學一張就好。"))
    for f in F2L:
        no, e, z, a, he, hz = f2l_text(f)
        out.append(card(DECK["F"], "F2L", F2L_GROUP[f[2]][0], no, e, z, pic_f2l(a), a, he, hz))
    out.append(cover(DECK["O"], "OLL", "頂面變黃", "ALL", "All 57 OLL", "頂面變黃 57 張", step_pic(2), "Make the top yellow.<br>Find the yellow shape.",
                     "先看頂面的黃色排成什麼形狀，再找同樣的卡。"))
    for n, sh, a in OLL:
        e, z, h, hz = same_oll(n) if n in NICK else (SHAPE_EN[sh], sh, "", OLL_MEMO[n])
        out.append(card(DECK["O"], "OLL", "頂面變黃", str(n), e, z, pic_top(case(a), "oll"), a, h, hz))
    out.append(cover(DECK["P"], "PLL", "排好頂層", "ALL", "All 21 PLL", "排好頂層 21 張", step_pic(3), "Put the top in place.<br>Look for eyes and bars.",
                     "<b>眼睛</b>：同一面左右兩角同色<br><b>兩格同色</b>：角和旁邊邊塊同色<br><b>整排</b>：同一面 3 格都同色"))
    for n, gz, ge, a, hz, he in PLL:
        out.append(card(DECK["P"], "PLL", "排好頂層", n, f"{n} Perm", gz, pic_top(verify.best_auf(a)[0], "pll"), a,
                        he + (f" (= {SAME_PLL[n]})" if n in SAME_PLL else ""), hz + (f"（＝{SAME_PLL[n]}）" if n in SAME_PLL else ""), True))
    return out


def note():
    ln = '<div class="mid"><div class="lines">' + "<p></p>" * 3 + "</div></div>"
    return plain(DECK["start"], "Notes", "筆記", "★", "My Trick", "我的小技巧", ln, ln, step_pic(3))


def sheets(cards, label):
    cards = cards + [note()] * (-len(cards) % PER)
    s, total = "", len(cards) // PER
    for i in range(total):
        pg = cards[i * PER:i * PER + PER]
        front = "".join(c[0] for c in pg)
        back = "".join(pg[r + c][1] for r in range(0, PER, 2) for c in (1, 0))     # 長邊翻面，左右對調
        for side, x in (("Front 正面", front), ("Back 背面", back)):
            s += f'<section class="page">{REG}<div class="sheet">{x}</div><div class="foot">{label} · Sheet {i + 1}/{total} · {side} · {"沿虛線裁開，圓圈打洞" if side.startswith("Front") else "這面不用裁，看正面的虛線"}</div></section>'
    return s + FIT_JS


# ---------------------------------------------------------------- 講義
# 和公式卡同款：彩色標題列、公式在左、魔方圖在右。英文在上（卡片正面）、中文在下（卡片背面）。
BOOK_CSS = """
.page{padding:12mm 13mm 14mm}
h1{font-size:25pt;line-height:1.15;font-weight:900}h1 small{display:block;font-size:12pt;color:#5A657A;font-weight:500;margin-top:.5mm}
.tag{display:inline-block;color:#fff;border-radius:2mm;font-weight:800;font-size:11pt;padding:.8mm 3.5mm;margin-bottom:1.5mm}
h2{font-size:15pt;margin-top:5mm;line-height:1.2}h2 small{font-size:11pt;color:#5A657A;font-weight:500;margin-left:1.5mm}
.p{font-size:13pt;line-height:1.45;margin-top:2.5mm}.z{color:#5A657A;font-size:10.5pt}
.grid{display:grid;gap:3mm;margin-top:4mm}.c1{grid-template-columns:1fr}.c2{grid-template-columns:1fr 1fr}.c3{grid-template-columns:repeat(3,1fr);gap:1.6mm;margin-top:3mm}
.box{border:.3mm solid #B9C2D0;border-radius:3mm;padding:2mm;display:flex;flex-direction:column;min-width:0}
.bar{border-radius:2mm;color:#fff;font-weight:800;font-size:12.5pt;line-height:7.4mm;display:flex;justify-content:space-between;padding:0 2.5mm;white-space:nowrap}
.bar small{font-size:9pt;font-weight:700;margin:0 1.5mm}
.bd{flex:1;display:flex;align-items:center;gap:1.5mm;padding-top:1.5mm}
.txt{flex:1;min-width:0;text-align:center}
.pic{width:30mm;height:32mm;flex:none}.c1 .pic{width:46mm;height:46mm}.c1 .bar{font-size:16pt;line-height:9mm}.c1 .bar small{font-size:11pt}
.h{font-size:9.5pt;line-height:1.3;color:#3E4A60}.c1 .h{font-size:12pt}
.zn{font-size:10.5pt;font-weight:800;line-height:1.3;border-top:.25mm dashed #C3CAD6;margin-top:1.2mm;padding-top:1.2mm}.zn small{font-size:8.5pt;color:#7A3E00;font-weight:700;margin-left:1.5mm}
.c1 .zn{font-size:14pt}.c1 .zn small{font-size:11pt}
.box .alg{line-height:1.25}
.c3 .box{padding:1.2mm;border-radius:2mm}.c3 .bar{font-size:8.5pt;line-height:4.8mm;padding:0 1.5mm;border-radius:1.3mm}.c3 .bar small{font-size:7.5pt;margin:0 .8mm}
.c3 .pic{width:18mm;height:18mm}.c3 .bd{gap:.5mm;padding-top:.6mm}.c3 .alg .g{padding:0 .7mm;margin:.2mm 0;border-radius:1mm}
.c3 .zh,.six .zh{border-top:.2mm dashed #C3CAD6;margin-top:.5mm;padding-top:.5mm}
.six{gap:1.5mm;margin-top:2.5mm}.six .box{padding:1.2mm}.six .bar{font-size:10.5pt;line-height:5.6mm}.six .pic{width:26mm;height:26mm}.six .h{font-size:8.5pt}.six .bd{padding-top:.8mm}
.six svg{overflow:visible}.six text[y='101.5']{font-size:11px}
.roomy .pic{width:31mm;height:31mm}.roomy .h{font-size:10pt}.roomy .bar{font-size:12pt;line-height:6.4mm}
.tt{gap:2mm;margin-top:3mm}.tt .box{padding:1.5mm 2mm}.tt .bar{line-height:6.6mm}.tt .bd{padding-top:.8mm}.tt .zn{margin-top:.7mm;padding-top:.7mm}.tt .tip{font-size:11.5pt;padding:2mm 4mm}
.cells{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:1mm;width:100%;text-align:center}
.cells .pic{width:25mm;height:28mm;margin:0 auto}.cells b{font-size:16pt;font-family:Verdana,'Noto Sans TC';line-height:1.2}.cells div{font-size:10pt;line-height:1.3}
.cells .z b{font-size:12.5pt}.four div{font-size:12pt;font-weight:800}.four .z{font-weight:500;font-size:10pt}
.pno{position:absolute;bottom:6mm;right:13mm;font-size:10pt;color:#5A657A}.src{position:absolute;bottom:6mm;left:13mm;font-size:8pt;color:#6A7488}
.c3 text{display:none}
.mv{display:grid;grid-template-columns:23mm 28mm 4mm 28mm;align-items:center;justify-content:center;text-align:center}.mv .pic{width:28mm;height:31mm}
.sm .mv .pic{width:27mm;height:30mm;margin:0 auto}.mv p{font-size:9pt;font-weight:700;color:#3E4A60;line-height:1.1}.mv .ar{font-size:14pt;font-weight:900;color:#5A657A}.mv b{display:block;font-family:Verdana,'Noto Sans TC';font-weight:900;line-height:1.2;white-space:nowrap}
ul{list-style:none;text-align:left;font-size:12.5pt;line-height:1.4}li{margin:1.2mm 0}
.dots{display:grid;gap:1.3mm;margin-top:1.5mm}.dots span{border:.35mm solid #8892A3;border-radius:1.5mm;font-size:9.5pt;font-weight:700;text-align:center;line-height:6.6mm}
.big3 .pic,.c1 .big3 .pic{width:40mm;height:44mm}.big3 div,.big3 b{font-size:14pt}
.abc{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm 2mm;text-align:left;font-size:14pt;line-height:1.25}.abc>div{display:flex;align-items:center;gap:2.5mm}.abc b{font:900 30pt Verdana}
.lab{position:relative;width:46mm;height:50mm;flex:none}.c1 .lab .pic{width:46mm;height:50mm}.lab span{position:absolute;transform:translate(-50%,-50%);font:900 22pt Verdana;color:#fff;-webkit-text-stroke:1.8mm #1B2333;paint-order:stroke fill}
.tip{background:#FFF6D6;border-radius:3mm;padding:3mm 4.5mm;font-size:12.5pt;line-height:1.45;margin-top:4mm}
table{border-collapse:collapse;width:100%;margin-top:4mm;font-size:11pt}td,th{border:.35mm solid #B9C2D0;padding:0 2.5mm;text-align:left}th{background:#EEF2F8;height:8mm}td.c{width:12mm}
"""


def piece(n):
    """只把中心（1）、邊塊（2）或角塊（3）上色。"""
    return iso(lambda p, f: HEX[f] if sum(map(abs, p)) == n else GREY)


def build_book(stage, roomy=False):
    """roomy＝翻譯版：口訣字長，公式頁一頁 8 格、字和圖放大。"""
    pages = []
    S = DECK["start"]

    def page(body):
        pages.append(f'<section class="page">{body}<div class="src">{SRC}</div><div class="pno">{len(pages) + 1}</div></section>')

    def top(col, tag, t, z):
        return f'<span class="tag" style="background:{col}">STAGE {stage} · {tag}</span><h1>{t}<small>{z}</small></h1>'

    def box(col, left, right, body, pic=""):
        pic = pic.replace(">Front<", ">Front 前面<")
        return f'<div class="box"><div class="bar" style="background:{col}"><span>{left}</span><span>{right}</span></div><div class="bd"><div class="txt">{body}</div>{pic}</div></div>'

    def one(deck, no, name, nz, pic, alg, he="", hz="", size=None):
        """一格＝一張卡：上半英文、下半中文。"""
        n = size or fs(alg, 16.5, 13.5, 12)
        k = f"<small>{KIND[no]}</small>" if no in KIND else ""
        return box(DECK[no[0]], name, f"<small>{deck}</small>{no}",
                   f'<div style="font-size:{n}pt">{en(alg)}</div><div class="h">{he}</div>'
                   f'<div class="zn">{nz}{k}</div><div style="font-size:{n - 1}pt">{zh(alg)}</div><div class="h">{hz}</div>', pic)

    def two(cs, size=None):
        return "".join(one("OLL" if c[0][0] == "O" else "PLL", c[0], c[2], c[1], two_look_pic(c), c[3], c[5], c[4],
                           size and (size if len(tokens(c[3])) <= 8 else size - 7)) for c in cs)

    def mbox(m, e, z):
        k, zt = FACE_CLS.get(m[0], "cX"), MOVE_WORD.get(m, zh_token(m))
        return box(S, e, f"<small>{z}</small>{MNO[m]}",
                   f'<div class="mv"><div><b class="{k}" style="font-size:27pt">{m.replace(chr(39), "’")}</b>' + (f'<b class="{k}" style="font-size:{20 if len(zt) < 3 else 16}pt">{move_zh(m)}</b>' if zt != m.replace("'", "’") else "") + "</div>"
                   f'<div>{pic_move(m)}<p>Turn 這樣轉</p></div><div class="ar">→</div><div>{pic_after(m)}<p>After 轉完</p></div></div>')

    def practice(items, h, more=""):
        page(top(S, "PRACTICE", "My Practice Chart", "我的練習表：每天練一次就打一個 ✓") +
             "<table><tr><th>Card</th><th style='white-space:nowrap'>Day 1</th><th>2</th><th>3</th><th>4</th><th>5</th><th>I know it! ★</th></tr>" + "".join(
                 f"<tr style='height:{h}mm'><td><b>{a}</b> {b} <span class='z' style='font-size:9pt'>{z}</span></td>" + "<td class='c'></td>" * 5 + "<td style='width:28mm'></td></tr>"
                 for a, b, z in items) + "</table>"
             "<p class='p' style='font-size:12pt'>My best time <span class='z'>最快紀錄</span>: ______ min ______ sec　　Date <span class='z'>日期</span>: ____________</p>" + more)

    three = lambda cs: [(c[0], c[2], c[1]) for c in cs]

    if stage == 1:
        page(top(S, "START", "Meet the Cube", "認識魔術方塊：先看懂方塊和字母") +
             '<div class="grid c1">' + box(S, "3 kinds of pieces", "<small>三種方塊</small>★", '<div class="cells big3">' + "".join(
                 f'<div>{piece(n)}<b>{e}</b><br>{d}<br><span class="z">{z}</span></div>' for n, e, d, z in [
                     (1, "Center", "1 color", "中心：1 個顏色，不會跑掉"), (2, "Edge", "2 colors", "邊塊：2 個顏色"), (3, "Corner", "3 colors", "角塊：3 個顏色")]) + "</div>") +
             box(S, "What do the letters mean?", "<small>字母是什麼意思？</small>★", '<div class="abc">' + "".join(
                 f'<div><b class="{FACE_CLS.get(k, "cX")}">{k}</b><span>{e}<br><span class="z">{z}</span></span></div>' for k, e, z in [
                     ("R", "Right", "右邊"), ("L", "Left", "左邊"), ("U", "Up", "上面"), ("F", "Front", "前面"), ("M", "Middle", "中間")]) + "</div>",
                 '<div class="lab">' + pic_solved(lambda p: True) + '<span style="left:50%;top:25%">U</span><span style="left:27%;top:63%">F</span><span style="left:73%;top:63%">R</span></div>') +
             box(S, "How to read the letters", "<small>字母怎麼讀？</small>★", "<ul>" + "".join(
                 f'<li><b class="en">{k}</b>　{e}<br><span class="z">{z}</span></li>' for k, e, z in [
                     ("R", "Big letter: look at that side. Turn it like a clock.", "大寫：看著那一面，跟時鐘一樣轉一下。"),
                     ("R&#39;", "Turn it the other way.", "有一撇：倒過來轉。"),
                     ("R2", "Do it two times.", "有 2：轉兩次。"),
                     ("r", "Small letter: two layers together. We write *.", "小寫：兩層一起轉，中文會加 *。")]) + "</ul>") + "</div>")
        page(top(S, "START", "Cube Moves", "轉動代號：先認識這些字母，再開始學公式") +
             '<p class="p">Each letter is one turn. <b class="en">&#39;</b> means turn the other way. <b>2</b> means do it two times.'
             '<br><span class="z">一個字母轉一次；有 &#39; 就反方向轉；有 2 就轉兩次（左左和右右一樣）。</span></p>'
             '<div class="grid c2">' + "".join(mbox(*m) for m in MOVES[:8]) + "</div>")
        page(top(S, "START", "Cube Moves", "轉動代號：左手、兩層、中間") +
             '<div class="grid c2">' + "".join(mbox(*m) for m in MOVES[8:]) +
             '<div class="tip" style="margin:0;display:flex;align-items:center"><div><b class="en">M</b> = push down. <b class="en">M&#39;</b> = pull up.'
             '<br><span class="z">推＝中間往下，拉＝中間往上。<br>公式裡都唸「中」：<br>拉＝中；推推、拉拉＝中中。</span></div></div></div>'
             '<div class="tip"><b>Try it!</b> Start with a solved cube. Do <b class="en">R U R&#39; U&#39;</b> six times. What happens?'
             '<br><span class="z">試試看：拿一顆解好的方塊，做「上左下右」六次，會變成什麼樣子？</span></div>'
             '<div class="tip"><b>Underline</b> = left hand. <b>*</b> = two layers together. <span class="z">有<u>底線</u>＝用左手；有 * ＝兩層一起轉。</span></div>')

        by = {c[0]: c for c in EDGE + CORNER + PCORNER + PEDGE}
        ask = [("O", "1. Yellow cross?", "No cross on top", "頂面還沒有黃色十字", "O1–O3", "O2"), ("O", "2. All yellow?", "Cross, but not all yellow", "有十字，還沒全黃", "O4–O10", "O4"),
               ("P", "3. Four eyes?", "All yellow, but some sides have no eyes", "全黃了，有的面沒有眼睛", "P1–P2", "P1"), ("P", "4. All done?", "Eyes on all 4 sides", "四面都有眼睛，邊塊還沒好", "P3–P6", "P3")]
        page(top(S, "READ", "How to Use the Cards", "怎麼看圖、現在要用哪一張卡") +
             '<div class="grid c1">' + box(S, "How to read a picture", "<small>怎麼看圖</small>★",
                 '<ul><li><b>1.</b> Yellow on top. Look down from above.<br><span class="z">黃色朝上，從上面往下看。</span></li>'
                 '<li><b>2.</b> The side near you is <b>Front</b>.<br><span class="z">靠近自己的那一邊，就是圖的「前面」。</span></li>'
                 '<li><b>3.</b> Turn the top until it looks the same.<br><span class="z">轉頂層，轉到和圖一樣，再開始做公式。</span></li>'
                 '<li><b>4.</b> Gray = do not look at it.　Arrow = where pieces go.<br><span class="z">灰色先不用管；箭頭是方塊要去的地方。</span></li></ul>', two_look_pic(by["O4"])) + "</div>"
             '<h2>Which card do I need? <small>我現在要用哪一張卡？照 1 → 4 的順序看</small></h2>'
             '<div class="grid c2" style="margin-top:2.5mm">' + "".join(
                 box(DECK[k], t, cs, f'<div style="font-size:12.5pt;font-weight:700;line-height:1.35">{e}</div><div class="z" style="margin:1.5mm 0">{z}</div>'
                     f'<div style="font-size:17pt;font-weight:900;color:{DECK[k]}">→ {cs}</div>', two_look_pic(by[n])) for k, t, e, z, cs, n in ask) + "</div>"
             '<div class="tip"><b>Learn one new card. Then do your old cards again.</b><br><span class="z">先學一張新的，再把學過的複習一次，比一次學很多張更快記住。</span></div>')

        page(top(DECK["O"], "OLL PART A", "OLL: Make a Yellow Cross", "兩段式 OLL 之一・翻邊塊：頂面先做出黃色十字") +
             '<p class="p">Look at the top. Only look at the <b>edges</b>. Which picture is it?<br><span class="z">看頂面，只看邊塊，像哪一張圖？已經是十字就跳到下一頁。</span></p>'
             '<div class="grid c1">' + two(EDGE, 24) + "</div>"
             '<div class="tip"><b>Good news:</b> O3 is just O1 and then O2. Learn two, get one free!<br><span class="z">O3 就是 O1 接著做 O2，學兩個送一個。</span></div>')

        page(top(DECK["O"], "OLL PART B", "OLL: Make the Top All Yellow", "兩段式 OLL 之二・翻角塊：頂面變成全黃") +
             '<div class="grid c2 tt">' + two(CORNER) +
             '<div class="tip" style="margin:0;display:flex;align-items:center"><div><b>Learn O4 and O5 first.</b><br>O6 and O7 are made from fish!<br>'
             '<span class="z">先學右燈魚、左燈魚；雙燈魚和兩根串串都是用小魚組成的。</span></div></div></div>')

        page(top(DECK["P"], "PLL", "PLL: Put the Top in Place", "兩段式 PLL：先換角塊，再換邊塊") +
             '<h2>Part A: Corners first <small>先換角塊：找同色的「眼睛」。四面都有就做 Part B。</small></h2>'
             '<div class="grid c2" style="margin-top:2.5mm">' + two(PCORNER) + "</div>"
             '<h2>Part B: Then the edges <small>再換邊塊</small></h2>'
             '<div class="grid c2" style="margin-top:2.5mm">' + two(PEDGE) + "</div>"
             '<div class="tip"><b>Last:</b> turn the top (U) until all sides match. You did it!'
             '<br><span class="z">最後轉頂層，讓四面顏色對齊，完成！</span></div>')

        practice([("M1–M15", "Cube Moves", "轉動代號")] + three(EDGE + CORNER + PCORNER + PEDGE), 10)
        return "".join(pages)

    page(top(S, "START", "The 4 Steps of CFOP", "第二階段：CFOP 四個步驟（OLL、PLL 的兩段式已在第一階段學過）") +
         '<div class="grid c1">' + box(S, "4 Steps of CFOP", "<small>四個步驟</small>★", '<div class="cells four">' + "".join(
             f'<div>{step_pic(i).replace("<svg", "<svg style=width:36mm;height:41mm", 1)}<span style="color:{DECK[k]};font-size:15pt">{i + 1}. {e}</span><br>{d}<div class="z">{z}<br>{dz}</div></div>'
             for i, (k, e, z, d, dz, _) in enumerate(FOUR)) + "</div>") + "</div>"
         '<div class="tip"><b>Hold the cube like this:</b> yellow on top, blue in front, red on the right.'
         '<br><span class="z">拿法：黃色朝上、藍色朝自己、紅色在右邊。</span></div>')

    page(top(S, "START", "Pro Moves", "進階代號：第二階段的公式才會用到") +
         '<div class="grid c2 sm" style="gap:2.5mm">' + "".join(mbox(*m) for m in PRO_MOVES[:6]) + "</div>")
    page(top(S, "START", "Pro Moves", "進階代號：第二階段的公式才會用到") +
         '<div class="grid c2 sm" style="gap:2.5mm">' + "".join(mbox(*m) for m in PRO_MOVES[6:]) +
         '<div class="tip" style="margin:0;display:flex;align-items:center"><div><b>Small letter</b> = two layers together.<br><b>x, y</b> = turn the whole cube.<br>'
         '<span class="z">小寫字母（有 *）＝兩層一起轉；x、y ＝整顆方塊一起轉。</span></div></div></div>')

    page(top(DECK["C"], "STEP 1", "Cross", "第一步：在底部做出白色十字") +
         '<p class="p">1. Find an edge with <b>white</b> on it.<br>2. Look at its other color. Turn the cube so that color is <b>in front</b>.'
         '<br>3. Find the same picture below. Do the moves.<br>4. Do this 4 times: blue, red, green, orange.</p>'
         '<p class="z">找一個有白色的邊塊 → 把它的另一個顏色轉到前面 → 找一樣的圖照著做 → 四個顏色都做一次。圖用藍色當例子。</p>'
         '<div class="grid c2">' + "".join(one("Cross", c[0], c[2], c[1], pic_cross(c[3]), c[3], size=20) for c in CROSS) + "</div>"
         '<div class="tip"><b>Not the same as the pictures?</b> Turn that edge up to the top layer first. Then try again.'
         '<br><span class="z">找不到一樣的圖：先把那個邊塊轉到頂層，再看一次。</span></div>')

    page(top(DECK["F"], "STEP 2", "F2L: Make a Pair", "第二步：角塊和邊塊配成一對，一起放進去") +
         '<p class="p">1. Find a corner with <b>white</b>. Find its edge friend (same two colors).'
         '<br>2. Hold the empty space at the <b>front right</b>.<br>3. Turn the top until you see one of these pictures.<br>4. Do this 4 times.</p>'
         '<p class="z">找有白色的角塊和它的好朋友邊塊 → 空位拿在右前方 → 轉頂層直到像下面的圖 → 四個空位都做一次。</p>'
         '<div class="grid c2">' + "".join(one("F2L", no, e, z, pic_f2l(a), a, he, hz, 18) for no, e, z, a, he, hz in map(f2l_text, F2L[:4])) + "</div>"
         '<div class="tip"><b>Stuck?</b> If a piece is in the wrong space, do <b class="en">R U R&#39;</b> to take it out. <b>Other pictures?</b> See the next F2L pages.'
         '<br><span class="z">卡住了：方塊在錯的空位裡，就做「上左下」把它拿出來。別的圖，看後面的 F2L 完整頁。</span></div>')

    dots = lambda k, t, ns, n: (f'<h2 style="font-size:12.5pt;margin-top:3.5mm;color:{DECK[k]}">{t}</h2><div class="dots" style="grid-template-columns:repeat({n},1fr)">' +
                               "".join(f"<span>{x}</span>" for x in ns) + "</div>")
    practice(three(CROSS) + [f2l_text(f)[:3] for f in F2L[:4]], 9.5,
             '<p class="p"><b>I know it? Color the box!</b> <span class="z">完整公式學會一個，就把那一格塗上顏色。</span></p>' +
             dots("F", "F2L F1–F41", range(1, 42), 15) + dots("O", "OLL 1–57", range(1, 58), 15) + dots("P", "PLL", [x[0] for x in PLL], 11))

    def chunk(k, deck, t, z, xs, per, cls, size):
        if roomy:
            per, cls, size = 8, cls + " roomy", 13
        for i in range(0, len(xs), per):
            part = xs[i:i + per]
            page(top(DECK[k], f"ALL {deck}", f'<span style="font-size:20pt">{t} ({'–'.join(dict.fromkeys((part[0][0], part[-1][0])))})</span>', z + "　Learn one a day. 一天學一個。") +
                 f'<div class="grid {cls}">' + "".join(
                     box(DECK[k], f"{e}<small>{ez}</small>", n,
                         f'<div style="font-size:{size if len(tokens(a)) <= 11 else size - .8}pt">{en(a)}{zh_rows(a)}</div>' + (f'<div class="h">{h}</div>' if h else ""), q)
                     for n, e, ez, q, a, h in part) + "</div>")
    chunk("F", "F2L", "All 41 F2L Pairs", "前兩層完整 41 式", [(no, e, z, pic_f2l(a), a, hz) for no, e, z, a, _, hz in map(f2l_text, F2L)], 12, "c2 six", 10)
    word = lambda e, z, a, h, hz: box(S, e, f"<small>{z}</small>★", (f'<div style="font-size:12pt">{en(a)}{zh(a)}</div>' if a else "") + f'<div class="h">{h}<br>{hz}</div>')
    pages[-1] = pages[-1].replace('</div><div class="src">', '</div><h2>Magic words <small>老師的暗號：看到這些字，就做這些動作</small></h2><div class="grid six" style="grid-template-columns:repeat(4,1fr)">' +
        word("Righty", "手順", "(R U R' U')", "Four moves with your right hand", "右手做四下") + word("Hammer", "槌子", "(R' F R F')", "Down, front, up, back", "下、順、上、逆") +
        word("Fish", "小魚", "(R U R' U R U2 R')", "Fat fish = the first and last moves use two layers", "胖小魚＝第一步和最後一步轉兩層") +
        word("Pair", "Pair", "", "A corner and an edge that match, side by side", "顏色一樣的角塊和邊塊黏在一起") + '</div><div class="src">')
    chunk("O", "OLL", "All 57 OLL Shapes", "頂面完整 57 式", [(str(n), *((same_oll(n)[0].split(" (")[0], same_oll(n)[1]) if n in NICK else (SHAPE_EN[q], q)), pic_top(case(a), "oll"), a, OLL_MEMO[n]) for n, q, a in OLL], 12, "c2 six", 10)
    chunk("P", "PLL", "All 21 PLL Cases", "頂層完整 21 式", [(n, f"{n} Perm", gz, pic_top(verify.best_auf(a)[0], "pll"), a, f"{he}<br>{hz}") for n, gz, _, a, hz, he in PLL], 12, "c2 six", 10)
    return "".join(pages)


def check_all():
    """任一項不過就不輸出。"""
    bad = verify.check()
    known = {m[0] for m in MOVES}
    bad += [f"{c[0]} 用到沒教的代號 {t}" for c in EDGE + CORNER + PCORNER + PEDGE for t in tokens(c[3]) if t not in known]
    bad += [f"{m[0]} 箭頭方向和實際轉動不同" for m in MOVES + PRO_MOVES if not arrow_ok(m[0])]
    bad += verify.check_video()
    every = [c[3] for c in V_DRILL + V_F2L + V_PLL] + [c[1] for c in V_OLL]
    every += [c[3] for c in EDGE + CORNER + PCORNER + PEDGE + CROSS + PLL] + [f[4] for f in F2L] + [o[2] for o in OLL]
    taught = {m[0][0] for m in MOVES + PRO_MOVES}
    bad += [f"用到沒教的代號 {t}：{a}" for a in every for t in tokens(a) if t[0] not in taught]
    bad += [f"口訣對不到任何公式：{a}" for a in CHANT if a not in {" ".join(tokens(x)) for x in every}]
    bad += [f"口訣和公式轉出來不同：{a}" for a, b in CHANT.items() if run(solved(), a) != run(solved(), b)]
    for n, a in [(c[0], c[3]) for c in PEDGE if c[0] == "P6"] + [(c[0], c[3]) for c in PLL if c[0] == "Z"]:
        s = case(a)
        if s[((0, 1, 1), (0, 0, 1))][0] != s[((-1, 1, 1), (-1, 0, 0))][0]:
            bad.append(f"{n} 的提示寫「前面中間和左邊眼睛同色」，和圖不同")
    if bad:
        print("驗算不過，不輸出：", *bad, sep="\n")
        sys.exit(1)


if __name__ == "__main__":
    check_all()
    jobs = [("第一階段_講義_兩段式OLL與PLL", lambda: build_book(1), BOOK_CSS),
            ("第一階段_公式卡40張", lambda: sheets(stage1_cards(), "Stage 1: 2-Look OLL + PLL"), CARD_CSS),
            ("第二階段_講義_完整CFOP", lambda: build_book(2), BOOK_CSS),
            ("第二階段_公式卡140張", lambda: sheets(stage2_cards(), "Stage 2: CFOP"), CARD_CSS)]
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    with ThreadPoolExecutor(2) as ex:
        for f in [ex.submit(to_pdf, n, b(), css) for n, b, css in jobs if want in n]:
            f.result()

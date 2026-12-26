"""A3 桌墊：攤在桌上直接看公式，不放教學文字（教學在 A4 講義）。第一階段正面＋背面影片公式；第二階段照步驟分三張。
用法：python a3.py [檔名關鍵字]。公式、圖、驗算都沿用 build.py。"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import build as b
import verify
from cube import case
from data import CORNER, CROSS, EDGE, F2L, OLL, PCORNER, PEDGE, PLL, V_DRILL, V_F2L, V_OLL, V_PLL
from zy import ZY_CSS, zy

D = b.DECK
S = D["start"]
USED = []           # 用到的每一句中文，之後翻譯照這份清單


def tr(s):
    """每一句中文都從這裡過；之後加語言時在這裡換成譯文，漏翻就停。"""
    if s and s not in USED:
        USED.append(s)
    return s


CSS = """
@page{size:420mm 297mm;margin:0}
.page{width:420mm;height:297mm;padding:8mm 11mm 14.5mm;display:flex;flex-direction:column;gap:2.5mm}
.top{display:flex;align-items:center;gap:5mm;height:12mm;flex:none}
.tag{color:#fff;border-radius:2mm;font-weight:800;font-size:13pt;padding:1mm 4mm;white-space:nowrap}
h1{font-size:25pt;font-weight:900;line-height:1;white-space:nowrap}.sub{white-space:nowrap;font-size:14pt;color:#4A5568;font-weight:500}
.top .key{margin-left:auto;font-size:12pt;color:#1B2333;background:#FFF6D6;border-radius:2mm;padding:1.2mm 4mm;white-space:nowrap}
.grid{min-height:0;display:grid;gap:2mm}
.box{border:.35mm solid #B9C2D0;border-radius:2.5mm;padding:1.2mm;display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}
.bar{border-radius:1.6mm;color:#fff;font-weight:800;font-size:12.5pt;line-height:6.8mm;display:flex;justify-content:space-between;padding:0 2mm;white-space:nowrap;flex:none}
.bar small{font-size:.8em;font-weight:700;margin:0 1mm}
.bd{flex:1;min-height:0;display:flex;align-items:center;padding-top:.8mm}
.txt{flex:1;min-width:0;text-align:center}.txt .pic{margin:0 auto .8mm}
.box .alg{line-height:1.2}.box .alg .g{padding:0 1mm;margin:.3mm 0}.box .alg .g.one{padding:0 .5mm}
.zh2{border-top:.25mm dashed #C3CAD6;margin-top:.8mm;padding-top:.8mm}
.six .bar{font-size:11pt;line-height:6mm}
.moves{display:grid;gap:1.5mm;flex:none}.moves>div{border:.35mm solid #B9C2D0;border-radius:2mm;text-align:center;padding:1mm 0;background:#F6F8FC}
.moves .pic{width:21mm;height:23mm;margin:0 auto}.moves b{font-family:Verdana,'Noto Sans TC';font-weight:900;font-size:16pt;line-height:1.15;white-space:nowrap}.moves b+b{font-size:14pt;margin-left:1.2mm}
.nofront text{display:none}
.src{position:absolute;bottom:5mm;left:11mm;font-size:9pt;color:#6A7488}
"""
# 每格公式放到最大；最後一行只剩一個代號時再縮一點，換成好看的分行
FIT = """<script>document.querySelectorAll('[data-fit]').forEach(t=>{const B=t.closest('.bd');
 t.querySelectorAll('.alg').forEach(a=>a.style.fontSize='6pt');
 const ok=()=>{const T=t.getBoundingClientRect();return t.scrollHeight<=B.clientHeight-3&&[...t.querySelectorAll('.g')].every(g=>{const r=g.getBoundingClientRect();return r.left>=T.left-1&&r.right<=T.right+1})};
 const lone=a=>{const R=[...a.querySelectorAll('.g')].map(g=>[g.getBoundingClientRect().top,g.querySelectorAll('i').length]),lo=Math.max(...R.map(r=>r[0])),hi=Math.min(...R.map(r=>r[0]));return lo-hi>4&&R.filter(r=>r[0]>lo-4).reduce((k,r)=>k+r[1],0)<2};
 const A=[...t.querySelectorAll('.alg')];let first=0,pick=0;
 for(let s=+t.dataset.fit;s>=6;s-=.25){if(first&&s<first*.78)break;A.forEach(a=>a.style.fontSize=s+'pt');if(!ok())continue;if(!first)first=s;if(!A.some(lone)){pick=s;break}}
 A.forEach(a=>a.style.fontSize=(pick||first||6)+'pt')});</script>"""


def size(pic, w):
    return pic.replace("<svg", f'<svg style="width:{w}mm;height:{w}mm"', 1).replace(">Front<", f">Front {tr('前面')}<")


def cell(col, no, e, z, pic, alg, fit, pw, side=False):
    """一格：圖在上、英文公式在中、中文口訣在下；side＝圖在左、公式在右。"""
    p = size(pic, pw)
    return (f'<div class="box"><div class="bar" style="background:{col}"><span>{f"{e}<small>{tr(z)}</small>" if e else tr(z)}</span><span>{no}</span></div>'
            f'<div class="bd">{p if side else ""}<div class="txt" data-fit="{fit}">{"" if side else p}{b.en(alg)}<div class="zh2">{b.zh(alg)}</div></div></div></div>')


def grid(cols, rows, cells, flex=1, cls=""):
    return f'<div class="grid {cls}" style="flex:{flex};grid-template-columns:repeat({cols},minmax(0,1fr));grid-template-rows:repeat({rows},minmax(0,1fr))">{"".join(cells)}</div>'


def moves(ms):
    s = ""
    for m, _, _ in ms:
        k, q, zt = b.FACE_CLS.get(m[0], "cX"), m.replace("'", "’"), b.MOVE_WORD.get(m, b.zh_token(m))
        s += f'<div>{b.pic_move(m)}<b class="{k}">{q}</b>' + (f'<b class="{k}">{tr(b.move_zh(m))}</b>' if zt != q else "") + "</div>"
    return f'<div class="moves" style="grid-template-columns:repeat({len(ms)},1fr)">{s}</div>'


def mat(col, tag, t, z, body, key="Bottom of each picture = Front", kz="圖的下面＝前面"):
    return (f'<section class="page"><div class="top"><span class="tag" style="background:{col}">{tag}</span><h1>{t}</h1><div class="sub">{tr(z)}</div>'
            f'<div class="key">{key} {tr(kz)}</div></div>{body}<div class="src">{b.SRC}</div></section>')


short = lambda e: e.split(" (")[0].replace("counter-clockwise", "other way")


def stage1():
    """現在上課用的，一張全部看完：代號、OLL 10 式、PLL 6 式。"""
    look = lambda c, fit, pw, side=False: cell(D[c[0][0]], c[0], short(c[2]), c[1].split(" (")[0].split("(")[0].strip(), b.two_look_pic(c), c[3], fit, pw, side)
    return mat(S, "STAGE 1", "2-Look OLL + PLL", "先做黃色十字 → 頂面全黃 → 換角塊 → 換邊塊",
               moves(b.MOVES) + grid(5, 2, [look(c, 22, 33) for c in EDGE] + [look(c, 22, 34, True) for c in CORNER], 2) + grid(6, 1, [look(c, 20, 33) for c in PCORNER + PEDGE], 1.12, "six"))


def video():
    """背面：影片有教、正面沒有的公式。"""
    by = {c[0]: c for c in EDGE + CORNER}
    after = lambda a: b.pic_after(a)
    r1 = [cell(S, n, e, z, after(a), a, 20, 30) for n, z, e, a in V_DRILL]
    r1 += [cell(D["C"], c[0], c[2], c[1], b.pic_cross(c[3]), c[3], 20, 30) for c in CROSS]
    r2 = [cell(D["F"], f"F{f[0]}", b.F2L_EN[f[0]], f[3], b.pic_f2l(f[4]), f[4], 20, 30) for f in F2L[:4]]
    r2 += [cell(D["F"], n, e, z, b.pic_f2l(F2L[k - 1][4]), a, 20, 30) for n, z, e, a, k in V_F2L]
    r3 = [cell(D["O"], n + "b", short(by[n][2]), by[n][1].split("(")[0].strip(), b.pic_top(case(a), "edge" if n in "O2 O3" else "oll"), a, 18, 26) for n, a in V_OLL]
    r3 += [cell(D["P"], n, short(e), z, b.pic_top(verify.best_auf(a)[0], "pll", True), a, 18, 26) for n, z, e, a in V_PLL]
    return mat(D["F"], "MORE", "Cross + F2L + More", "十字、前兩層、另一種轉法",
               moves([(m, "", "") for m in ("f", "f'", "D", "D'", "y")]) + grid(6, 1, r1, 1, "six") + grid(6, 1, r2, 1, "six") + grid(7, 1, r3, 1.15, "six nofront"),
               "b = another way", "有 b＝另一種轉法，先照圖擺好") + FIT


# 標題一行放不下就分兩行（上英文、下譯文），還放不下才縮字
BAR_FIT = """<script>document.querySelectorAll('.bar').forEach(e=>{const w=()=>[...e.children].reduce((k,c)=>k+c.getBoundingClientRect().width,0),over=()=>w()>e.clientWidth-20,z=e.querySelector('small');
 if(z&&over()){e.style.lineHeight='1.2';e.style.padding='.5mm 2mm';e.style.alignItems='center';z.style.display='block';z.style.margin='0';let s=parseFloat(getComputedStyle(z).fontSize);while(s>7&&over()){s-=.3;z.style.fontSize=s+'px'}}
 let f=parseFloat(getComputedStyle(e).fontSize);while(f>8&&over()){f-=.4;e.style.fontSize=f+'px'}});</script>"""


def pro(cells_algs):
    """這幾條公式用到的進階代號。"""
    used = set(re.sub(r"[()]", " ", " ".join(cells_algs)).split())
    return [m for m in b.PRO_MOVES if m[0] in used]


def stage2(long=False):
    """第二階段，照步驟分三張：十字＋F2L；OLL 1–42；OLL 43–57 背面 PLL，都是雙面。
    long＝日、越、馬來、泰、法、德：口訣字長，改四張、格子放大。"""
    f2 = [cell(D["C"], c[0], c[2], c[1], b.pic_cross(c[3]), c[3], 24, 30) for c in CROSS]
    f2 += [cell(D["F"], no, e, z, b.pic_f2l(a), a, 20, 27) for no, e, z, a, _, _ in map(b.f2l_text, F2L)]
    name = lambda n, q: (short(b.same_oll(n)[0]), b.same_oll(n)[1].split("(")[0].strip()) if n in b.NICK else (b.SHAPE_EN[q], q)
    ol = [cell(D["O"], str(n), *name(n, q), b.pic_top(case(a), "oll"), a, 20, 30) for n, q, a in OLL]
    pl = [cell(D["P"], n, f"{n} Perm", z, b.pic_top(verify.best_auf(a)[0], "pll"), a, 19, 31) for n, z, _, a, _, _ in PLL]
    if (len(f2), len(ol), len(pl)) != (45, 57, 21):
        sys.exit("第二階段公式數量不對")
    ms = lambda algs: moves(pro(algs))
    if long:
        fk, oz = ("Yellow on top, blue in front", "黃色朝上、藍色朝自己"), "把頂面變成全黃"
        pm = ms([p[3] for p in PLL])
        F, O, P = (lambda t, z, body: mat(D["F"], "STAGE 2", t, z, body, *fk)), (lambda t, body: mat(D["O"], "STAGE 2", t, oz, body)), (lambda t, body: mat(D["P"], "STAGE 2", t, "排好頂層，完成！", body))
        return (F("Cross + F2L (F1–F11)", "先做白色十字 → 再填滿前兩層", ms([c[3] for c in CROSS] + [f[4] for f in F2L]) + grid(5, 3, f2[:15], 1, "six"))
                + F("F2L (F12–F26)", "前兩層", grid(5, 3, f2[15:30], 1, "six")) + F("F2L (F27–F41)", "前兩層", grid(5, 3, f2[30:], 1, "six"))
                + O("OLL (1–18)", ms([o[2] for o in OLL]) + grid(6, 3, ol[:18], 1, "six nofront"))
                + O("OLL (19–39)", grid(7, 3, ol[18:39], 1, "six nofront")) + O("OLL (40–57)", grid(6, 3, ol[39:], 1, "six nofront"))
                + P("PLL (Aa–Jb)", pm + grid(4, 3, pl[:11], 1, "six nofront")) + P("PLL (Na–Z)", pm + grid(4, 3, pl[11:], 1, "six nofront")) + BAR_FIT + FIT)
    return (mat(D["F"], "STAGE 2", "Cross + F2L (F1–F17)", "先做白色十字 → 再填滿前兩層", ms([c[3] for c in CROSS] + [f[4] for f in F2L]) + grid(7, 3, f2[:21], 1, "six"),
                "Yellow on top, blue in front", "黃色朝上、藍色朝自己")
            + mat(D["F"], "STAGE 2", "F2L (F18–F41)", "前兩層", grid(6, 4, f2[21:], 1, "six"), "Yellow on top, blue in front", "黃色朝上、藍色朝自己")
            + mat(D["O"], "STAGE 2", "OLL (1–21)", "把頂面變成全黃", ms([o[2] for o in OLL]) + grid(7, 3, ol[:21], 1, "six nofront"))
            + mat(D["O"], "STAGE 2", "OLL (22–42)", "把頂面變成全黃", grid(7, 3, ol[21:42], 1, "six nofront"))
            + mat(D["O"], "STAGE 2", "OLL (43–57)", "把頂面變成全黃", grid(5, 3, ol[42:], 1, "six nofront"))
            + mat(D["P"], "STAGE 2", "PLL (21)", "排好頂層，完成！", ms([p[3] for p in PLL]) + grid(7, 3, pl, 1, "six nofront")) + BAR_FIT + FIT)


if __name__ == "__main__":
    b.check_all()
    if "第二階段" in " ".join(sys.argv[1:]) or len(sys.argv) < 2:
        b.to_pdf("第二階段_A3桌墊", stage2(), CSS)
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    both = stage1() + video()
    jobs = [("第一階段_A3桌墊", both), ("第一階段_A3桌墊_注音版", zy(re.sub(r"<span>[^<]+<small>([^<]+)</small></span>", r"<span>\1</span>", both)))]   # 注音版標題只留中文
    with ThreadPoolExecutor(2) as ex:
        for f in [ex.submit(b.to_pdf, n, g, CSS + ZY_CSS) for n, g in jobs if want in n]:
            f.result()

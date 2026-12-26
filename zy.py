"""注音版：zy() 幫 HTML 裡每個國字加注音；直接執行＝產第一階段 A4 講義與公式卡注音版（可加檔名關鍵字）。
注音標本調（一、不 不變調），同國小課本。字典沒有的字會停止，不會漏標。"""
import re
import sys

TABLE = """
一ㄧ 二ㄦˋ 三ㄙㄢ 四ㄙˋ 五ㄨˇ 六ㄌㄧㄡˋ 七ㄑㄧ 八ㄅㄚ 九ㄐㄧㄡˇ 十ㄕˊ 上ㄕㄤˋ 下ㄒㄧㄚˋ 左ㄗㄨㄛˇ 右ㄧㄡˋ 前ㄑㄧㄢˊ 後ㄏㄡˋ 中ㄓㄨㄥ 間ㄐㄧㄢ
順ㄕㄨㄣˋ 逆ㄋㄧˋ 推ㄊㄨㄟ 拉ㄌㄚ 底ㄉㄧˇ 頂ㄉㄧㄥˇ 層ㄘㄥˊ 面ㄇㄧㄢˋ 邊ㄅㄧㄢ 角ㄐㄧㄠˇ 心ㄒㄧㄣ 塊ㄎㄨㄞˋ 方ㄈㄤ 魔ㄇㄛˊ 術ㄕㄨˋ 顆ㄎㄜ 整ㄓㄥˇ
黃ㄏㄨㄤˊ 白ㄅㄞˊ 藍ㄌㄢˊ 紅ㄏㄨㄥˊ 綠ㄌㄩˋ 橘ㄐㄩˊ 灰ㄏㄨㄟ 色ㄙㄜˋ 顏ㄧㄢˊ 全ㄑㄩㄢˊ 部ㄅㄨˋ 都ㄉㄡ 有ㄧㄡˇ 沒ㄇㄟˊ 是ㄕˋ 的ㄉㄜ˙ 了ㄌㄜ˙ 不ㄅㄨˋ 會ㄏㄨㄟˋ 要ㄧㄠˋ
先ㄒㄧㄢ 再ㄗㄞˋ 做ㄗㄨㄛˋ 變ㄅㄧㄢˋ 成ㄔㄥˊ 換ㄏㄨㄢˋ 轉ㄓㄨㄢˇ 動ㄉㄨㄥˋ 翻ㄈㄢ 開ㄎㄞ 始ㄕˇ 放ㄈㄤˋ 進ㄐㄧㄣˋ 空ㄎㄨㄥˋ 位ㄨㄟˋ 拿ㄋㄚˊ 出ㄔㄨ 來ㄌㄞˊ 去ㄑㄩˋ 跑ㄆㄠˇ
圖ㄊㄨˊ 看ㄎㄢˋ 同ㄊㄨㄥˊ 張ㄓㄤ 另ㄌㄧㄥˋ 種ㄓㄨㄥˇ 法ㄈㄚˇ 直ㄓˊ 線ㄒㄧㄢˋ 型ㄒㄧㄥˊ 單ㄉㄢ 點ㄉㄧㄢˇ 燈ㄉㄥ 魚ㄩˊ 雙ㄕㄨㄤ 兩ㄌㄧㄤˇ 根ㄍㄣ 串ㄔㄨㄢˋ 眼ㄧㄢˇ 睛ㄐㄧㄥ
字ㄗˋ 坦ㄊㄢˇ 克ㄎㄜˋ 領ㄌㄧㄥˇ 結ㄐㄧㄝˊ 對ㄉㄨㄟˋ 往ㄨㄤˇ 互ㄏㄨˋ 鄰ㄌㄧㄣˊ 居ㄐㄩ 手ㄕㄡˇ 離ㄌㄧˊ 分ㄈㄣ 朝ㄔㄠˊ 在ㄗㄞˋ 夾ㄐㄧㄚˊ
認ㄖㄣˋ 識ㄕˋ 個ㄍㄜˋ 掉ㄉㄧㄠˋ 母ㄇㄨˇ 什ㄕㄣˊ 麼ㄇㄜ˙ 意ㄧˋ 思ㄙ 怎ㄗㄣˇ 讀ㄉㄨˊ 大ㄉㄚˋ 小ㄒㄧㄠˇ 寫ㄒㄧㄝˇ 著ㄓㄜ˙ 那ㄋㄚˋ 跟ㄍㄣ 時ㄕˊ 鐘ㄓㄨㄥ 樣ㄧㄤˋ 撇ㄆㄧㄝˇ 倒ㄉㄠˋ 過ㄍㄨㄛˋ
次ㄘˋ 起ㄑㄧˇ 加ㄐㄧㄚ 代ㄉㄞˋ 號ㄏㄠˋ 這ㄓㄜˋ 完ㄨㄢˊ 線ㄒㄧㄢˋ 用ㄩㄥˋ 公ㄍㄨㄥ 式ㄕˋ 裡ㄌㄧˇ 唸ㄋㄧㄢˋ 試ㄕˋ 解ㄐㄧㄝˇ 好ㄏㄠˇ 還ㄏㄞˊ 自ㄗˋ 己ㄐㄧˇ 近ㄐㄧㄣˋ 靠ㄎㄠˋ 就ㄐㄧㄡˋ
箭ㄐㄧㄢˋ 頭ㄊㄡˊ 管ㄍㄨㄢˇ 現ㄒㄧㄢˋ 哪ㄋㄚˇ 從ㄘㄨㄥˊ 到ㄉㄠˋ 像ㄒㄧㄤˋ 找ㄓㄠˇ 接ㄐㄧㄝ 學ㄒㄩㄝˊ 送ㄙㄨㄥˋ 組ㄗㄨˇ 最ㄗㄨㄟˋ 齊ㄑㄧˊ 讓ㄖㄤˋ 練ㄌㄧㄢˋ 習ㄒㄧˊ 表ㄅㄧㄠˇ
每ㄇㄟˇ 天ㄊㄧㄢ 打ㄉㄚˇ 勾ㄍㄡ 我ㄨㄛˇ 快ㄎㄨㄞˋ 秒ㄇㄧㄠˇ 日ㄖˋ 期ㄑㄧˊ 紀ㄐㄧˋ 錄ㄌㄨˋ 階ㄐㄧㄝ 段ㄉㄨㄢˋ 第ㄉㄧˋ 步ㄅㄨˋ 橫ㄏㄥˊ 和ㄏㄢˋ 隻ㄓ 半ㄅㄢˋ 各ㄍㄜˋ
反ㄈㄢˇ 相ㄒㄧㄤ 找ㄓㄠˇ 排ㄆㄞˊ 隔ㄍㄜˊ 壁ㄅㄧˋ 它ㄊㄚ 你ㄋㄧˇ 只ㄓˇ 已ㄧˇ 經ㄐㄧㄥ 跳ㄊㄧㄠˋ 頁ㄧㄝˋ 完ㄨㄢˊ 新ㄒㄧㄣ 舊ㄐㄧㄡˋ 複ㄈㄨˋ 名ㄇㄧㄥˊ 地ㄉㄧˋ 照ㄓㄠˋ 選ㄒㄩㄢˇ 比ㄅㄧˇ 類ㄌㄟˋ 槌ㄔㄨㄟˊ 子ㄗ˙
擺ㄅㄞˇ 太ㄊㄞˋ 棒ㄅㄤˋ 記ㄐㄧˋ 得ㄉㄜ˙ 懂ㄉㄨㄥˇ 很ㄏㄣˇ 多ㄉㄨㄛ 少ㄕㄠˇ 教ㄐㄧㄠ 所ㄙㄨㄛˇ 以ㄧˇ 如ㄖㄨˊ 果ㄍㄨㄛˇ 長ㄔㄤˊ 筆ㄅㄧˇ 技ㄐㄧˋ 巧ㄑㄧㄠˇ 向ㄒㄧㄤˋ 針ㄓㄣ
"""
ZY = {w[0]: w[1:] for w in TABLE.split()}
PHRASE = {"時候": ["ㄕˊ", "ㄏㄡˋ"]}     # 破音字在這裡依詞指定
TONE = "ˊˇˋ˙"
ZY_CSS = """
.zy{display:inline-flex;align-items:center;white-space:nowrap;line-height:1.16;vertical-align:middle}
.bp{position:relative;display:inline-flex;flex-direction:column;align-items:center;font:700 .43em/.94 'Noto Sans TC';margin-left:.12em;padding-right:.62em}
.bp i{font-style:normal;display:block;height:.92em}.bp em{font-style:normal;position:absolute;right:.02em;bottom:.42em;font-size:1em}
.bp .q{position:static;height:.45em;line-height:.6em}
.lh:has(.zy){text-decoration:none;border-bottom:.5mm solid}
"""


def mark(ch, z):
    t = z[-1] if z[-1] in TONE else ""
    body = "".join(f"<i>{c}</i>" for c in z.rstrip(TONE))
    inner = f'<em class="q">˙</em>{body}' if t == "˙" else body + (f"<em>{t}</em>" if t else "")
    return f'<span class="zy">{ch}<span class="bp">{inner}</span></span>'


def zy(page):
    miss = {}

    def text(s):
        out, i = "", 0
        while i < len(s):
            w = next((w for w in PHRASE if s.startswith(w, i)), None)
            if w:
                out += "".join(mark(c, z) for c, z in zip(w, PHRASE[w]))
                i += len(w)
                continue
            c = s[i]
            if "\u4e00" <= c <= "\u9fff":
                if c in ZY:
                    c = mark(c, ZY[c])
                else:
                    miss[c] = s[max(0, i - 4):i + 5]
            out += c
            i += 1
        return out
    parts = re.split(r"(<script.*?</script>|<svg.*?</svg>|<[^>]+>)", page, flags=re.S)
    out = "".join(p if p.startswith("<") else text(p) for p in parts)
    if miss:
        sys.exit("缺注音：" + "、".join(f"{k}（{v}）" for k, v in miss.items()))
    return out


CSS = """
.page{padding:11mm 13mm 16mm;display:flex;flex-direction:column;gap:3mm}
h1{font-size:25pt;font-weight:900;line-height:1.2}.sub{font-size:15pt;line-height:1.7;color:#3E4A60;font-weight:500}
.g2{flex:1;min-height:0;display:grid;gap:3mm}.r4 .pic{width:31mm;height:33mm}.r4 .box .en{margin-bottom:.5mm}.r4 .alg{line-height:1.25}.r4 .hint{line-height:1.4}.r4 .bar{padding:.4mm 3mm}
.box{border:.35mm solid #B9C2D0;border-radius:3mm;padding:2mm;display:flex;flex-direction:column;min-width:0;min-height:0}
.bar{color:#fff;border-radius:2mm;font-size:15pt;font-weight:800;display:flex;justify-content:space-between;align-items:center;padding:1mm 3mm;white-space:nowrap}
.bd{flex:1;min-height:0;display:flex;align-items:center;gap:3mm;padding-top:1mm}.txt{flex:1;min-width:0;text-align:center}
.pic{width:36mm;height:38mm;flex:none}.alg{line-height:1.4}.box .en{margin-bottom:1.5mm}
.hint{font-size:14pt;line-height:1.6;color:#3E4A60}
li{list-style:none;font-size:16pt;line-height:1.75;text-align:left}ul{text-align:left}
.mv{display:flex;align-items:center;justify-content:space-around;width:100%}.mv b{font-family:Verdana,'Noto Sans TC';font-weight:900;font-size:32pt;display:block;line-height:1.25;text-align:center}.mv b+b{font-size:25pt}
.abc{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;width:100%;font-size:19pt;font-weight:700}.abc b{font:900 32pt Verdana;margin-right:3mm}
.big{font-size:21pt;font-weight:900}
.src{position:absolute;bottom:6mm;left:13mm;font-size:8pt;color:#6A7488}.pno{position:absolute;bottom:6mm;right:13mm;font-size:10pt;color:#5A657A}
table{border-collapse:collapse;width:100%;font-size:14pt}td,th{border:.35mm solid #B9C2D0;padding:0 2.5mm;text-align:left}td{height:12.6mm}td.c{width:13mm}th{background:#EEF2F8;height:11mm}
"""


def book():
    """中文為主、字放大；句子短，一頁少放一點。"""
    import build as b
    from data import CORNER, EDGE, PCORNER, PEDGE
    K, S, pages = b.DECK, b.DECK["start"], []

    def page(t, sub, body):
        pages.append(f'<section class="page"><div><h1>{t}</h1><div class="sub">{sub}</div></div>{body}<div class="src">{b.SRC}</div><div class="pno">{len(pages) + 1}</div></section>')

    def box(col, left, right, body, pic=""):
        return f'<div class="box"><div class="bar" style="background:{col}"><span>{left}</span><span>{right}</span></div><div class="bd"><div class="txt">{body}</div>{pic.replace(">Front<", ">前面<")}</div></div>'

    def g(cols, rows, cells):
        return f'<div class="g2{" r4" if "repeat(4" in rows else ""}" style="grid-template-columns:repeat({cols},minmax(0,1fr));grid-template-rows:{rows}">{"".join(cells)}</div>'

    def f(c, n, hint, name=None):
        return box(K[c[0][0]], name or c[1].split("(")[0].strip().replace("＋", "和"), c[0],
                   f'<div style="font-size:{n}pt">{b.en(c[3])}</div><div style="font-size:{n + 1}pt">{b.zh(c[3])}</div><div class="hint">{hint}</div>', b.two_look_pic(c))

    ul = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    page("認識魔術方塊", "方塊有三種。", g(1, "1.15fr 1fr 1.1fr", [
        box(S, "三種方塊", "★", '<div class="mv">' + "".join(f'<div class="big">{b.piece(n)}{t}<div class="hint">{h}</div></div>' for n, t, h in [
            (1, "中心", "一個顏色"), (2, "邊塊", "兩個顏色"), (3, "角塊", "三個顏色")]) + "</div>"),
        box(S, "字母是什麼意思？", "★", '<div class="abc">' + "".join(f'<div><b class="{b.FACE_CLS.get(k, "cX")}">{k}</b>{z}</div>' for k, z in [
            ("R", "右邊"), ("L", "左邊"), ("U", "上面"), ("F", "前面"), ("M", "中間")]) + "</div>"),
        box(S, "字母怎麼讀？", "★", ul(["<b>R</b>　看著那一面，跟時鐘一樣轉。", "<b>R’</b>　有一撇，倒過來轉。", "<b>R2</b>　有 2，轉兩次。", "<b>r</b>　小寫，兩層一起轉。"]))]))

    def mv(m):
        k, zt = b.FACE_CLS.get(m[0], "cX"), b.move_zh(m)
        return box(S, b.MNO[m], "", f'<div class="mv"><div><b class="{k}">{m.replace(chr(39), "’")}</b><b class="{k}">{zt}</b></div>{b.pic_move(m)}</div>')
    ms = [m[0] for m in b.MOVES]
    page("轉動代號", "看箭頭，跟著轉。", g(2, "repeat(4,minmax(0,1fr))", map(mv, ms[:8])))
    page("轉動代號", "有底線，用左手。有 *，兩層一起轉。", g(2, "repeat(4,minmax(0,1fr))", list(map(mv, ms[8:])) + [
        box(S, "中間怎麼唸？", "★", '<div class="hint">在公式裡，<br>拉，唸「中」。<br>推推，唸「中中」。</div>')]))

    by = {c[0]: c for c in EDGE + CORNER + PCORNER + PEDGE}
    ask = [("O", "1", "頂面沒有黃十字", "O1–O3", "O2"), ("O", "2", "有十字，還沒全黃", "O4–O10", "O4"),
           ("P", "3", "全黃了，有的面沒有眼睛", "P1–P2", "P1"), ("P", "4", "四面都有眼睛", "P3–P6", "P3")]
    page("怎麼看圖？", "黃色朝上，從上面往下看。", g(1, "1fr 2.1fr", [
        box(S, "看圖三步", "★", ul(["1. 靠近自己的，是前面。", "2. 轉上面，轉到和圖一樣。", "3. 開始做公式。灰色不用管。"]), b.two_look_pic(by["O4"])),
        g(2, "1fr 1fr", [box(K[k], n, cs, f'<div class="hint" style="font-size:16pt">{z}</div><div class="big" style="color:{K[k]}">→ {cs}</div>', b.two_look_pic(by[q])) for k, n, z, cs, q in ask])]))

    page("第一步：做黃十字", "只看邊塊，像哪一張圖？", g(1, "1fr 1fr 1fr", [
        f(EDGE[0], 25, "黃線橫著放"), f(EDGE[1], 25, "黃色在後面和左邊"), f(EDGE[2], 19, "先做 O1，再做 O2")]))
    page("第二步：變成全黃", "先學右燈魚和左燈魚。", g(1, "1fr 1fr 1fr", [
        f(CORNER[0], 24, "魚頭在左下，黃燈在右邊"), f(CORNER[1], 24, "用左手做"), f(CORNER[3], 20, "右燈魚做兩次")]))
    page("第二步：變成全黃", "還有四種，一天學一個。", g(1, "repeat(4,minmax(0,1fr))", [
        f(CORNER[2], 18, "兩個黃燈在後面"), f(CORNER[4], 19, "兩個黃燈在左邊"), f(CORNER[5], 22, "黃色角在右邊"), f(CORNER[6], 22, "黃色角在左後和右前")]))
    page("第三步：換角塊", "找一對同色的眼睛。四面都有，就做第四步。", g(1, "1fr 1fr", [
        f(PCORNER[0], 22, "同色的眼睛放左邊"), f(PCORNER[1], 20, "四面都沒有同色的眼睛")]))
    page("第四步：換邊塊", "做完，轉上面，對齊顏色，完成！", g(1, "repeat(4,minmax(0,1fr))", [
        f(PEDGE[0], 20, "整排同色的放後面"), f(PEDGE[1], 20, "整排同色的放後面"), f(PEDGE[2], 22, "和對面換"), f(PEDGE[3], 19, "前面中間和左邊眼睛同色")]))
    page("我的練習表", "每天練一次，打一個勾。", "<table><tr><th>公式</th>" + "".join(f"<th>{i}</th>" for i in range(1, 6)) + "<th style='white-space:nowrap'>我會了</th></tr>" + "".join(
        f'<tr><td><b>{a}</b>　{z}</td>' + '<td class="c"></td>' * 5 + '<td style="width:32mm"></td></tr>' for a, z in
        [("★", "轉動代號")] + [(c[0], c[1].split("(")[0].strip().replace("＋", "和")) for c in by.values()]) + "</table>")
    return zy("".join(pages))


CARD_CSS = """
.back .bar{font-size:14.5pt}.back .bar>span{display:flex;align-items:center}.back .body>.pic{width:26mm;height:28.6mm}
.back .hint{font-size:12pt;line-height:1.35;font-weight:500}
.back .mv{grid-template-columns:31mm 26mm 4mm 26mm}.back .mv svg{width:26mm;height:28.6mm}.back .mv p{font-size:12pt}
.back .mv b .zy{line-height:1.2}
"""
# 公式卡背面的短句；沒列到的卡會出錯停止，不會漏
HINT = {"O1": "黃線橫著放", "O2": "黃色在後面和左邊", "O3": "先做 O1，再做 O2", "O4": "魚頭在左下<br>黃燈在右邊", "O5": "用左手做", "O6": "兩個黃燈在後面",
        "O7": "右燈魚做兩次", "O8": "兩個黃燈在左邊", "O9": "黃色角在右邊", "O10": "黃色角在<br>左後和右前", "P1": "同色的眼睛放左邊",
        "P2": "沒有同色的眼睛", "P3": "整排同色的放後面", "P4": "整排同色的放後面", "P5": "和對面換", "P6": "前面中間和<br>左邊眼睛同色"}


def tip(m):
    """代號卡的短句。"""
    if m[0] == "M":
        return {"M": "用推的", "M'": "公式唸<br>「中」", "M2": "公式唸<br>「中中」"}[m]
    if m[0] == "r":
        return "兩層一起"
    if m[0] == "L":
        return "用左手"
    return "轉兩次" if "2" in m else "反方向" if "'" in m else ""


def cards():
    """公式卡：正面和原版一樣（英文），背面中文加注音。"""
    import build as b
    from data import CORNER, EDGE, PCORNER, PEDGE
    fronts, backs = [c[0] for c in b.stage1_cards()], []
    for m, _, z in b.MOVES:
        k, zt = b.FACE_CLS.get(m[0], "cX"), b.MOVE_WORD.get(m, b.zh_token(m))
        size = 22 if len(zt.rstrip("*")) == 2 else 30 if "*" in zt else 36
        body = (f'<div class="mid"><div class="mv"><div class="lt"><b class="{k}" style="font-size:{size}pt">{b.move_zh(m)}</b>'
                f'<b class="{k}" style="font-size:18pt">{m.replace(chr(39), "’")}</b><p>{tip(m)}</p></div>'
                f'<div>{b.pic_move(m)}<p>這樣轉</p></div><div class="ar">→</div><div>{b.pic_after(m)}<p>轉完</p></div></div></div>')
        backs.append(b.plain(b.DECK["start"], "", "", b.MNO[m], "", z, "", body)[1])
    for c in EDGE + CORNER + PCORNER + PEDGE:
        nxt = "O4–O10" if c in EDGE else "P3–P6" if c in PCORNER else ""
        more = f"<br><b>接著做 {nxt}</b>" if nxt else "<br><b>轉上面，對齊</b>" if c in PEDGE else ""
        name = c[1].split("(")[0].strip().replace("＋", "和")
        backs.append(b.plain(b.DECK[c[0][0]], "", "", c[0], "", name, "",
                             f'<div class="mid" data-fit="27">{b.zh(c[3])}</div><div class="hint">{HINT[c[0]]}{more}</div>', b.two_look_pic(c))[1])
    if len(fronts) != len(backs):
        sys.exit("正反面張數不同")
    page = b.sheets(list(zip(fronts, backs)), "Stage 1: 2-Look OLL + PLL")
    feet = re.findall(r'<div class="foot">.*?</div>', page)      # 頁尾是給大人看的裁切說明，字太小不加注音
    page = zy(re.sub(r'<div class="foot">.*?</div>', "<foot>", page))
    for f in feet:
        page = page.replace("<foot>", f, 1)
    return page


if __name__ == "__main__":
    import build
    build.check_all()
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    for n, make, css in (("第一階段_講義_注音版", book, CSS), ("第一階段_公式卡40張_注音版", cards, build.CARD_CSS + CARD_CSS)):
        if want in n:
            build.to_pdf(n, make(), css + ZY_CSS)

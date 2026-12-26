"""公式與中英文名稱。

OLL／PLL／兩段式：魔方老師 Notion 教材。
F2L：老師「微●進階F2L」「真●進階F2L」兩頁的 41 式。十字：基本公式（老師頁面沒有單顆公式）。
括號＝一口氣做完的一組，照老師的寫法。
"""

# ---- 兩段式（入門主線）：編號, 中文名, 英文名, 公式, 中文提示, 英文提示 ----
EDGE = [
    ("O1", "直線型", "Line", "F (R U R' U') F'", "黃線橫著放", "Hold the line sideways"),
    ("O2", "直角型", "L-Shape", "F (U R U' R') F'", "黃色在後面和左邊", "Yellow at back and left"),
    ("O3", "單點", "Dot", "F (R U R' U') F' U2 F (U R U' R') F'", "直線型＋直角型", "Line, then L-Shape"),
]
CORNER = [
    ("O4", "右燈魚", "Right Fish (Sune)", "(R U R' U R U2 R')", "魚頭在左下，前面的黃燈在右邊", "Fish head at front-left"),
    ("O5", "左燈魚", "Left Fish (Anti-Sune)", "(L' U' L U' L' U2 L)", "用左手做，和右燈魚左右相反", "Left hand: mirror of Right Fish"),
    ("O6", "雙燈魚 ( U )", "Headlights (U)", "(R' U' R U' R' U2 R) (R U R' U R U2 R')", "黃燈在後面；後半是右燈魚", "Two yellow lights at the back"),
    ("O7", "兩根串串 ( H )", "Double Bars (H)", "(R U R' U R U2 R') (R U R' U R U2 R')", "右燈魚做兩次（O4）", "Do Right Fish twice"),
    ("O8", "串串＋眼睛 ( Pi )", "Bar + Eyes (Pi)", "(R U2) (R2 U') (R2 U') (R2 U2 R)", "兩個黃燈在左邊", "Two yellow lights on the left"),
    ("O9", "T字坦克 (T)", "Tank (T)", "(r U R' U') (r' F R F')", "黃色角在右邊，前後各一個黃", "Yellow corners on the right"),
    ("O10", "領結型 (L)", "Bow Tie (L)", "(F R' F' r) (U R U' r')", "黃色角在左後和右前", "Yellow corners: back-left, front-right"),
]
PCORNER = [
    ("P1", "一對眼睛 ( Jb Perm )", "One pair of eyes (Jb)", "(R U R' F') (R U R' U') (R' F R2 U' R')", "同色的兩隻眼睛放左邊", "Matching eyes on the left"),
    ("P2", "沒有眼睛 ( Y Perm )", "No eyes (Y)", "F (R U' R') U' (R U R') F' (R U R' U') (R' F R F')", "四面都找不到同色眼睛", "No matching eyes on any side"),
]
PEDGE = [
    ("P3", "往左 ( 順時針 )", "3 edges, clockwise", "(R2 U R U) (R' U' R' U') (R' U R')", "整排同色的放後面", "Finished side at the back"),
    ("P4", "往右 ( 逆時針 )", "3 edges, counter-clockwise", "(R U' R) (U R U R) (U' R' U' R2)", "整排同色的放後面", "Finished side at the back"),
    ("P5", "對面互換 ( H )", "Swap opposite (H)", "(M2) (U) (M2) (U2) (M2) (U) (M2)", "邊塊是對面的顏色", "Edges show the opposite color"),
    ("P6", "鄰居互換 ( Z )", "Swap neighbors (Z)", "(M2 U') (M2 U') (M' U2) (M2 U2 M')", "前面中間和左邊眼睛同色", "Front middle matches left eyes"),
]
# 老師的分類標籤
KIND = {"O1": "翻邊塊", "O2": "翻邊塊", "O3": "翻邊塊", "O4": "小魚類", "O5": "小魚類", "O6": "小魚類", "O7": "十字類", "O8": "十字類",
        "O9": "手順槌子類", "O10": "手順槌子類", "P1": "換角塊", "P2": "換角塊", "P3": "換三邊", "P4": "換三邊", "P5": "換四邊", "P6": "換四邊"}
# 完整 OLL 裡和兩段式同款的情況（verify.py 會驗）
NICK = {21: "O7", 22: "O8", 23: "O6", 24: "O9", 25: "O10", 26: "O5", 27: "O4"}
TWO_LOOK = EDGE + CORNER + PCORNER + PEDGE

# ---- 十字：解一顆白色邊塊（目標＝前面的底邊） ----
CROSS = [
    ("C1", "白色朝上", "White faces up", "F2"),
    ("C2", "白色朝前", "White faces you", "(U' R' F R)"),
    ("C3", "在右邊夾層", "Edge on the right", "F"),
    ("C4", "在左邊夾層", "Edge on the left", "F'"),
]

# ---- F2L 41（老師的公式、名稱、備註與順序） ----
F2L_GROUP = {
    "free": ("基本型", "Free Pair"), "dis": ("頂層分家", "Apart on top"), "con": ("頂層相黏", "Stuck on top"),
    "cin": ("角在槽裡", "Corner in slot"), "ein": ("邊在槽裡", "Edge in slot"), "both": ("邊角都在槽裡", "Both in slot"),
}
# 編號, 公開對照表的編號, 組, 老師的名稱, 公式, 弄成哪種基本型, 老師的備註
F2L = [
    (1, 1, "free", "右手 Pair", "U (R U' R')", "Pair", "右手開門"),
    (2, 2, "free", "左手 Pair", "y U' (L' U L)", "Pair", "左手開門"),
    (3, 4, "free", "右手 分離", "(R U R')", "分離", "右手上勾下"),
    (4, 3, "free", "左手 分離", "y (L' U' L)", "分離", "左手上勾下"),
    (5, 5, "dis", "藏車頭型 - 右手 1", "(U' R U R') U2 (R U' R')", "Pair", "藏角塊車頭，帶邊塊組成 Pair"),
    (6, 6, "dis", "藏車頭型 - 左手 1", "y' (U R' U' R) U2 (R' U R)", "Pair", "藏角塊車頭，帶邊塊組成 Pair"),
    (7, 7, "dis", "藏車頭型 - 右手 2", "(U' R U2 R') U2 (R U' R')", "Pair", "藏角塊車頭，帶邊塊組成 Pair"),
    (8, 8, "dis", "藏車頭型 - 左手 2", "y' (U R' U2 R) U2 (R' U R)", "Pair", "藏角塊車頭，帶邊塊組成 Pair"),
    (9, 9, "dis", "藏車頭型 - 左分離", "(U' R U' R') U y (L' U' L)", "分離", "藏角塊車頭，帶邊塊組成分離型，也可以藏邊塊，帶角塊組成分離型"),
    (10, 10, "dis", "藏車頭型 - 右分離", "(U' R U R') U (R U R')", "分離", "藏角塊車頭，帶邊塊組成分離型，也可以藏邊塊，帶角塊組成分離型"),
    (11, 21, "dis", "白角朝上 - 感情好 1", "(U2 R U R') U (R U' R')", "Pair", "邊對齊側邊顏色，打開空槽把角塊往邊塊上丟組成 Pair"),
    (12, 22, "dis", "白角朝上 - 感情好 2", "y' (U2 R' U' R) U' (R' U R)", "Pair", "邊對齊側邊顏色，打開空槽把角塊往邊塊上丟組成 Pair"),
    (13, 19, "dis", "白角朝上 - 感情不好 1", "(U R U2 R') U (R U' R')", "Pair", "邊對齊側邊顏色，打開空槽把角塊往邊塊上丟組成 Pair"),
    (14, 20, "dis", "白角朝上 - 感情不好 2", "y' (U' R' U2 R) U' (R' U R)", "Pair", "邊對齊側邊顏色，打開空槽把角塊往邊塊上丟組成 Pair"),
    (15, 12, "con", "橫向麻花捲 - 右側", "y' (U R' U2 R U') y (R U R')", "分離", "藏角塊車頭，帶邊塊組成分離型"),
    (16, 11, "con", "橫向麻花捲 - 左側", "(U' R U2 R' U) y' (R' U' R)", "分離", "藏角塊車頭，帶邊塊組成分離型"),
    (17, 14, "con", "雷神之槌 I - 右手", "(U' R U' R') U (R U R')", "分離", "把白色角塊當槌子往下槌，帶邊塊移動一步組成分離型"),
    (18, 13, "con", "雷神之槌 I - 左手", "y' (U R' U R) U' (R' U' R)", "分離", "把白色角塊當槌子往下槌，帶邊塊移動一步組成分離型"),
    (19, 15, "con", "帽子型 - 右手", "(R' D' R U' R' D R) U (R U' R')", "Pair", "把角塊藏到左下角，移動邊塊，再把角塊拿出來組成 Pair"),
    (20, 16, "con", "帽子型 - 左手", "(R' D' R U R' D R) y U' (L' U L)", "Pair", "把角塊藏到左下角，移動邊塊，再把角塊拿出來組成 Pair"),
    (21, 17, "con", "雷神之槌 II - 右手", "(R U2 R') U' (R U R')", "分離", "把白色角塊當槌子往邊塊槌，開門移動兩步關門組成分離型"),
    (22, 18, "con", "雷神之槌 II - 左手", "y (L' U2 L) U (L' U' L)", "分離", "把白色角塊當槌子往邊塊槌，開門移動兩步關門組成分離型"),
    (23, 23, "con", "衣服型 - 右手", "(U R U' R') U' (R U' R') U (R U' R')", "Pair", "填角塊變成右電梯（F27）"),
    (24, 24, "con", "衣服型 - 左手", "F (U R U' R') F' (R U' R')", "Pair", "做 OLL 44 組成 Pair"),
    (25, 26, "cin", "右樓梯", "(U R U R') y U' (L' U' L)", "分離", "就跟第二層解法一樣"),
    (26, 25, "cin", "左樓梯", "y (U' L' U' L) y' U (R U R')", "分離", "就跟第二層解法一樣"),
    (27, 27, "cin", "右電梯", "(R U' R') U (R U' R')", "Pair", "特徵：角塊抬起來會跟邊塊配對，把白色朝自己，把角塊拿出來即可組成 Pair"),
    (28, 28, "cin", "左電梯", "y (L' U L) U' (L' U L)", "Pair", "特徵：角塊抬起來會跟邊塊配對，把白色朝自己，把角塊拿出來即可組成 Pair"),
    (29, 30, "cin", "右閃身步", "(R U R') U' (R U R')", "分離", "特徵：角塊抬起來不會跟邊塊配對，把白色朝側邊，把角塊拿出來閃開邊塊即可組成分離型"),
    (30, 29, "cin", "左閃身步", "y (L' U' L) U (L' U' L)", "分離", "特徵：角塊抬起來不會跟邊塊配對，把白色朝側邊，把角塊拿出來閃開邊塊即可組成分離型"),
    (31, 31, "ein", "倒立型", "U' (R' F R F') (R U' R')", "Pair", "角塊後丟做一次槌子公式"),
    (32, 32, "ein", "倒立麻花捲", "(U R U' R') (U R U' R') U (R U' R')", "Pair", "兩次左上右下湊成基本型"),
    (33, 33, "ein", "特殊藏車頭 - 右手感情好", "(U' R U' R') U2 (R U' R')", "Pair", "車頭放後面藏 把邊塊帶出來組成 Pair"),
    (34, 34, "ein", "特殊藏車頭 - 左手感情好", "y (U L' U L) U2 (L' U L)", "Pair", "車頭放後面藏 把邊塊帶出來組成 Pair"),
    (35, 35, "ein", "特殊藏車頭 - 右手感情不好", "(U' R U R') y' U (R' U' R)", "分離", "車頭放後面藏 把邊塊帶出來組成分離型"),
    (36, 36, "ein", "特殊藏車頭 - 左手感情不好", "y (U L' U' L) y' U' (R U R')", "分離", "車頭放後面藏 把邊塊帶出來組成分離型"),
    (37, 37, "both", "入槽麻花捲", "(R U' R') U y' (R' U2 R) U2 (R' U R)", "Pair", "拆開拿出來變成藏車頭型 - 左手 2（F8）"),
    (38, 38, "both", "歪歪車頭 - 前燈", "(R U' R') U' (R U R') U2 (R U' R')", "Pair", "拆開拿出來變成藏車頭型 - 右手 1（F5）"),
    (39, 39, "both", "歪歪車頭 - 側燈", "(R U' R') U (R U2 R') U (R U' R')", "Pair", "拆開拿出來變成白角朝上 - 感情不好 1（F13）"),
    (40, 41, "both", "亂七八糟 - I", "(R U' R') (r U' r') U2 (r U r')", "Pair", "當公式記"),
    (41, 40, "both", "亂七八糟 II", "(r U' r') U2 (r U r') (R U R')", "分離", "當公式記"),
]

# ---- OLL 57（老師公式庫） ----
SHAPE_EN = {
    "單點": "Dot", "方形": "Square", "小閃電": "Small Lightning", "小 L 形": "Small L",
    "大 L 形": "Big L", "十字": "Cross", "純翻邊": "Edges only", "馬桶形": "Toilet",
    "P 形": "P-Shape", "T 形": "T-Shape", "C 形": "C-Shape", "Q 形": "Q-Shape",
    "W 形": "W-Shape", "大閃電": "Big Lightning", "純直線": "Line",
}
OLL = [
    (1, "單點", "(R U2) (R2 F R F') U2 (R' F R F')"),
    (2, "單點", "F (R U R' U') S (R U R' U') f'"),
    (3, "單點", "(R' F2) (R2 U2 R') F (R U2) (R2 F2 R)"),
    (4, "單點", "(R' F2) (R2 U2 R') F' (R U2) (R2 F2 R)"),
    (5, "方形", "(l' U2 L U L' U l)"),
    (6, "方形", "(r U2 R' U' R U' r')"),
    (7, "小閃電", "(r U R' U R U2 r')"),
    (8, "小閃電", "(l' U' L U' L' U2 l)"),
    (9, "小 L 形", "(R U R' U') (R' F) (R2 U R' U') F'"),
    (10, "小 L 形", "(R U R') U (R' F R F') (R U2 R')"),
    (11, "小閃電", "r' (R2 U R' U R U2 R') (U M')"),
    (12, "小閃電", "M' (R' U' R U' R' U2 R) (U' M)"),
    (13, "大 L 形", "(r U' r') U' (r U r') (F' U F)"),
    (14, "大 L 形", "(R' F R) U (R' F' R) (F U' F')"),
    (15, "大 L 形", "(r' U' r) (R' U' R U) (r' U r)"),
    (16, "大 L 形", "(r U r') (R U R' U') (r U' r')"),
    (17, "單點", "(R U R') U (R' F R F') U2 (R' F R F')"),
    (18, "單點", "(r U R' U R U2) (r2 U' R U' R' U2 r)"),
    (19, "單點", "(M U) (R U R' U') M' (R' F R F')"),
    (20, "單點", "(r U R' U') M2 (U R U' R') (U' M')"),
    (21, "十字", "(R U R' U) (R U' R' U) (R U2 R')"),
    (22, "十字", "(R U2) (R2 U') (R2 U') (R2 U2 R)"),
    (23, "十字", "(R2 D') (R U2 R') D (R U2 R)"),
    (24, "十字", "(r U R' U') (r' F R F')"),
    (25, "十字", "(F R' F' r) (U R U' r')"),
    (26, "十字", "(R U2 R' U' R U' R')"),
    (27, "十字", "(R U R' U R U2 R')"),
    (28, "純翻邊", "(r U R' U') M (U R U' R')"),
    (29, "馬桶形", "(R U R' U') (R U' R') (F' U' F) (R U R')"),
    (30, "馬桶形", "(F U) (R U2 R') U' (R U2 R') (U' F')"),
    (31, "P 形", "(R' U' F) (U R U' R') (F' R)"),
    (32, "P 形", "S (R U R' U') (R' F R f')"),
    (33, "T 形", "(R U R' U') (R' F R F')"),
    (34, "C 形", "F (R U R' U') (R' F' r) (U R U' r')"),
    (35, "Q 形", "(R U2) (R2 F R F') (R U2 R')"),
    (36, "W 形", "(L' U' L U') (L' U L U) (L F' L' F)"),
    (37, "Q 形", "(F R' F' R) (U R U' R')"),
    (38, "W 形", "(R U R' U) (R U' R' U') (R' F R F')"),
    (39, "大閃電", "(R U R') (F' U' F) U (R U2 R')"),
    (40, "大閃電", "(R' F) (R U R' U') (F' U R)"),
    (41, "馬桶形", "(R U R' U R U2 R') F (R U R' U') F'"),
    (42, "馬桶形", "(R' U' R U' R' U2 R) F (R U R' U') F'"),
    (43, "P 形", "(R' U') (F' U F) R"),
    (44, "P 形", "F (U R U' R') F'"),
    (45, "T 形", "F (R U R' U') F'"),
    (46, "C 形", "(R' U') (R' F R F') (U R)"),
    (47, "小 L 形", "F' (L' U' L U) (L' U' L U) F"),
    (48, "小 L 形", "F (R U R' U') (R U R' U') F'"),
    (49, "小 L 形", "(r U') (r2 U) (r2 U) (r2 U' r)"),
    (50, "小 L 形", "(r' U) (r2 U') (r2 U') (r2 U r')"),
    (51, "純直線", "F (U R U' R') (U R U' R') F'"),
    (52, "純直線", "(R' F' U' F) (U' R U R' U R)"),
    (53, "小 L 形", "(r' U' R U') (R' U R U') (R' U2 r)"),
    (54, "小 L 形", "(r U R' U) (R U' R' U) (R U2 r')"),
    (55, "純直線", "(R U2) (R2 U' R) (U' R' U2) (F R F')"),
    (56, "純直線", "(r U r') (U R U' R') (U R U' R') (r U' r')"),
    (57, "純翻邊", "(R U R' U') M' (U R U' r')"),
]

# ---- PLL 21（老師公式庫；開頭的 y 轉體拿掉，圖直接畫成開始做的方向） ----
PLL = [
    ("Aa", "純換角", "Corners only", "x (R' U R') D2 (R U' R') (D2 R2)", "2×2 方塊＋眼睛", "2×2 block + eyes"),
    ("Ab", "純換角", "Corners only", "x (R2 D2) (R U R') D2 (R U' R)", "2×2 方塊＋眼睛", "2×2 block + eyes"),
    ("E", "純換角", "Corners only", "x' (R U' R') D (R U R') D' (R U R') D (R U' R') D'", "沒有任何相連的同色", "No matching bars"),
    ("F", "鄰邊換", "Adjacent swap", "(R' U' F') (R U R' U') (R' F R2) (U' R' U') (R U R') (U R)", "只有一整排 3 格同色", "Only one full 3-bar"),
    ("Ga", "四大天王", "G family", "(R2 U R' U) (R' U' R U') (R2 U') D (R' U R) D'", "左邊眼睛＋兩格同色在前面", "Eyes left, 2-bar in front"),
    ("Gb", "四大天王", "G family", "(R' U' R) (U D') (R2 U R' U) (R U' R U') (R2 D)", "左邊眼睛＋兩格同色在右邊後方", "Eyes left, 2-bar right-back"),
    ("Gc", "四大天王", "G family", "(R2 F2 R) U2 (R U2 R') F (R U R' U') (R' F R2)", "右邊眼睛＋兩格同色在前面", "Eyes right, 2-bar in front"),
    ("Gd", "四大天王", "G family", "(R U R') (U' D) (R2 U' R U') (R' U R' U) (R2 D')", "左邊眼睛＋兩格同色在右邊前方", "Eyes left, 2-bar right-front"),
    ("H", "純換邊", "Edges only", "(M2) (U) (M2) (U2) (M2) (U) (M2)", "四面眼睛＋對面的顏色", "4 eyes, opposite colors"),
    ("Ja", "鄰邊換", "Adjacent swap", "(R' U L') U2 (R U' R') U2 (R L)", "整排 3 格＋旁邊兩格同色", "3-bar + 2-bars"),
    ("Jb", "鄰邊換", "Adjacent swap", "(R U R' F') (R U R' U') (R' F R2 U' R')", "整排 3 格＋旁邊兩格同色", "3-bar + 2-bars"),
    ("Na", "對角換", "Diagonal swap", "(R U R' U) (R U R' F') (R U R' U') (R' F R2 U' R') U2 (R U' R')", "四面都是右邊兩格同色", "2-bar on the right, all sides"),
    ("Nb", "對角換", "Diagonal swap", "(R' U L') U2 (R U' L) (R' U L') U2 (R U' L)", "四面都是左邊兩格同色", "2-bar on the left, all sides"),
    ("Ra", "鄰邊換", "Adjacent swap", "(R U R' F') (R U2 R') U2 (R' F R) (U R U2 R')", "像 T，但只有前面兩格同色", "Like T, 2-bar in front only"),
    ("Rb", "鄰邊換", "Adjacent swap", "(R2 F R) (U R U' R') F' (R U2 R') (U2 R)", "像 T，但只有後面兩格同色", "Like T, 2-bar at back only"),
    ("T", "鄰邊換", "Adjacent swap", "(R U R' U') (R' F R2) (U' R' U') (R U R' F')", "前後都有兩格同色", "2-bars in front and back"),
    ("Ua", "純換邊", "Edges only", "(R U' R) (U R U R) (U' R' U' R2)", "整排 3 格＋三面眼睛", "3-bar + 3 eyes"),
    ("Ub", "純換邊", "Edges only", "(R2 U R U) (R' U' R' U') (R' U R')", "整排 3 格＋三面眼睛", "3-bar + 3 eyes"),
    ("V", "對角換", "Diagonal swap", "(R' U R' U') (R D') (R' D R') (U D') (R2 U' R2) (D R2)", "2×2 方塊，沒有眼睛", "2×2 block, no eyes"),
    ("Y", "對角換", "Diagonal swap", "F (R U' R') U' (R U R') F' (R U R' U') (R' F R F')", "兩組兩格同色夾一個角", "Two 2-bars around a corner"),
    ("Z", "純換邊", "Edges only", "(M2 U') (M2 U') (M' U2) (M2 U2 M')", "前面中間和左邊眼睛同色", "Front middle matches left eyes"),
]

# ---- 老師每一式 OLL 內頁的「記憶方式」原文（* ＝老師標紅底，兩層一起轉） ----
OLL_MEMO = {
    1: "U2 拿出去 → 槌子 U2 槌子",
    2: "一層十字公式+兩層十字公式",
    3: "(下 槌兩次 回) (上 推兩次 回) 把3顆黃色抬起來 兩個括號逆序回去",
    4: "(下 槌兩次 回) (上 推兩次 回) 把3顆黃色抬起來 兩個括號逆序回去",
    5: "左手做逆序胖小魚",
    6: "右手做逆序胖小魚",
    7: "右手胖小魚 (第一步跟最後一步動兩層)",
    8: "左手胖小魚 (第一步跟最後一步動兩層)",
    9: "大T(OLL 33)+小T(OLL 45) 的消步",
    10: "保留pair拿出來 → U → 槌子 U2放進去",
    11: "M → 右小魚 → 解黃色",
    12: "M' → 後面小魚 → 解黃色",
    13: "保留右下角豆腐(2x2)拿出來 → 橫切一刀(把pair推出去) → 塞十字邊 → 解pair",
    14: "保留左下角豆腐(2x2)拿出來 → 橫切一刀(把pair推出去) → 塞十字邊 → 解pair",
    15: "拆掉右後方豆腐拿出來 → 沿著剛剛的三步做一次手順 → 把豆腐拼回去",
    16: "拆掉右前方豆腐拿出來 → 沿著剛剛的三步做一次手順 → 把豆腐拼回去",
    17: "保留pair拿出來 → U → 槌子 U2 槌子",
    18: "前面胖小魚+後面胖小魚",
    19: "M U → 上左下右 → M' → 槌子",
    20: "r 左下右 → M2 → 左上右下把pair放回去 → 解黃色",
    21: "兩次右手小魚消步",
    22: "右前pair U2 拿出去 → 右後拿出來 → 右前放進去 → 右後 U2 放進去",
    23: "下下 底推 U2 拿出去 底拉 上 U2 上",
    24: "跟大T(OLL 33)的公式很像，只是有兩步要動兩層",
    25: "跟大Q(OLL 37)的公式很像，只是有兩步要動兩層",
    26: "右手逆小魚 (其實就是左小魚 or 背後小魚)",
    27: "右小魚",
    28: "上*左下右 → M → 左上右下",
    29: "上左下右 → 上右下拆pair → F' U' F 組pair → 解回去",
    30: "F U → U2 把 pair 放進來 → U' → U2 把 pair 拿出去 → 解回去",
    31: "R' U' F → 左上右下 → 解回去",
    32: "S → 大T(OLL 33) 結尾變 f'",
    33: "手順 + 槌子 (大T)",
    34: "解十字+L(OLL 25) 消步",
    35: "U2 拿出來 → 槌子 → U2 拿回來 (小Q)",
    36: "左手版的 OLL 38",
    37: "逆槌子 + 左上右下 (大Q)",
    38: "pair拿出去+勾 → pair拿回來+回 槌子",
    39: "pair拿出去 → F' U' F + U U2放進來",
    40: "下 槌(F) + 上左下右 + F' U R",
    41: "右小魚 + 小T(OLL 45)",
    42: "背後小魚 + 小T(OLL 45)",
    43: "下右 F' U F 上",
    44: "順左上右下逆",
    45: "順上左下右逆",
    46: "下右 → 槌子 → 左上",
    47: "左手版的 OLL 48",
    48: "順 上左下右兩次 逆",
    49: "前面拿豆腐 → 後面拿豆腐 → 前面放豆腐 → 後面放豆腐",
    50: "後面拿豆腐 → 前面拿豆腐 → 後面放豆腐 → 前面放豆腐",
    51: "順 左上右下兩次 逆",
    52: "小T (OLL 43 的逆序) + 背後逆小魚消步",
    53: "背後做 H(OLL 21)，第一步跟最後一步動兩層",
    54: "前面做 H(OLL 21)，第一步跟最後一步動兩層",
    55: "前面 U2 拿出來 → 後面拿出來 → U' 下 U2 把槌子做完",
    56: "r U r' 左上右下兩次 r U' r'",
    57: "上左下右 → M' → 左上右下*",
}

# ---- 影片「一部影片學會魔術方塊速解（2026新版）」（魔術方塊大小事，youtu.be/G-_XKhwRukw）畫面上的公式，只收第一階段沒有的 ----
V_DRILL = [("H1", "手順一", "Righty", "(R U R' U')"), ("H2", "手順二", "Down down up", "(R' F R U')")]
V_F2L = [("F5", "拿出來", "Take it out", "(R U R')", 37), ("F6", "分開", "Split", "(R U2 R')", 21)]   # 最後一欄＝圖用哪一個 F2L 情況
# 同一張圖的另一種轉法：第一階段的編號, 公式
V_OLL = [("O2", "f (R U R' U') f'"), ("O3", "F (R U R' U') F' f (R U R' U') f'"), ("O5", "(R' U' R U' R' U2 R)"),
         ("O6", "(R2 D') (R U2 R') D (R U2 R)"), ("O7", "(R U2 R' U') (R U R' U') (R U' R')"), ("O10", "F' (r U R' U') (r' F R)")]
V_PLL = [("P1b", "一對眼睛", "Eyes (T)", "(R U R' U') (R' F R2) (U' R' U') (R U R' F')")]

"""貼紙層級的三階方塊模擬。x 向右、y 向上、z 向前。黃上、藍前、紅右。"""
import itertools

FACES = {"U": (0, 1, 0), "D": (0, -1, 0), "F": (0, 0, 1),
         "B": (0, 0, -1), "R": (1, 0, 0), "L": (-1, 0, 0)}
NAME = {v: k for k, v in FACES.items()}

ROT = {"x": lambda v: (v[0], v[2], -v[1]),   # 跟 R 同向
       "y": lambda v: (-v[2], v[1], v[0]),   # 跟 U 同向
       "z": lambda v: (v[1], -v[0], v[2])}   # 跟 F 同向

# 代號: (軸, 哪幾層, 順時針要做幾次 90 度)
MOVES = {
    "R": ("x", (1,), 1), "L": ("x", (-1,), 3), "M": ("x", (0,), 3),
    "U": ("y", (1,), 1), "D": ("y", (-1,), 3), "E": ("y", (0,), 3),
    "F": ("z", (1,), 1), "B": ("z", (-1,), 3), "S": ("z", (0,), 1),
    "r": ("x", (0, 1), 1), "l": ("x", (-1, 0), 3),
    "u": ("y", (0, 1), 1), "d": ("y", (-1, 0), 3),
    "f": ("z", (0, 1), 1), "b": ("z", (-1, 0), 3),
    "x": ("x", (-1, 0, 1), 1), "y": ("y", (-1, 0, 1), 1), "z": ("z", (-1, 0, 1), 1),
}
AX = {"x": 0, "y": 1, "z": 2}


def solved():
    s = {}
    for p in itertools.product((-1, 0, 1), repeat=3):
        for f, n in FACES.items():
            if sum(a * b for a, b in zip(p, n)) == 1:
                s[(p, n)] = (f, p)      # (顏色所屬面, 這塊的家)
    return s


def tokens(alg):
    out = alg.replace("’", "'").replace("(", " ").replace(")", " ").split()
    for t in out:
        if t[0] not in MOVES or t[1:] not in ("", "'", "2", "2'"):
            raise ValueError(f"看不懂的代號 {t!r}：{alg}")
    return out


def turn(s, t):
    axis, layers, n = MOVES[t[0]]
    k = n * (2 if "2" in t else 1) * (3 if t.endswith("'") else 1) % 4
    rot, a = ROT[axis], AX[axis]
    for _ in range(k):
        s = {((rot(p), rot(n_)) if p[a] in layers else (p, n_)): v
             for (p, n_), v in s.items()}
    return s


def run(s, alg):
    for t in tokens(alg) if isinstance(alg, str) else alg:
        s = turn(s, t)
    return s


def inverse(alg):
    out = []
    for t in reversed(tokens(alg)):
        out.append(t[0] + ("2" if "2" in t else "" if t.endswith("'") else "'"))
    return out


def recolor(s):
    """整顆轉過的話，把拿法轉回「黃上藍前」：依中心塊重新對應顏色與家的位置。"""
    m = {v[0]: NAME[n] for (p, n), v in s.items() if p == n}
    ax = {FACES[a]: FACES[b] for a, b in m.items()}

    def home(h):
        r = [0, 0, 0]
        for i in range(3):
            if h[i]:
                e = [0, 0, 0]
                e[i] = h[i]
                for j, q in enumerate(ax[tuple(e)]):
                    r[j] += q
        return tuple(r)
    return {k: (m[c], home(h)) for k, (c, h) in s.items()}


def case(alg):
    """這條公式要解的情況：在完成的方塊上把公式倒著做。"""
    return recolor(run(solved(), inverse(alg)))


def moved(s):
    base = solved()
    return {k[0] for k in s if s[k] != base[k]}


def u_turns(s):
    return [run(s, ["U"] * k) for k in range(4)]

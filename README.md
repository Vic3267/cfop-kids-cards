# CFOP Kids Cards 魔術方塊公式卡

Printable CFOP cards and worksheets for kids (about grade 3). English on the front, Chinese on the back.

給小學三年級左右小朋友的 CFOP 教材：A4 講義，加上可以裁切、打洞、串鐵環的雙面公式卡。正面英文，背面中文口訣。

![Cards preview 卡片預覽](preview.png)

## Files 檔案

| Stage 階段 | Cards 公式卡 | Worksheet 講義 |
|:--|:--|:--|
| 1. Two-look OLL and PLL 兩段式 | [40 cards, 4 sheets 張紙](第一階段_公式卡40張.pdf) | [PDF](第一階段_講義_兩段式OLL與PLL.pdf) |
| 2. Full CFOP 完整版 | [140 cards, 14 sheets 張紙](第二階段_公式卡140張.pdf) | [PDF](第二階段_講義_完整CFOP.pdf) |

Start with stage 1. 先學第一階段就好。

## How to print 怎麼印

1. A4 paper, **actual size (100%)**, two-sided, **flip on long edge**. A4、實際大小 100%、雙面、長邊翻頁。
2. Print pages 1–2 first. Hold the sheet up to the light: the small crosses in the four corners should line up. 先印第 1–2 頁，對著光看，四個角落的小十字要疊在一起。
3. Cut along the dashed lines on the front. 沿正面的虛線裁切。
4. Punch the circle at the top left of the front, then add a ring. 在正面左上角的圓圈打洞，串上鐵環。

Each card is 95 × 54 mm. 每張卡 95 × 54 mm。

## Chinese move words 中文口訣

| Move 代號 | 中文 | Move 代號 | 中文 |
|:--|:--|:--|:--|
| `R` / `R'` | 上／下 | `U` / `U'` | 左／右 |
| `L'` / `L` | 上／下（有底線＝左手） | `F` / `F'` | 順／逆 |
| `M` / `M'` | 推／拉（公式裡 `M'` 唸「中」、`M2` 唸「中中」） | `D'` / `D` | 底推／底拉 |

`*` means two layers together. 有 `*` 就是兩層一起轉。

## Build 自己產檔

Python 3 and Microsoft Edge on Windows. No extra packages. 需要 Windows、Python 3 和 Edge，不用另外裝套件。

```
python build.py
```

Every algorithm is checked on a simulated cube before the PDFs are written. 產檔前會先用程式模擬方塊，驗算每一條公式。

## Credits 出處

A summary of the CFOP method.

CFOP 的整理。

Algorithms were checked against these public sites. 公式用這些公開網站核對過：

- J Perm: [OLL](https://jperm.net/algs/oll), [PLL](https://jperm.net/algs/pll), [F2L](https://jperm.net/algs/f2l)
- SpeedCubeDB: [F2L](https://speedcubedb.com/a/3x3/F2L)

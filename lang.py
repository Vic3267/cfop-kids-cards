"""其他語言版（各＋英文）：把繁中＋英文版 HTML 裡的每一段中文換成譯文，英文、公式、圖都不動。
用法：python lang.py [語言代碼或檔名關鍵字]。查不到譯文就停止，不會漏翻。"""
import ctypes
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import a3
import build as b
from lang2 import TEXT2

LANGS = {"zh-Hans": "簡中", "ja": "日文", "vi": "越南文", "ms": "馬來文", "th": "泰文", "fr": "法文", "de": "德文"}
FONT = {"zh-Hans": "'Microsoft YaHei'", "ja": "'Yu Gothic'", "th": "'Leelawadee UI'"}
COLS = ["ja", "vi", "ms", "th", "fr", "de"]

# 口訣：一個動作一個字。中文 | 日 | 越 | 馬來 | 泰 | 法 | 德
WORDS = """
上 | 上 | lên | naik | ขึ้น | haut | hoch
下 | 下 | xuống | turun | ลง | bas | runter
左 | 左 | trái | kiri | ซ้าย | gauche | links
右 | 右 | phải | kanan | ขวา | droite | rechts
順 | じゅん | xuôi | jam | ตามเข็ม | horaire | Uhr
逆 | ぎゃく | ngược | lawan | ทวนเข็ม | inverse | gegen
推 | おす | đẩy | tolak | ดัน | pousse | drück
拉 | ひく | kéo | tarik | ดึง | tire | zieh
底拉 | そこ右 | đáy phải | bawah kanan | ล่างขวา | fond droite | unten rechts
底推 | そこ左 | đáy trái | bawah kiri | ล่างซ้าย | fond gauche | unten links
"""

TEXT = """
前面 | まえ | trước | depan | ด้านหน้า | devant | vorne
先做黃色十字 → 頂面全黃 → 換角塊 → 換邊塊 | 黄色の 十字 → 上を ぜんぶ 黄色 → かど → へり | Chữ thập vàng → mặt trên vàng hết → đổi góc → đổi cạnh | Palang kuning → atas semua kuning → tukar bucu → tukar tepi | กากบาทเหลือง → ด้านบนเหลืองหมด → สลับมุม → สลับขอบ | Croix jaune → dessus tout jaune → coins → arêtes | Gelbes Kreuz → oben alles gelb → Ecken → Kanten
圖的下面＝前面 | えの 下 ＝ まえ | Phía dưới hình = mặt trước | Bawah gambar = depan | ด้านล่างของรูป = ด้านหน้า | Bas de l’image = devant | Unten im Bild = vorne
直線型 | まっすぐ | Đường thẳng | Garisan | เส้นตรง | Ligne | Linie
直角型 | Lの かたち | Chữ L | Bentuk L | รูปตัว L | Forme en L | L-Form
單點 | 点 ひとつ | Một chấm | Satu titik | จุดเดียว | Point | Punkt
右燈魚 | 右の さかな | Cá phải | Ikan kanan | ปลาขวา | Poisson droit | Rechter Fisch
左燈魚 | 左の さかな | Cá trái | Ikan kiri | ปลาซ้าย | Poisson gauche | Linker Fisch
雙燈魚 | ライト 2つ | Hai đèn | Dua lampu | ไฟคู่ | Deux phares | Zwei Lichter
兩根串串 | ぼう 2本 | Hai thanh | Dua batang | แท่งคู่ | Deux barres | Zwei Balken
串串＋眼睛 | ぼう＋目 | Thanh + mắt | Batang + mata | แท่ง + ตา | Barre + yeux | Balken + Augen
T字坦克 | せんしゃ | Xe tăng | Kereta kebal | รถถัง | Char | Panzer
領結型 | ちょうネクタイ | Cái nơ | Reben | โบว์ | Nœud papillon | Fliege
一對眼睛 | 目が 1くみ | Một cặp mắt | Sepasang mata | มีตา 1 คู่ | Une paire d’yeux | Ein Augenpaar
沒有眼睛 | 目が ない | Không có mắt | Tiada mata | ไม่มีตา | Pas d’yeux | Keine Augen
往左 | 左へ | Sang trái | Ke kiri | ไปทางซ้าย | à gauche | nach links
往右 | 右へ | Sang phải | Ke kanan | ไปทางขวา | à droite | nach rechts
對面互換 | むかいと こうかん | Đổi đối diện | Bertentangan | สลับฝั่งตรงข้าม | en face | Gegenüber
鄰居互換 | となりと こうかん | Đổi bên cạnh | Tukar jiran | สลับข้างกัน | voisins | Nachbarn
十字、前兩層、另一種轉法 | 十字、2だん目まで、べつの まわしかた | Chữ thập, hai tầng đầu, cách xoay khác | Palang, dua lapisan, cara lain | กากบาท สองชั้นแรก และวิธีหมุนอีกแบบ | Croix, deux étages, autre méthode | Kreuz, zwei Ebenen, anderer Weg
有 b＝另一種轉法，先照圖擺好 | b ＝ べつの まわしかた。さきに えと おなじ むきに おく | b = cách khác. Đặt khối giống hình trước | b = cara lain. Susun ikut gambar dahulu | b = อีกวิธีหนึ่ง วางให้เหมือนรูปก่อน | b = autre méthode. Place d’abord le cube comme l’image | b = anderer Weg. Halte den Würfel erst wie im Bild
手順一 | 右手 1 | Tay phải 1 | Tangan kanan 1 | มือขวา 1 | Main droite 1 | Rechte Hand 1
手順二 | 右手 2 | Tay phải 2 | Tangan kanan 2 | มือขวา 2 | Main droite 2 | Rechte Hand 2
白色朝上 | 白が 上 | Trắng ở trên | Putih di atas | สีขาวอยู่บน | Blanc en haut | Weiß oben
白色朝前 | 白が まえ | Trắng ở trước | Putih di depan | สีขาวอยู่หน้า | Blanc devant | Weiß vorne
在右邊夾層 | まん中の 右 | Giữa, phải | Tengah, kanan | ชั้นกลาง ขวา | Milieu, droite | Mitte, rechts
在左邊夾層 | まん中の 左 | Giữa, trái | Tengah, kiri | ชั้นกลาง ซ้าย | Milieu, gauche | Mitte, links
右手 Pair | 右手 ペア | Cặp tay phải | Pasangan kanan | คู่ มือขวา | Paire, main droite | Paar, rechte Hand
左手 Pair | 左手 ペア | Cặp tay trái | Pasangan kiri | คู่ มือซ้าย | Paire, main gauche | Paar, linke Hand
右手 分離 | 右手 はなれている | Tách rời, tay phải | Terpisah, kanan | แยกกัน มือขวา | Séparés, droite | Getrennt, rechts
左手 分離 | 左手 はなれている | Tách rời, tay trái | Terpisah, kiri | แยกกัน มือซ้าย | Séparés, gauche | Getrennt, links
拿出來 | とり出す | Lấy ra | Keluarkan | เอาออกมา | Sortir | Herausholen
分開 | はなす | Tách ra | Pisahkan | แยกออก | Séparer | Trennen
認識魔術方塊：先看懂方塊和字母 | キューブと もじを おぼえよう | Làm quen với khối và chữ cái | Kenali kiub dan huruf | รู้จักรูบิกและตัวอักษร | Découvre le cube et les lettres | Lerne den Würfel und die Buchstaben kennen
三種方塊 | 3しゅるいの ブロック | 3 loại mảnh | 3 jenis kepingan | ชิ้นส่วน 3 แบบ | 3 sortes de pièces | 3 Arten von Steinen
中心：1 個顏色，不會跑掉 | まん中：1色。うごかない | Tâm: 1 màu, không chạy đi | Tengah: 1 warna, tidak berpindah | ชิ้นกลาง: 1 สี ไม่ย้ายที่ | Centre : 1 couleur, il ne bouge pas | Mitte: 1 Farbe, bleibt am Platz
邊塊：2 個顏色 | へり：2色 | Cạnh: 2 màu | Tepi: 2 warna | ชิ้นขอบ: 2 สี | Arête : 2 couleurs | Kante: 2 Farben
角塊：3 個顏色 | かど：3色 | Góc: 3 màu | Bucu: 3 warna | ชิ้นมุม: 3 สี | Coin : 3 couleurs | Ecke: 3 Farben
字母是什麼意思？ | もじの いみは？ | Chữ cái nghĩa là gì? | Apakah maksud huruf ini? | ตัวอักษรหมายถึงอะไร | Que veulent dire les lettres ? | Was bedeuten die Buchstaben?
右邊 | 右 | bên phải | kanan | ด้านขวา | droite | rechts
左邊 | 左 | bên trái | kiri | ด้านซ้าย | gauche | links
上面 | 上 | bên trên | atas | ด้านบน | dessus | oben
中間 | まん中 | ở giữa | tengah | ตรงกลาง | milieu | Mitte
字母怎麼讀？ | もじの よみかた | Đọc chữ cái thế nào? | Cara membaca huruf | อ่านตัวอักษรอย่างไร | Comment lire les lettres ? | Wie liest man die Buchstaben?
大寫：看著那一面，跟時鐘一樣轉一下。 | 大文字：その めんを 見て、とけいと おなじ むきに 1かい まわす。 | Chữ hoa: nhìn vào mặt đó, xoay một lần theo chiều kim đồng hồ. | Huruf besar: lihat muka itu, pusing sekali ikut arah jam. | ตัวใหญ่: มองที่ด้านนั้น แล้วหมุนตามเข็มนาฬิกา 1 ครั้ง | Majuscule : regarde cette face et tourne-la une fois comme une horloge. | Großer Buchstabe: Schau auf die Seite und dreh sie einmal wie eine Uhr.
有一撇：倒過來轉。 | ’ が ついたら：はんたいに まわす。 | Có dấu ’: xoay ngược lại. | Ada tanda ’: pusing arah sebaliknya. | มีขีด ’: หมุนกลับทาง | Avec ’ : tourne dans l’autre sens. | Mit Strich ’: andersherum drehen.
有 2：轉兩次。 | 2 が ついたら：2かい まわす。 | Có số 2: xoay hai lần. | Ada 2: pusing dua kali. | มีเลข 2: หมุน 2 ครั้ง | Avec 2 : tourne deux fois. | Mit 2: zweimal drehen.
小寫：兩層一起轉，中文會加 *。 | 小文字：2だん いっしょに まわす。* を つけるよ。 | Chữ thường: xoay hai tầng cùng lúc, có thêm dấu *. | Huruf kecil: pusing dua lapisan bersama, ada tanda *. | ตัวเล็ก: หมุน 2 ชั้นพร้อมกัน มีเครื่องหมาย * | Minuscule : tourne deux étages ensemble, on ajoute *. | Kleiner Buchstabe: zwei Ebenen zusammen drehen, mit *.
轉動代號：先認識這些字母，再開始學公式 | まわしかた：さきに この もじを おぼえよう | Ký hiệu xoay: học các chữ này trước, rồi học công thức | Simbol pusingan: kenali huruf ini dahulu, kemudian belajar formula | สัญลักษณ์การหมุน: รู้จักตัวอักษรเหล่านี้ก่อน แล้วค่อยเรียนสูตร | Les mouvements : apprends d’abord ces lettres, puis les formules | Drehzeichen: Lerne zuerst diese Buchstaben, dann die Formeln
一個字母轉一次；有 &#39; 就反方向轉；有 2 就轉兩次（左左和右右一樣）。 | もじ 1つで 1かい まわす。&#39; は はんたい。2 は 2かい（左左と 右右は おなじ）。 | Mỗi chữ xoay một lần; có &#39; thì xoay ngược lại; có 2 thì xoay hai lần (trái ×2 và phải ×2 giống nhau). | Satu huruf, satu pusingan; &#39; = arah sebaliknya; 2 = dua kali (kiri ×2 sama dengan kanan ×2). | 1 ตัวอักษร หมุน 1 ครั้ง; &#39; คือหมุนกลับทาง; 2 คือหมุน 2 ครั้ง (ซ้าย ×2 กับ ขวา ×2 เหมือนกัน) | Une lettre = un tour ; &#39; = l’autre sens ; 2 = deux fois (gauche ×2 et droite ×2, c’est pareil). | Ein Buchstabe = eine Drehung; &#39; = andersherum; 2 = zweimal (links ×2 und rechts ×2 ist gleich).
右邊往上 | 右を 上へ | Bên phải lên | Kanan ke atas | ด้านขวาขึ้น | Droite vers le haut | Rechts hoch
右邊往下 | 右を 下へ | Bên phải xuống | Kanan ke bawah | ด้านขวาลง | Droite vers le bas | Rechts runter
右邊往上兩次 | 右を 上へ 2かい | Bên phải lên 2 lần | Kanan ke atas 2 kali | ด้านขวาขึ้น 2 ครั้ง | Droite en haut, 2 fois | Rechts hoch, 2-mal
頂層往左 | 上の だんを 左へ | Tầng trên sang trái | Atas ke kiri | ชั้นบนไปซ้าย | Dessus à gauche | Oben nach links
頂層往右 | 上の だんを 右へ | Tầng trên sang phải | Atas ke kanan | ชั้นบนไปขวา | Dessus à droite | Oben nach rechts
頂層往左兩次 | 上の だんを 左へ 2かい | Tầng trên sang trái 2 lần | Atas ke kiri 2 kali | ชั้นบนไปซ้าย 2 ครั้ง | Dessus à gauche, 2 fois | Oben nach links, 2-mal
前面順時針 | とけいまわり | Theo kim đồng hồ | Ikut arah jam | ตามเข็มนาฬิกา | Sens horaire | Wie die Uhr
前面逆時針 | はんたいまわり | Ngược kim đồng hồ | Lawan arah jam | ทวนเข็มนาฬิกา | Sens inverse | Gegen die Uhr
轉動代號：左手、兩層、中間 | まわしかた：左手、2だん、まん中 | Ký hiệu xoay: tay trái, hai tầng, tầng giữa | Simbol pusingan: tangan kiri, dua lapisan, tengah | สัญลักษณ์การหมุน: มือซ้าย สองชั้น ชั้นกลาง | Les mouvements : main gauche, deux étages, milieu | Drehzeichen: linke Hand, zwei Ebenen, Mitte
左邊往上 | 左を 上へ | Bên trái lên | Kiri ke atas | ด้านซ้ายขึ้น | Gauche vers le haut | Links hoch
左邊往下 | 左を 下へ | Bên trái xuống | Kiri ke bawah | ด้านซ้ายลง | Gauche vers le bas | Links runter
右邊兩層往上 | 右の 2だんを 上へ | Hai tầng phải lên | Dua lapisan kanan ke atas | สองชั้นขวาขึ้น | 2 étages à droite, haut | Rechts 2 Ebenen hoch
右邊兩層往下 | 右の 2だんを 下へ | Hai tầng phải xuống | Dua lapisan kanan ke bawah | สองชั้นขวาลง | 2 étages à droite, bas | Rechts 2 Ebenen runter
中間往下 | まん中を 下へ | Ở giữa xuống | Tengah ke bawah | ตรงกลางลง | Milieu vers le bas | Mitte runter
中間往上 | まん中を 上へ | Ở giữa lên | Tengah ke atas | ตรงกลางขึ้น | Milieu vers le haut | Mitte hoch
中間往下兩次 | まん中を 下へ 2かい | Ở giữa xuống 2 lần | Tengah ke bawah 2 kali | ตรงกลางลง 2 ครั้ง | Milieu en bas, 2 fois | Mitte runter, 2-mal
這樣轉 | こう まわす | xoay thế này | pusing begini | หมุนแบบนี้ | tourne | so drehen
轉完 | あと | xoay xong | selepas | หมุนเสร็จ | après | danach
推＝中間往下，拉＝中間往上。<br>公式裡都唸「中」：<br>拉＝中；推推、拉拉＝中中。 | おす ＝ まん中を 下へ。<br>ひく ＝ まん中を 上へ。<br>おす×2 と ひく×2 は おなじ。 | Đẩy = ở giữa xuống.<br>Kéo = ở giữa lên.<br>Đẩy ×2 và kéo ×2 giống nhau. | Tolak = tengah ke bawah.<br>Tarik = tengah ke atas.<br>Tolak ×2 sama dengan tarik ×2. | ดัน = ตรงกลางลง<br>ดึง = ตรงกลางขึ้น<br>ดัน ×2 กับ ดึง ×2 เหมือนกัน | Pousse = milieu vers le bas.<br>Tire = milieu vers le haut.<br>Pousse ×2 et tire ×2, c’est pareil. | Drück = Mitte runter.<br>Zieh = Mitte hoch.<br>Drück ×2 und zieh ×2 ist gleich.
試試看：拿一顆解好的方塊，做「上左下右」六次，會變成什麼樣子？ | やってみよう：そろった キューブで「上 左 下 右」を 6かい。どうなるかな？ | Thử nhé: lấy khối đã giải xong, làm “lên trái xuống phải” 6 lần. Điều gì xảy ra? | Cuba: ambil kiub yang sudah siap, buat “naik kiri turun kanan” 6 kali. Apa yang berlaku? | ลองดู: ใช้รูบิกที่แก้เสร็จแล้ว ทำ “ขึ้น ซ้าย ลง ขวา” 6 ครั้ง จะเกิดอะไรขึ้น | Essaie : prends un cube résolu et fais « haut gauche bas droite » 6 fois. Que se passe-t-il ? | Probier es: Nimm einen gelösten Würfel und mach 6-mal „hoch links runter rechts“. Was passiert?
有<u>底線</u>＝用左手；有 * ＝兩層一起轉。 | <u>下線</u> ＝ 左手。* ＝ 2だん いっしょに まわす。 | <u>Gạch chân</u> = tay trái; * = xoay hai tầng cùng lúc. | <u>Garis bawah</u> = tangan kiri; * = dua lapisan bersama. | <u>ขีดเส้นใต้</u> = มือซ้าย; * = หมุน 2 ชั้นพร้อมกัน | <u>Souligné</u> = main gauche ; * = deux étages ensemble. | <u>Unterstrichen</u> = linke Hand; * = zwei Ebenen zusammen.
怎麼看圖、現在要用哪一張卡 | えの 見かたと、つかう カード | Cách xem hình và chọn thẻ | Cara melihat gambar dan memilih kad | วิธีดูรูป และเลือกการ์ดที่ต้องใช้ | Comment lire l’image et choisir la carte | Bilder lesen und die richtige Karte finden
怎麼看圖 | えの 見かた | Cách xem hình | Cara melihat gambar | วิธีดูรูป | Lire l’image | So liest du das Bild
黃色朝上，從上面往下看。 | 黄色を 上に して、上から 見る。 | Màu vàng ở trên, nhìn từ trên xuống. | Kuning di atas, lihat dari atas. | สีเหลืองอยู่บน มองจากด้านบนลงมา | Le jaune en haut, regarde d’en haut. | Gelb ist oben. Schau von oben darauf.
靠近自己的那一邊，就是圖的「前面」。 | じぶんに ちかい ほうが「まえ」。 | Phía gần em là “mặt trước” trong hình. | Sisi yang dekat dengan kamu ialah “depan”. | ด้านที่อยู่ใกล้ตัวเราคือ “ด้านหน้า” | Le côté près de toi, c’est « devant ». | Die Seite nah bei dir ist „vorne“.
轉頂層，轉到和圖一樣，再開始做公式。 | 上の だんを まわして、えと おなじに なったら はじめる。 | Xoay tầng trên cho giống hình, rồi bắt đầu làm công thức. | Pusing lapisan atas sampai sama dengan gambar, kemudian mula. | หมุนชั้นบนจนเหมือนรูป แล้วเริ่มทำสูตร | Tourne le dessus jusqu’à avoir la même image, puis commence. | Dreh oben, bis es wie im Bild aussieht. Dann geht es los.
灰色先不用管；箭頭是方塊要去的地方。 | はいいろは 見なくて いい。やじるしは ブロックが いく ところ。 | Màu xám thì bỏ qua; mũi tên chỉ chỗ mảnh sẽ đến. | Abaikan warna kelabu; anak panah tunjuk ke mana kepingan pergi. | สีเทาไม่ต้องสนใจ ลูกศรบอกว่าชิ้นส่วนจะไปที่ไหน | Oublie le gris ; la flèche montre où va la pièce. | Grau ist egal; der Pfeil zeigt, wohin der Stein geht.
我現在要用哪一張卡？照 1 → 4 的順序看 | どの カードを つかう？ 1 → 4 の じゅんに 見よう | Em cần thẻ nào? Xem theo thứ tự 1 → 4 | Kad mana? Lihat ikut urutan 1 → 4 | ใช้การ์ดใบไหน ดูตามลำดับ 1 → 4 | Quelle carte ? Regarde dans l’ordre 1 → 4 | Welche Karte? Schau der Reihe nach 1 → 4
頂面還沒有黃色十字 | 上に 黄色の 十字が まだ ない | Mặt trên chưa có chữ thập vàng | Belum ada palang kuning di atas | ด้านบนยังไม่มีกากบาทเหลือง | Pas encore de croix jaune | Oben ist noch kein gelbes Kreuz
有十字，還沒全黃 | 十字は ある。ぜんぶ 黄色では ない | Có chữ thập, chưa vàng hết | Ada palang, belum semua kuning | มีกากบาท แต่ยังไม่เหลืองหมด | Il y a la croix, mais pas tout jaune | Kreuz ist da, aber nicht alles gelb
全黃了，有的面沒有眼睛 | ぜんぶ 黄色。目が ない めんが ある | Vàng hết rồi, có mặt chưa có mắt | Semua kuning, ada sisi tiada mata | เหลืองหมดแล้ว แต่บางด้านไม่มีตา | Tout jaune, mais des côtés sans yeux | Alles gelb, aber manche Seiten ohne Augen
四面都有眼睛，邊塊還沒好 | 4つの めんに 目が ある。へりは まだ | Cả 4 mặt có mắt, cạnh chưa đúng | 4 sisi ada mata, tepi belum siap | มีตาทั้ง 4 ด้าน แต่ขอบยังไม่ถูก | Des yeux sur les 4 côtés, arêtes pas finies | Augen auf allen 4 Seiten, Kanten noch falsch
先學一張新的，再把學過的複習一次，比一次學很多張更快記住。 | あたらしい カードは 1まいずつ。おぼえた カードも もう いちど やろう。 | Học một thẻ mới, rồi ôn lại thẻ cũ. Như vậy sẽ nhớ nhanh hơn. | Belajar satu kad baharu, kemudian ulang kad lama. Lebih cepat ingat! | เรียนการ์ดใหม่ 1 ใบ แล้วทบทวนใบเก่า จะจำได้เร็วกว่า | Apprends une nouvelle carte, puis révise les anciennes : tu retiens plus vite. | Lerne eine neue Karte und übe dann die alten. So merkst du es dir schneller.
兩段式 OLL 之一・翻邊塊：頂面先做出黃色十字 | OLL その1：上に 黄色の 十字を つくる | OLL phần 1, lật cạnh: làm chữ thập vàng ở mặt trên | OLL bahagian 1, balikkan tepi: buat palang kuning di atas | OLL ส่วนที่ 1 พลิกขอบ: ทำกากบาทเหลืองด้านบน | OLL partie 1, les arêtes : fais la croix jaune | OLL Teil 1, Kanten: Mach oben ein gelbes Kreuz
看頂面，只看邊塊，像哪一張圖？已經是十字就跳到下一頁。 | 上の へりだけ 見よう。どの えと おなじ？ もう 十字なら つぎの ページへ。 | Nhìn mặt trên, chỉ nhìn cạnh. Giống hình nào? Nếu đã có chữ thập, sang trang sau. | Lihat atas, tepi sahaja. Sama dengan gambar mana? Jika sudah ada palang, pergi ke halaman seterusnya. | ดูด้านบน ดูแค่ขอบ เหมือนรูปไหน ถ้ามีกากบาทแล้ว ไปหน้าถัดไป | Regarde seulement les arêtes du dessus. Quelle image ? Si tu as déjà la croix, va à la page suivante. | Schau oben nur auf die Kanten. Welches Bild passt? Ist das Kreuz schon da, geh zur nächsten Seite.
翻邊塊 | へり | Lật cạnh | Balikkan tepi | พลิกขอบ | Arêtes | Kanten
黃線橫著放 | 黄色の 線を よこに | Đặt vạch vàng nằm ngang | Garisan kuning melintang | วางเส้นเหลืองแนวนอน | Ligne jaune à l’horizontale | Gelbe Linie quer halten
黃色在後面和左邊 | 黄色は うしろと 左 | Vàng ở sau và bên trái | Kuning di belakang dan kiri | สีเหลืองอยู่ด้านหลังและซ้าย | Jaune derrière et à gauche | Gelb hinten und links
直線型＋直角型 | まっすぐ ＋ Lの かたち | Đường thẳng + chữ L | Garisan + bentuk L | เส้นตรง + รูปตัว L | Ligne + forme en L | Linie + L-Form
O3 就是 O1 接著做 O2，學兩個送一個。 | O3 は O1 の あとに O2。2つ おぼえると 3つ できる！ | O3 là O1 rồi đến O2. Học hai, được thêm một! | O3 ialah O1 kemudian O2. Belajar dua, dapat satu percuma! | O3 คือ O1 แล้วต่อด้วย O2 เรียน 2 แถม 1 | O3, c’est O1 puis O2. Deux apprises, une gratuite ! | O3 ist O1 und dann O2. Lerne zwei, eins gibt es gratis!
兩段式 OLL 之二・翻角塊：頂面變成全黃 | OLL その2：上を ぜんぶ 黄色に する | OLL phần 2, lật góc: mặt trên vàng hết | OLL bahagian 2, balikkan bucu: atas semua kuning | OLL ส่วนที่ 2 พลิกมุม: ทำด้านบนให้เหลืองหมด | OLL partie 2, les coins : le dessus tout jaune | OLL Teil 2, Ecken: Oben wird alles gelb
小魚類 | さかな | Nhóm cá | Kumpulan ikan | กลุ่มปลา | Poissons | Fische
魚頭在左下，前面的黃燈在右邊 | あたまは 左下、まえの 黄色は 右 | Đầu cá ở dưới bên trái, đèn vàng phía trước ở bên phải | Kepala ikan di kiri bawah, lampu kuning depan di kanan | หัวปลาอยู่ซ้ายล่าง ไฟเหลืองด้านหน้าอยู่ขวา | Tête en bas à gauche, jaune de devant à droite | Fischkopf unten links, gelbes Licht vorne rechts
用左手做，和右燈魚左右相反 | 左手で。右の さかなと 左右 はんたい | Dùng tay trái, ngược với cá phải | Guna tangan kiri, terbalik daripada ikan kanan | ใช้มือซ้าย กลับด้านกับปลาขวา | Main gauche : miroir du poisson droit | Linke Hand: Spiegelbild vom rechten Fisch
黃燈在後面；後半是右燈魚 | 黄色の ライトは うしろ。はんぶんから 右の さかな | Đèn vàng ở phía sau; nửa sau là cá phải | Lampu kuning di belakang; separuh akhir ialah ikan kanan | ไฟเหลืองอยู่ด้านหลัง ครึ่งหลังคือปลาขวา | Phares jaunes derrière ; la fin = poisson droit | Gelbe Lichter hinten; zweite Hälfte = rechter Fisch
十字類 | 十字 | Nhóm chữ thập | Kumpulan palang | กลุ่มกากบาท | Croix | Kreuze
右燈魚做兩次（O4） | 右の さかなを 2かい（O4） | Làm cá phải hai lần (O4) | Buat ikan kanan dua kali (O4) | ทำปลาขวา 2 ครั้ง (O4) | Poisson droit deux fois (O4) | Rechter Fisch zweimal (O4)
兩個黃燈在左邊 | 黄色の ライト 2つは 左 | Hai đèn vàng ở bên trái | Dua lampu kuning di kiri | ไฟเหลือง 2 ดวงอยู่ซ้าย | Deux phares jaunes à gauche | Zwei gelbe Lichter links
手順槌子類 | 右手＋ハンマー | Tay phải + búa | Tangan kanan + tukul | มือขวา + ค้อน | Main droite + marteau | Rechte Hand + Hammer
黃色角在右邊，前後各一個黃 | 黄色の かどは 右。まえと うしろにも 黄色 | Góc vàng ở bên phải; trước và sau mỗi bên một ô vàng | Bucu kuning di kanan; depan dan belakang ada satu kuning | มุมเหลืองอยู่ขวา ด้านหน้าและหลังมีเหลืองด้านละ 1 | Coins jaunes à droite ; un jaune devant, un derrière | Gelbe Ecken rechts; vorne und hinten je ein Gelb
黃色角在左後和右前 | 黄色の かどは 左うしろと 右まえ | Góc vàng ở sau trái và trước phải | Bucu kuning di kiri belakang dan kanan depan | มุมเหลืองอยู่ซ้ายหลังและขวาหน้า | Coins jaunes : arrière gauche et avant droite | Gelbe Ecken hinten links und vorne rechts
先學右燈魚、左燈魚；雙燈魚和兩根串串都是用小魚組成的。 | さきに 右の さかなと 左の さかな。「ライト 2つ」と「ぼう 2本」は さかなで できている。 | Học cá phải và cá trái trước. “Hai đèn” và “hai thanh” đều ghép từ cá. | Belajar ikan kanan dan ikan kiri dahulu. “Dua lampu” dan “dua batang” dibuat daripada ikan. | เรียนปลาขวากับปลาซ้ายก่อน “ไฟคู่” กับ “แท่งคู่” ทำจากปลา | Commence par les deux poissons. « Deux phares » et « deux barres » sont faits de poissons. | Lerne zuerst die zwei Fische. „Zwei Lichter“ und „Zwei Balken“ bestehen aus Fischen.
兩段式 PLL：先換角塊，再換邊塊 | PLL：さきに かど、つぎに へり | PLL hai bước: đổi góc trước, rồi đổi cạnh | PLL dua langkah: tukar bucu dahulu, kemudian tepi | PLL สองขั้น: สลับมุมก่อน แล้วสลับขอบ | PLL en deux étapes : les coins, puis les arêtes | PLL in zwei Schritten: erst Ecken, dann Kanten
先換角塊：找同色的「眼睛」。四面都有就做 Part B。 | さきに かど：おなじ 色の「目」を さがす。4つの めんに あれば Part B へ。 | Đổi góc trước: tìm “mắt” cùng màu. Có đủ 4 mặt thì làm Part B. | Bucu dahulu: cari “mata” sama warna. Jika ada di 4 sisi, buat Part B. | มุมก่อน: หา “ตา” สีเดียวกัน ถ้ามีครบ 4 ด้าน ทำ Part B | Les coins : cherche les « yeux » de même couleur. S’il y en a sur les 4 côtés : Part B. | Erst Ecken: Such „Augen“ in gleicher Farbe. Auf allen 4 Seiten? Dann Part B.
換角塊 | かど | Đổi góc | Tukar bucu | สลับมุม | Coins | Ecken tauschen
同色的兩隻眼睛放左邊 | おなじ 色の 目を 左に | Đặt hai mắt cùng màu ở bên trái | Dua mata sama warna di kiri | วางตาสีเดียวกันไว้ด้านซ้าย | Les deux yeux pareils à gauche | Die gleichen Augen nach links
四面都找不到同色眼睛 | どの めんにも おなじ 色の 目が ない | Không mặt nào có mắt cùng màu | Tiada mata sama warna di mana-mana sisi | ไม่มีตาสีเดียวกันเลยทั้ง 4 ด้าน | Aucun côté n’a deux yeux pareils | Keine Seite hat gleiche Augen
再換邊塊 | つぎに へり | Rồi đổi cạnh | Kemudian tukar tepi | แล้วสลับขอบ | Puis les arêtes | Dann die Kanten
換三邊 | へり 3つ | Đổi 3 cạnh | Tukar 3 tepi | สลับ 3 ขอบ | 3 arêtes | 3 Kanten
整排同色的放後面 | 1れつ そろった めんを うしろに | Đặt hàng cùng màu ở phía sau | Baris sama warna di belakang | วางแถวสีเดียวกันไว้ด้านหลัง | La rangée d’une seule couleur derrière | Die fertige Reihe nach hinten
換四邊 | へり 4つ | Đổi 4 cạnh | Tukar 4 tepi | สลับ 4 ขอบ | 4 arêtes | 4 Kanten
邊塊是對面的顏色 | へりは むかいの 色 | Cạnh có màu của mặt đối diện | Tepi ada warna sisi bertentangan | ขอบเป็นสีของฝั่งตรงข้าม | Les arêtes ont la couleur d’en face | Kanten haben die Farbe von gegenüber
前面中間和左邊眼睛同色 | まえの まん中と 左の 目が おなじ 色 | Ô giữa phía trước cùng màu với mắt bên trái | Tengah depan sama warna dengan mata kiri | ช่องกลางด้านหน้าสีเดียวกับตาด้านซ้าย | Le milieu devant a la couleur des yeux à gauche | Mitte vorne hat die Farbe der Augen links
最後轉頂層，讓四面顏色對齊，完成！ | さいごに 上の だんを まわして、色を あわせたら できあがり！ | Cuối cùng xoay tầng trên cho khớp màu 4 mặt. Xong rồi! | Akhir sekali, pusing atas sampai 4 sisi sama warna. Siap! | สุดท้าย หมุนชั้นบนให้สีตรงกันทั้ง 4 ด้าน เสร็จแล้ว! | Pour finir, tourne le dessus jusqu’à ce que les 4 côtés soient justes. Bravo ! | Zum Schluss oben drehen, bis alle 4 Seiten passen. Geschafft!
我的練習表：每天練一次就打一個 ✓ | れんしゅう ひょう：まいにち 1かい やったら ✓ | Bảng luyện tập: mỗi ngày tập một lần, đánh một dấu ✓ | Jadual latihan: latih sekali sehari, tandakan ✓ | ตารางฝึกของฉัน: ฝึกวันละครั้ง แล้วใส่ ✓ | Mon tableau : une fois par jour, un ✓ | Mein Übungsplan: jeden Tag einmal üben, dann ✓
轉動代號 | まわしかた | Ký hiệu xoay | Simbol pusingan | สัญลักษณ์การหมุน | Mouvements | Drehzeichen
最快紀錄 | いちばん はやい きろく | Nhanh nhất | Masa terpantas | เร็วที่สุด | mon record | Bestzeit
日期 | ひづけ | Ngày | Tarikh | วันที่ | date | Datum
"""


def table(src):
    out = {}
    for row in src.strip().split("\n"):
        c = [x.strip() for x in row.split(" | ")]
        if len(c) != len(COLS) + 1 or not all(c):
            sys.exit(f"翻譯表欄數不對：{row[:40]}")
        if c[0] in out:
            sys.exit(f"翻譯表重複：{c[0]}")
        out[c[0]] = dict(zip(COLS, c[1:]))
    return out


W, T = table(WORDS), table(TEXT.rstrip() + TEXT2)


def hans(s):
    """繁轉簡用 Windows 內建的對照。"""
    f = ctypes.windll.kernel32.LCMapStringEx
    buf = ctypes.create_unicode_buffer(len(s) * 2 + 2)
    n = f("zh-CN", 0x02000000, s, len(s), buf, len(buf), None, None, 0)
    s = buf[:n].replace("魔术方块", "魔方")
    for a, c in ("著着", "麽么", "麼么", "「“", "」”", "後后"):
        s = s.replace(a, c)
    bad = [c for c in s if "\u4e00" <= c <= "\u9fff" and not c.encode("gb2312", "ignore")]
    if bad:
        sys.exit("簡中還有不是簡體的字：" + "".join(sorted(set(bad))))
    return s


def word(lg, z):
    """口訣。中＝拉、中中＝推推（中文以外直接唸推、拉）。查不到回傳 None。"""
    star, z = ("*" if z.endswith("*") else ""), z.rstrip("*").replace("*", "")
    z = {"中": "拉", "中中": "推推", "底拉拉": "底拉底拉"}.get(z, z)
    if z in W:
        return W[z][lg] + star
    half = z[:len(z) // 2]
    if half in W and half * 2 == z:
        w = W[half][lg]
        return (w + star) * 2 if lg == "ja" and len(w) == 1 else w + ("×2" if lg == "ja" else " ×2") + star   # 上*上*：兩個字都要有星號
    return None


def chant(lg, s):
    """連在一起的口訣（上左下右、上*左下右、左上右下兩次）逐字換。不是口訣回傳 None。"""
    m = re.fullmatch(r"((?:底[推拉]|[上下左右順逆])\*?)+(兩次)?", s)
    if not m:
        return None
    ws = re.findall(r"(?:底[推拉]|[上下左右順逆])\*?", s)
    q = " ".join(W[w.rstrip("*")][lg] + ("*" if w.endswith("*") else "") for w in ws)
    return f"({q}) ×2" if m[2] else q


def look(lg, s):
    """查一段譯文；整句沒有就拆開查，拆出來每一段都要查得到。查不到回傳 None。"""
    if not re.search("[\u4e00-\u9fff]", s):
        return s
    if s in T:
        return re.sub(r"\{([^{}]+)\}", lambda m: chant(lg, m[1]), T[s][lg])
    m = re.fullmatch(r"(.+?)( ?\([^()\u4e00-\u9fff]+\))", s)
    if m and m[1].strip() in T:
        return T[m[1].strip()][lg] + " " + m[2].strip().replace("( ", "(").replace(" )", ")")
    m = re.fullmatch(r"(.+?) ?\( ?([順逆]時針) ?\)", s)
    if m and m[1].strip() in T:
        return T[m[1].strip()][lg]                    # 英文名已寫 clockwise，不重複
    m = re.fullmatch(r"(.+)（(.+?)）", s)              # （F27）（＝P1）（和 O8 一樣）
    if m:
        x, y = look(lg, m[1]), look(lg, m[2].replace("＝", "= "))
        return x and y and f"{x} ({y})"
    m = re.fullmatch(r"(接著做|和) (\S+)( 一樣| 同形狀)?", s)
    if m:
        return T[f"{m[1]} {{}}{m[3] or ''}"][lg].replace("{}", m[2])
    for sep, join in (("<br>", "<br>"), ("　", "　"), (" · ", " · "), (" - ", " – ")):
        if sep in s:
            xs = [look(lg, x) if x else x for x in s.split(sep)]
            return None if None in xs else join.join(xs)
    m = re.fullmatch(r"(.+) (\d)", s)                 # 感情好 1
    if m and m[1] in T:
        return T[m[1]][lg] + " " + m[2]
    for i in range(1, len(s)):                        # 「Front 前面」這類：英文照留
        if s[i - 1] == " " and not re.search("[\u4e00-\u9fff]", s[:i]) and s[i:] in T:
            return s[:i] + ("/ " if len(s[:i]) > 8 else "") + T[s[i:]][lg]      # 整句英文和譯文中間加斜線
    if re.search(r" → |\+", s):
        xs = [look(lg, x) for x in re.split(r" → | ?\+ ?", s)]
        if None in xs:
            return None
        seps = [f" {x.strip()} " for x in re.findall(r" → | ?\+ ?", s)] + [""]
        return "".join(x + y for x, y in zip(xs, seps))
    if chant(lg, s):
        return chant(lg, s)
    if " " in s:
        xs = [look(lg, x) for x in s.split(" ")]
        return None if None in xs else " ".join(xs)
    return None


def tr(lg, s, miss):
    """一段中文（前面可能有英文、後面可能有代號括號）換成譯文。"""
    if lg == "zh-Hans":
        return hans(re.sub(r"\( (.+?) \)", r"(\1)", s))
    t = look(lg, s)
    if t is None:
        miss.append(s)
        return s
    if lg == "fr":                                    # 法文引號、冒號前的空格不可斷行
        t = re.sub(r" (?=[»:;?!])|(?<=«) ", "\u00a0", t)
    return t.replace("(= ", "(=\u00a0")


def translate(lg, page):
    miss, out, in_svg = [], [], False
    if lg != "zh-Hans":        # 老師的 M 唸英文字母；外語口訣直接唸「推」，和 M'「拉」成對
        page = re.sub(r'<div class="alg zh">.*?</div>', lambda m: m[0].replace('<i class="cX">M</i>', '<i class="cX">推</i>'), page, flags=re.S)
    for p in re.split(r"(<script.*?</script>|<(?!br>|/?u>)[^>]+>)", page, flags=re.S):
        if p.startswith("<") and not re.match(r"<(br|u)>", p):
            in_svg = p.startswith("<svg") or (in_svg and p != "</svg>")
            out.append(p)
            continue
        if not re.search("[\u4e00-\u9fff]", p):
            out.append(p)
            continue
        s = p.strip()
        tail = "</u>" if s.endswith("</u>") and "<u>" not in s else ""
        core = s[:-4] if tail else s
        w = None if lg == "zh-Hans" else word(lg, core)
        t = w or tr(lg, core, miss)
        lead, trail = p[:len(p) - len(p.lstrip())], p[len(p.rstrip()):]
        out.append(lead + (t if in_svg else f'<span class="w">{t}</span>' if w else f'<span class="tl" lang="{lg}">{t}</span>') + tail + trail)
    if miss:
        sys.exit(f"{lg} 沒翻到：" + "、".join(sorted(set(miss))))
    return "".join(out)


def css(lg):
    f = FONT.get(lg, "'Segoe UI'") + ",'Segoe UI',sans-serif"
    s = f".tl,.zh i,.moves b+b,.mv b+b,svg text{{font-family:{f}!important}}.tl{{font-size:calc(1em*var(--k,1))}}"
    if lg == "zh-Hans":
        return s
    r = {"ja": .86}.get(lg, .78)
    if lg == "ja":                                    # 日文照空格斷行，不把單字拆開
        s += ".tl{word-break:keep-all;overflow-wrap:anywhere}"
    s += "svg{overflow:visible}svg text[y='101.5']{font-size:11px}"      # 圖縮小了，「前面」標籤放大補回來
    return s + (f".box .bd>svg.pic[style]{{width:{29 if lg == 'ja' else 25}mm!important;height:{29 if lg == 'ja' else 25}mm!important}}"
                f".zh i{{font-size:{r}em}}.zh.alg .g{{word-spacing:.12em}}"
                f".moves b+b{{display:block;margin:0!important;font-size:{12 if lg == 'ja' else 10.5}pt!important}}"
                f".mv b+b{{font-size:{15 if lg == 'ja' else 12}pt!important;white-space:normal!important}}"
                f".mv .lt b:has(.w){{font-family:{f}!important;font-size:{17 if lg == 'ja' else 13.5}pt!important;white-space:normal!important}}"
                ".back .alg.zh .g{white-space:normal}.back .alg.zh i{white-space:nowrap}.back .list b{font-size:1em}"
                ".back .steps div{white-space:normal;font-size:8.5pt;line-height:1.1}")


# 譯文比中文長：標題列各自縮小，公式口訣放不下就縮，整頁還是太高再把譯文縮一點
SHRINK = """<script>
const set=(e,k)=>e.style.setProperty('--k',k);
document.querySelectorAll('.bar').forEach(b=>{const z=b.querySelectorAll(':scope>span'),ok=()=>z[0].getBoundingClientRect().right+6<=z[1].getBoundingClientRect().left&&z[1].getBoundingClientRect().right<=b.getBoundingClientRect().right-4;const f=parseFloat(getComputedStyle(b).fontSize),fs=k=>b.style.fontSize=f*k+'px';for(let k=1;k>=.88&&!ok();k-=.03)fs(k);const cd=b.closest('.card');for(let k=1;k>=(cd?.85:.7)&&!ok();k-=.05)set(b,k);
 if(cd&&!ok()){const t=z[1];t.style.cssText='white-space:normal;text-align:right;line-height:1.05;margin-left:3mm;min-width:0';z[0].style.flex='none';set(b,1);t.querySelectorAll('span').forEach(e=>e.style.fontSize='1em');const go=lo=>{for(let s=10.5;s>=lo;s-=.5){t.style.fontSize=s+'pt';if(ok()&&t.scrollWidth<=t.clientWidth+1&&t.getBoundingClientRect().height<=b.clientHeight)return 1}},q=z[0].querySelector('small');if(!go(8.5)){if(q){z[0].style.cssText='flex:none;display:flex;align-items:center';q.style.cssText='white-space:normal;width:18mm;font-size:8pt;line-height:1.05;margin-right:0'};go(7)}}
 for(let k=.85;k>=.76&&!ok();k-=.03)fs(k)});
document.querySelectorAll('.top').forEach(t=>{for(let k=1;k>=.6&&t.scrollWidth>t.clientWidth+1;k-=.05)set(t,k)});
document.querySelectorAll('.box .bd>.txt:not([data-fit]) .alg.zh').forEach(a=>{const T=a.closest('.txt'),ok=()=>{const r=T.getBoundingClientRect();return[...a.querySelectorAll('.g')].every(g=>{const q=g.getBoundingClientRect();return q.left>=r.left-1&&q.right<=r.right+1})};
 for(let s=parseFloat(getComputedStyle(a).fontSize);s>=9&&!ok();s-=.5)a.style.fontSize=s+'px'});
document.querySelectorAll('.page').forEach(p=>{const ok=()=>{const P=p.getBoundingClientRect(),lim=P.top+P.height*(282/297);return[...p.querySelectorAll('.box,.tip,table,.p')].every(e=>e.getBoundingClientRect().bottom<=lim)};
 if(p.querySelector('.top'))return;for(let k=1;k>=.88&&!ok();k-=.03)set(p,k);for(let k=.98;k>=.8&&!ok();k-=.02)[...p.children].forEach(e=>{if(!e.matches('.src,.pno'))e.style.zoom=k})});
</script>"""


# 公式卡背面：提示太長先縮字，留空間給口訣；要在 FIT_JS 之前跑
CARD_FIT = """<script>
document.querySelectorAll('.back .hint').forEach(h=>{const lim=h.closest('.card').getBoundingClientRect().height*.3;for(let k=1;k>=.72&&h.getBoundingClientRect().height>lim;k-=.04)h.style.setProperty('--k',k)});
document.querySelectorAll('.back .list').forEach(l=>{const m=l.closest('.mid');for(let s=11.5;s>=8&&m.scrollHeight>m.clientHeight;s-=.5)l.style.fontSize=s+'pt'});
</script>"""
# 口訣還是放不下或太小的那幾張：方塊圖縮小一點讓出寬度，再排一次
CARD_REFIT = """<script>
const over=m=>{const q=m.getBoundingClientRect();return m.scrollHeight>m.clientHeight+1||[...m.querySelectorAll('.g')].some(g=>{const r=g.getBoundingClientRect();return r.left<q.left-1||r.right>q.right+1})};
document.querySelectorAll('.back .mid[data-fit]').forEach(m=>{const i=m.closest('.card').querySelector('.body>.pic');if(i&&(over(m)||parseFloat(m.style.fontSize)<12)){i.style.width='24mm';i.style.height='26.5mm'}});
</script>"""
# 字長的語言：口訣或提示還是太小的那幾張，提示移到卡片最下面用滿整個寬度，高度都給口訣
CARD_WIDE = """<script>
document.querySelectorAll('.back .mid[data-fit]').forEach(m=>{const c=m.closest('.card'),h=c.querySelector('.hint'),i=c.querySelector('.body>.pic');if(!h||!i)return;
 const small=[...h.querySelectorAll('.tl')].some(e=>parseFloat(getComputedStyle(e).fontSize)<8.4*96/72);
 if(!(over(m)||parseFloat(m.style.fontSize)<14||small))return;
 i.style.width='24mm';i.style.height='26.5mm';c.appendChild(h);m.querySelector('.alg').style.lineHeight=1.15;m.querySelectorAll('.g').forEach(g=>g.style.marginBlock='.25mm');i.querySelectorAll('text').forEach(t=>t.style.fontSize='13px');
 h.style.cssText='text-align:center;font-size:9.5pt;line-height:1.2';h.querySelectorAll('span[style]').forEach(e=>e.style.fontSize='1em');
 const lim=c.getBoundingClientRect().height*.165;for(let k=1;k>=.86&&h.getBoundingClientRect().height>lim;k-=.02)h.style.setProperty('--k',k)});
</script>"""
CARD_LAST = """<script>
document.querySelectorAll('.back .mid[data-fit]').forEach(m=>{for(let s=9.5;s>=8.5&&over(m);s-=.5)m.style.fontSize=s+'pt'});
</script>"""


def check():
    """兩個動作不可以同一個字；譯文裡的編號、數字要和中文一樣。"""
    bad = [] if word("ja", "上*上*") == "上*上*" else ["ja 兩層轉兩次，每個字都要有星號"]
    for lg in COLS:
        ws = [W[z][lg] for z in W]
        bad += [f"{lg} 口訣重複：{x}" for x in set(ws) if ws.count(x) > 1]
        for z, row in list(T.items()) + list(W.items()):
            pick = lambda s: sorted(set(re.findall(r"(?<![A-Za-z])[OPMF]\d+|OLL(?: \d+)?|PLL|Part B|2[x×]2|(?<![A-Za-z])U2|→|✓|&#39;", s)))
            if pick(z.replace("槌兩次", "F2").replace("推兩次", "U2")) != pick(row[lg]):
                bad.append(f"{lg} 編號不同：{z[:20]} {pick(z)} {pick(row[lg])}")
            if lg != "ja" and re.search("[\u3040-\u30ff\u4e00-\u9fff]", re.sub("{[^{}]+}", "", row[lg])):
                bad.append(f"{lg} 還有漢字：{row[lg]}")
    if bad:
        sys.exit("\n".join(bad))


if __name__ == "__main__":
    b.check_all()
    check()
    (b.HERE / "翻譯版").mkdir(exist_ok=True)
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    pages = [("第一階段_A3桌墊", lambda: a3.stage1() + a3.video(), a3.CSS), ("第一階段_講義", lambda: b.build_book(1), b.BOOK_CSS),
             ("第一階段_公式卡40張", lambda: b.sheets(b.stage1_cards(), "Stage 1: 2-Look OLL + PLL"), b.CARD_CSS),
             ("第二階段_A3桌墊", a3.stage2, a3.CSS),
             ("第二階段_講義", lambda: b.build_book(2), b.BOOK_CSS),
             ("第二階段_公式卡140張", lambda: b.sheets(b.stage2_cards(), "Stage 2: CFOP"), b.CARD_CSS)]
    jobs = []
    for kind, make, style in pages:
        page = make()
        wide = {"第二階段_A3桌墊": lambda: a3.stage2(True), "第二階段_講義": lambda: b.build_book(2, True)}.get(kind, lambda: page)()   # 外語口訣字長：格子放大、多幾頁；簡中沿用中文版面
        for lg, name in LANGS.items():
            n = f"翻譯版/{kind}_{name}"
            if want in (lg, "") or want in n:
                t = translate(lg, page if lg == "zh-Hans" else wide).replace(b.FIT_JS, CARD_FIT + b.FIT_JS + CARD_REFIT + b.FIT_JS + (CARD_WIDE + b.FIT_JS if lg in ("fr", "de", "vi", "ms") else CARD_WIDE.replace("||small", "") + b.FIT_JS if lg == "th" else "") + CARD_LAST)
                jobs.append((n, t + SHRINK, style + css(lg)))
    fail = []

    def run(j):
        try:
            b.to_pdf(*j)
        except SystemExit as e:
            fail.append(str(e))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, jobs))
    if fail:
        sys.exit("\n".join(fail))

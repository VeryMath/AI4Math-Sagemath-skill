# 例8.5 例题

- 书名：初等数论及其应用(第五版)
- 章节：第8章 密码学
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第08章-密码学.md:75`

## 题目

假设已知有形如 $C \equivaP + b \pmod{26} \, (0 \leqslant C \leqslant 25)$ 的仿射变换用来加密信息. 我们想对以下加密信息进行破解.USLELJUTCCYRTPSURKLTYGGFV ELYUSLRYXDJURTUULVCUURJRK QLLQLYXSRVLBRYZCYREKLVEXB RYZDGHRGUSLJLLMLYPDJLJTJU FALGUPTGVTJULYUSLDALTJRWU SLJFEOLPU.

## 例题讲解

首先对每一字母的出现次数进行计数,如表8.7所示.

表8.7密文中字母的出现次数| 字母 | A | B | C | D | E | F | G | H | I | J | K | L | M | N | O | P | Q | R | S | T | U | V | W | X | Y | Z || :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: || 出现次数 | 2 | 2 | 4 | 4 | 5 | 3 | 6 | 1 | 0 | 10 | 3 | 22 | 1 | 0 | 1 | 4 | 2 | 12 | 7 | 8 | 16 | 5 | 1 | 3 | 10 | 2 |

基于此信息,猜测密文中出现频率最高的字母L对应E,出现频率次高的U对应T. 如果变换有如下形式:$C \equivaP + b \pmod{26}$,则表明下面的同余式成立:

$$4a + b \equiv11 \pmod{26}$$

19a + b \equiv20 \pmod{26}.

$$由定理4.15知,上述方程组的解为 $a \equiv11 \pmod{26}$ 及 $b \equiv19 \pmod{26}$.如果这是一个正确的加密变换,利用19是11模26的逆,则解密变换为$$

P \equiv19(C - 19) \equiv19C - 361 \equiv19C + 3 \pmod{26}, \quad 0 \leqslant P \leqslant 25.$$表8.8给出了上述变换的对应关系.

表8.8样本密文的字母对照表| 密文 | A | B | C | D | E | F | G | H | I | J | K | L | M | N | O | P | Q | R | S | T | U | V | W | X | Y | Z || :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: || | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 || 明文 | 3 | 22 | 15 | 8 | 1 | 20 | 13 | 6 | 25 | 18 | 11 | 4 | 23 | 16 | 9 | 2 | 21 | 14 | 7 | 0 | 19 | 12 | 5 | 24 | 17 | 10 || | D | W | P | I | B | U | N | G | Z | S | L | E | X | Q | J | C | V | O | H | A | T | M | F | Y | R | K |

在此对应下,我们试读出密文如下:THEBESTAPPROACHTOLEARNNUM BERTHEORYISTOATTEMPTTOSOL VEEVERYHOMEWORKPROBLEMBYW ORKINGONTHESEEXERCISESAST UDENTCANMASTERTHEIDEASOFT HESUBJECT

读者可以适当组合字母以确定这条信息的内容.

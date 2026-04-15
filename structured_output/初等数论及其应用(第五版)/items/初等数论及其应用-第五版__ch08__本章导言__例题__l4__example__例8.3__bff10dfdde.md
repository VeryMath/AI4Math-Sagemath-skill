# 例8.3 例题

- 书名：初等数论及其应用(第五版)
- 章节：第8章 密码学
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第08章-密码学.md:49`

## 题目

在仿射密码 $C \equivaP + b \pmod{26}$ 中,令 $a = 7, b = 10$,使得 $C \equiv7P + 10 \pmod{26}$. 由于15是7模26的逆,则 $P \equiv15(C - 10) \equiv15C + 6 \pmod{26}$. 字母之间的对应关系如表8.3所示.

## 例题讲解

表8.3用 $C \equiv7P + 10 \pmod{26}$ 加密后的字母对照表<!-- Table (63, 103, 938, 243) -->\begin{tabular}{|l|*{26}{c|}}\hline\multirow{2}{*}{明文} & A & B & C & D & E & F & G & H & I & J & K & L & M & N & O & P & Q & R & S & T & U & V & W & X & Y & Z \\\cline{2-27}& 0 & 1 & 2 & 3 & 4 & 5 & 6 & 7 & 8 & 9 & 10 & 11 & 12 & 13 & 14 & 15 & 16 & 17 & 18 & 19 & 20 & 21 & 22 & 23 & 24 & 25 \\\hline\multirow{2}{*}{密文} & 10 & 17 & 24 & 5 & 12 & 19 & 0 & 7 & 14 & 21 & 2 & 9 & 16 & 23 & 4 & 11 & 18 & 25 & 6 & 13 & 20 & 1 & 8 & 15 & 22 & 3 \\\cline{2-27}& K & R & Y & F & M & T & A & H & O & V & C & J & Q & X & E & L & S & Z & G & N & U & B & I & P & W & D \\\hline\end{tabular}

为了举例说明如何得到上述对照表,注意对应数字11的明文字母L对应的密文为J,这是因为 $7 \cdot 11 + 10 = 87 \equiv9 \pmod{26}$,其中9是J的对应数字.下面举例说明如何加密,注意到PLEASESENDMONEY被转换为LJMKCMGMXFQEXMW.同样注意到密文FEXENZMBMKJNHMGMYZMN对应明文DONOTREVEALTHESECRET,或者,适当组合字母,得到DONOTREVEALTHESECRET.

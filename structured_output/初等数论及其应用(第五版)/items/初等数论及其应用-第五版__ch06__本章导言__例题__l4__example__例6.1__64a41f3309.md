# 例6.1 例题

- 书名：初等数论及其应用(第五版)
- 章节：第6章 特殊的同余式
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第06章-特殊的同余式.md:15`

## 题目

令 $p=7$. 则有 $(7-1)!=6!=1 \cdot 2 \cdot 3 \cdot 4 \cdot 5 \cdot 6$. 重排乘积中各因子,并把乘积是模7的逆的分成一组. 注意到 $2 \cdot 4 \equiv1 \pmod7$ 和 $3 \cdot 5 \equiv1 \pmod7$. 因此,$6! \equiv1 \cdot (2 \cdot 4) \cdot (3 \cdot 5) \cdot 6 \equiv1 \cdot 6 \equiv -1 \pmod7$. 从而证明了威尔逊定理的一个特殊情形.

## 例题讲解

现在利用在上述例子中描述的技巧来证明威尔逊定理.
证明当 $p=2$ 时,有 $(p-1)! \equiv1 \equiv -1 \pmod2$. 因此,当 $p=2$ 时定理成立. 现在设 $p$ 是大于2的素数. 利用定理4.10,对每个满足 $1 \leqslant a \leqslant p-1$ 的整数 $a$,存在逆 $\bar{a}$,使得 $1 \leqslant \bar{a} \leqslant p-1$ 且 $a \bar{a} \equiv1 \pmodp$. 由定理4.11知,在小于 $p$ 的正整数中,逆是其本身的数只有1和 $p-1$. 因此,可以将2到 $p-2$ 分成 $(p-3)/2$ 组整数对,并且每组的乘积模 $p$ 余1. 从而有
$$2 \cdot 3 \cdots (p-3) \cdot (p-2) \equiv1 \pmodp.$$
将上面的同余式两边同时乘以1和 $p-1$ 得到
$$(p-1)! = 1 \cdot 2 \cdot 3 \cdots (p-3) \cdot (p-2) \cdot (p-1) \equiv1 \cdot (p-1) \equiv -1 \pmodp.$$

# 例11.3 例题

- 书名：初等数论及其应用(第五版)
- 章节：第11章 二次剩余
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第11章-二次剩余.md:89`

## 题目

设 $p=23, a=5$. 因为 $5^{11} \equiv-1(\bmod23)$, 所以由欧拉判别法, $\left(\frac{5}{23}\right)=-1, 5$

为23的二次非剩余.

## 例题讲解

第11章
为23的二次非剩余.现在,我们来证明勒让德符号的一些性质.定理11.4设 $p$ 是奇素数,$a$ 和 $b$ 是不被 $p$ 整除的整数. 则( i ) 若 $a \equivb \pmodp$,则 $\left(\frac{a}{p}\right) = \left(\frac{b}{p}\right)$;( ii ) $\left(\frac{a}{p}\right) \left(\frac{b}{p}\right) = \left(\frac{ab}{p}\right)$;( iii ) $\left(\frac{a^2}{p}\right) = 1$.( i ) 的证明若 $a \equivb \pmodp$,则 $x^2 \equiva \pmodp$ 有解当且仅当 $x^2 \equivb \pmodp$ 有解. 因此,$\left(\frac{a}{p}\right) = \left(\frac{b}{p}\right)$.( ii ) 的证明由欧拉判别法可知
$$ \left(\frac{a}{p}\right) \equiva^{(p-1)/2} \pmodp, \quad \left(\frac{b}{p}\right) \equivb^{(p-1)/2} \pmodp, $$
且
$$ \left(\frac{ab}{p}\right) \equiv (ab)^{(p-1)/2} \pmodp. $$
因此,
$$ \left(\frac{a}{p}\right) \left(\frac{b}{p}\right) \equiva^{(p-1)/2} b^{(p-1)/2} = (ab)^{(p-1)/2} \equiv \left(\frac{ab}{p}\right) \pmodp. $$
由于勒让德符号的取值只能是 $\pm1$,所以
$$ \left(\frac{a}{p}\right) \left(\frac{b}{p}\right) = \left(\frac{ab}{p}\right). $$
( iii ) 的证明因为 $\left(\frac{a}{p}\right) = \pm1$,再由 ( ii ),有
$$ \left(\frac{a^2}{p}\right) = \left(\frac{a}{p}\right) \left(\frac{a}{p}\right) = 1. $$

# 例12.2 例题

- 书名：初等数论及其应用(第五版)
- 章节：第12章 十进制分数与连分数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第12章-十进制分数与连分数.md:101`

## 题目

$1/8$ 的十进制展开 $(.125000\cdots)_{10} = (.125)_{10}$ 是有限的. 同样,$4/9$ 的6进制展开式 $(.24000\cdots)_6 = (.24)_6$ 也是有限的.

## 例题讲解

$$\alpha = (.c_1c_2\cdotsc_n)_b.$$
那么
$$\alpha = \frac{c_1}{b} + \frac{c_2}{b^2} + \cdots + \frac{c_n}{b^n}$$
= \frac{c_1b^{n-1} + c_2b^{n-2} + \cdots + c_n}{b^n},$$所以 $\alpha$ 为有理数,而且可以写为分母仅能被 $b$ 的素因子整除的分数形式.反过来,设 $0 \leqslant \alpha < 1$,且 $\alpha = r/s$,其中 $s$ 的任一素因子都整除 $b$. 因此,存在 $b$ 的幂,不妨设为 $b^N$,能被 $s$ 整除 (例如,取 $N$ 为 $s$ 的素幂因子分解中指数最大的那个). 那么
十进制分数与连分数
$$b^N \alpha = b^Nr/s = ar,$$
其中,$sa = b^N$,$a$ 为一正整数,因为 $s \mid b^N$. 现在设 $(a_ma_{m-1} \cdotsa_1a_0)_b$ 为 $ar$ 的 $b$ 进制展开式,则
$$\begin{aligned}\alpha &= ar/b^N = \frac{a_mb^m + a_{m-1} b^{m-1} + \cdots + a_1b + a_0}{b^N} \\&= a_mb^{m-N} + a_{m-1} b^{m-1-N} + \cdots + a_1b^{1-N} + a_0b^{-N} \\&= (.00 \cdotsa_ma_{m-1} \cdotsa_1a_0)_b.\end{aligned}$$
因此,$\alpha$ 具有有限的 $b$ 进制展开式. $\blacksquare$

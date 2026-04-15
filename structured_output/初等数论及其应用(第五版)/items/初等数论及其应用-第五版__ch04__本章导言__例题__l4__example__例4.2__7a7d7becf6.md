# 例4.2 例题

- 书名：初等数论及其应用(第五版)
- 章节：第4章 同余
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第04章-同余.md:22`

## 题目

我们有 $19 \equiv -2 \pmod7$ 和 $19 = -2 + 3 \cdot 7$. $\blacktriangleleft$

## 例题讲解

$$\begin{aligned}\cdots \equiv -8 \equiv -4 \equiv0 \equiv4 \equiv8 \equiv \cdots \pmod4 \\\cdots \equiv -7 \equiv -3 \equiv1 \equiv5 \equiv9 \equiv \cdots \pmod4 \\\cdots \equiv -6 \equiv -2 \equiv2 \equiv6 \equiv10 \equiv \cdots \pmod4 \\\cdots \equiv -5 \equiv -1 \equiv3 \equiv7 \equiv11 \equiv \cdots \pmod4.\end{aligned}$$
\blacktriangleleft$设 $m$ 是正整数. 给定整数 $a$, 由带余除法有 $a = bm + r$, 其中 $0 \leqslant r \leqslant m - 1$. 称 $r$ 为 $a$ 的模 $m$ 最小非负剩余, 是 $a$ 模 $m$ 的结果. 类似地, 当 $m$ 不整除 $a$ 时, 称 $r$ 为 $a$ 的模 $m$ 最小正剩余.另一个 (尤其是在计算机科学应用中) 常用的记号是 $a \bmodm = r$, 它表示 $r$ 是 $a$ 被 $m$ 除所得的余数. 例如, $17 \bmod5 = 2$, $-8 \bmod7 = 6$. 尽管我们在本书中不使用这一符号, 但它在其他环境中是广泛使用的.注意, 由方程 $a = bm + r$ 有 $a \equivr \pmodm$. 因此, 每个整数都和 $0, 1, \cdots, m - 1$ (也就是 $a$ 被 $m$ 除所得的剩余) 中的一个模 $m$ 同余. 因为 $0, 1, \cdots, m - 1$ 中的任何两个都不是模 $m$ 同余的, 所以我们有 $m$ 个整数使得每个整数都恰同这 $m$ 个整数中的一个同余.定义一个模 $m$ 完全剩余系是一个整数的集合, 使得每个整数恰和此集合中的一个元素模 $m$ 同余.
第4章

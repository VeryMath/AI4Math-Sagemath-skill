# 例14.6 例题

- 书名：初等数论及其应用(第五版)
- 章节：第14章 高斯整数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第14章-高斯整数.md:123`

## 题目

整数3是高斯素数, 我们下面会给出证明, 但是 $N(3)=N(3+0\mathrm{i})=3^{2}+0^{2}=9$ 不是有理素数. 现在证明3是高斯素数. 假设 $3=(a+b\mathrm{i})(c+d\mathrm{i})$, 其中 $a+b\mathrm{i}$ 和 $c+d\mathrm{i}$ 不是单位. 等式两边同时取范数, 我们有

## 例题讲解

$$N(3)=N((a+b\mathrm{i})\cdot(c+d\mathrm{i})).$$

由定理14.1的 (ii) 可得

$$9=N(a+\mathrm{i}b)N(c+\mathrm{i}d).$$

因为 $a+\mathrm{i}b$ 和 $c+\mathrm{i}d$ 都不是单位, $N(a+\mathrm{i}b)\neq1$, $N(c+\mathrm{i}d)\neq1$, 所以 $N(a+\mathrm{i}b)=N(c+\mathrm{i}d)=3$. 也就是说 $N(a+\mathrm{i}b)=a^{2}+b^{2}=3$, 而这是不可能的, 因为3不是两个有理整数的平方和. 从而证明了3是高斯素数.

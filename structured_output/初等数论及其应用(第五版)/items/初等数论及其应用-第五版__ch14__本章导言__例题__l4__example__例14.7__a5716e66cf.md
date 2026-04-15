# 例14.7 例题

- 书名：初等数论及其应用(第五版)
- 章节：第14章 高斯整数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第14章-高斯整数.md:135`

## 题目

为判断2是否是高斯素数, 我们来看是否存在非单位高斯整数 $\alpha$ 和 $\beta$ 使得 $2=\alpha\beta$, 其中 $\alpha=a+\mathrm{i}b$, $\beta=c+\mathrm{i}d$. 若 $2=\alpha\beta$, 取范数, 则有

## 例题讲解

$$N(2)=N(\alpha)N(\beta).$$

因为 $N(2)=N(2+0\mathrm{i})=2^{2}+0^{2}=4$, 所以有

$$N(\alpha)N(\beta)=(a^{2}+b^{2})(c^{2}+d^{2})=4.$$

由 $\alpha$ 和 $\beta$ 都不是单位可知 $N(\alpha)\neq1$, $N(\beta)\neq1$. 这表明 $a^{2}+b^{2}=c^{2}+d^{2}=2$, 所以 $a$, $b$, $c$, $d$ 只能取1或 $-1$. 因此, $\alpha$ 和 $\beta$ 只可能是 $1+\mathrm{i}$, $-1+\mathrm{i}$, $1-\mathrm{i}$ 或 $-1-\mathrm{i}$. 通过验证, 我们发现, 当 $\alpha=1+\mathrm{i}$, $\beta=1-\mathrm{i}$ 时, 有 $2=\alpha\beta$. 因此我们断定2不是高斯素数, 因为有 $2=(1+\mathrm{i})(1-\mathrm{i})$.

由于 $N(1+\mathrm{i})=N(1-\mathrm{i})=2$, 而2是素数, 由定理14.5即可得知 $1+\mathrm{i}$ 和 $1-\mathrm{i}$ 都是高斯素数.

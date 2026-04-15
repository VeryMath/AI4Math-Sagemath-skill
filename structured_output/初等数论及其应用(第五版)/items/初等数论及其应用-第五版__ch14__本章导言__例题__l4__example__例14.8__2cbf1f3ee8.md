# 例14.8 例题

- 书名：初等数论及其应用(第五版)
- 章节：第14章 高斯整数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第14章-高斯整数.md:187`

## 题目

说明了如何计算定理14.6的证明过程中的商和余数. 这个例子也表明了这些取值并非是唯一的,从而意味着存在其他可能的值也满足定理的结论.

令 $\alpha = 13 + 20\mathrm{i}$, $\beta = -3 + 5\mathrm{i}$. 我们按照定理14.6的证明中的步骤来找 $\gamma$ 和 $\rho$ 使得 $\alpha = \beta\gamma + \rho$,而且 $N(\rho) < N(\beta)$,也就是 $13 + 20\mathrm{i} = (-3 + 5\mathrm{i})\gamma + \rho$ 且 $0 \leqslant N(\rho) < N(-3 + 5\mathrm{i}) = 34$. 首先,用 $\beta$ 去除 $\alpha$ 可得

## 例题讲解

$$\frac{13 + 20\mathrm{i}}{-3 + 5\mathrm{i}} = \frac{61}{34} - \frac{125}{34}\mathrm{i}.$$

然后,我们找到最接近 $\frac{61}{34}$ 和 $-\frac{125}{34}$ 的整数,分别是2和 -4. 因此,我们可以取 $\gamma = 2 - 4\mathrm{i}$ 作为商. 对应的余数为 $\rho = \alpha - \beta\gamma = (13 + 20\mathrm{i}) - (-3 + 5\mathrm{i})\gamma = (13 + 20\mathrm{i}) - (-3 + 5\mathrm{i})(2 - 4\mathrm{i}) = -1 - 2\mathrm{i}$. 通过计算 $N(-1 - 2\mathrm{i}) = 5 < N(-3 + 5\mathrm{i}) = 34$ 可知 $N(\rho) < N(\beta)$.

除了按照定理14.6的证明构造出来的 $\gamma$ 和 $\rho$ 以外,还可以选择其他的值,同样也满足带余除法的结论. 例如,我们可以取 $\gamma = 2 - 3\mathrm{i}$, $\rho = 4 + \mathrm{i}$,这是因为 $13 + 20\mathrm{i} = (-3 + 5\mathrm{i})(2 - 3\mathrm{i}) + (4 + \mathrm{i})$,而且 $N(4 + \mathrm{i}) = 17 < N(-3 + 5\mathrm{i}) = 34$. (参看习题19.)◄

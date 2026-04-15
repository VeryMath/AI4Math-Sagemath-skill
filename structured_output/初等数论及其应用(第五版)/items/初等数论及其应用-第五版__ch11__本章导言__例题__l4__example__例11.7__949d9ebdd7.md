# 例11.7 例题

- 书名：初等数论及其应用(第五版)
- 章节：第11章 二次剩余
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第11章-二次剩余.md:259`

## 题目

假设我们事先知道同余方程

$$x^2 \equiv860 \pmod{11021}$$

有解.

## 例题讲解

由于 $11021 = 103 \cdot 107$, 所以为求出四个不同余的解, 我们来解同余方程

$$x^2 \equiv860 \equiv36 \pmod{103}$$

和

$$x^2 \equiv860 \equiv4 \pmod{107}.$$

这两个同余方程的解分别是

$$x \equiv \pm36^{(103+1)/4} \equiv \pm36^{26} \equiv \pm6 \pmod{103}$$

和

$$x \equiv \pm4^{(107+1)/4} \equiv \pm4^{27} \equiv \pm2 \pmod{107}.$$

利用中国剩余定理我们得到, 在由同余方程组 $x \equiv \pm6 \pmod{103}$, $x \equiv \pm2 \pmod{107}$ 四个可能的符号所描述的四个同余方程组的解是 $x \equiv \pm212, \pm109 \pmod{11021}$. $\blacktriangleleft$

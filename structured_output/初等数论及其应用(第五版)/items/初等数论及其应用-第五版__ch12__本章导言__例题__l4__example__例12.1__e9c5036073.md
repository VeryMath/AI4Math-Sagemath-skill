# 例12.1 例题

- 书名：初等数论及其应用(第五版)
- 章节：第12章 十进制分数与连分数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第12章-十进制分数与连分数.md:85`

## 题目

设 $(.c_1c_2c_3\cdots)_b$ 为 $1/6$ 的八进制展开式,则

## 例题讲解

$$c_1 = \left\lfloor8 \cdot \frac{1}{6} \right\rfloor = 1, \quad \gamma_1 = 8 \cdot \frac{1}{6} - 1 = \frac{1}{3},$$

c_2 = \left\lfloor8 \cdot \frac{1}{3} \right\rfloor = 2, \quad \gamma_2 = 8 \cdot \frac{1}{3} - 2 = \frac{2}{3},

$$c_3 = \left\lfloor8 \cdot \frac{2}{3} \right\rfloor = 5, \quad \gamma_3 = 8 \cdot \frac{2}{3} - 5 = \frac{1}{3},$$

c_4 = \left\lfloor8 \cdot \frac{1}{3} \right\rfloor = 2, \quad \gamma_4 = 8 \cdot \frac{1}{3} - 2 = \frac{2}{3},

$$c_5 = \left\lfloor8 \cdot \frac{2}{3} \right\rfloor = 5, \quad \gamma_5 = 8 \cdot \frac{2}{3} - 5 = \frac{1}{3},$$

等等. 我们可以看到上述展开过程是循环的;因此,

$$1/6 = (.1252525\cdots)_8.$$

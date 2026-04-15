# 例7.3 例题

- 书名：初等数论及其应用(第五版)
- 章节：第7章 乘性函数
- 节：本章导言
- 容器：例题
- 类型：example
- 来源：`output/初等数论及其应用(第五版)/第07章-乘性函数.md:49`

## 题目

设 $m=4$,$n=9$,那么 $mn=36$. 如图7.1所示,分四行列出1到36之间的所有整数.

## 例题讲解

$$
\begin{array}{ccccccccc}
\boxed{\begin{matrix} \textcircled{1} & \textcircled{5} & 9 & \textcircled{13} & \textcircled{17} & 21 & \textcircled{25} & \textcircled{29} & 33 \end{matrix}} \\
2 & 6 & 10 & 14 & 18 & 22 & 26 & 30 & 34 \\
\boxed{\begin{matrix} 3 & \textcircled{7} & \textcircled{11} & 15 & \textcircled{19} & \textcircled{23} & 27 & \textcircled{31} & \textcircled{35} \end{matrix}} \\
4 & 8 & 12 & 16 & 20 & 24 & 28 & 32 & 36
\end{array}
$$

图7.1 $\phi(36)=\phi(4)\phi(9)$ 的演示

第二行和第四行都不含有和36互素的整数,因为其中每个元素都不和4互素,所以也不和36互素. 我们继续看剩下的两行,其中每个元素和4互素. 在这两行里,每行有6个元素和9互素. 我们圈出这些元素, 它们就是和36互素的12个元素. 所以有 $\phi(36) = 2 \cdot 6 = \phi(4)\phi(9)$.

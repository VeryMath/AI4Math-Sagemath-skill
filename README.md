# sagemath-skill

`sagemath-skill` 是一个帮助 agent 使用 SageMath 进行数学计算的 skill。它把 SageMath 参考文档检索、本地代码运行和安装兜底流程组织在一起，让 agent 在处理复杂数学问题时可以先查文档，再编写并运行 SageMath Python 代码，最后给出经过验证的数学结论。

## Skill 功能

- 编写可运行的 SageMath Python 代码。
- 内置 SageMath 文档，有效避免幻觉问题。
- 根据用户问题生成英文 query，检索相关 SageMath API、构造器、方法和示例。
- 使用本地 SageMath 运行器执行代码，并把真实输出反馈给用户。
- 当本机没有 SageMath 时，Agent 会按照 Skill 的指引辅助你安装。

## 如何安装这个 Skill

使用下面这段提示词，即让你的 Agent 一键安装本 Skill。

```text
请从下面的 GitHub 仓库安装 SageMath skill：

https://github.com/VeryMath/AI4Math-Sagemath-skill

skill 目录是仓库中的 `sagemath-skill/`。请自动下载仓库，并将这个目录作为完整 skill 安装。
```

## 使用例

你的 Agent 可以使用这个 skill 进行各种计算，下面是一个例子：

```text
我有一个有限域上的椭圆曲线问题想算一下：

在 GF(101) 上，设 E: y^2 = x^3 - x + 1。

你能帮我求出 E(GF(101)) 的点数、Frobenius 的迹 t、这个有限阿贝尔群的结构，并顺便检查一下 Hasse 界是否满足吗？
```

示例答案：

```text
#E(GF(101)) = 100
t = 2
E(GF(101)) ≅ Z/50Z × Z/2Z
|t| = 2 ≤ 2√101 ≈ 20.10，因此满足 Hasse 界。
```

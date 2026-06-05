# sagemath-skill

`sagemath-skill` 是一个帮助 agent 使用 SageMath 进行数学计算的 skill。它把 SageMath 参考文档检索、本地代码运行和安装兜底流程组织在一起，让 agent 在处理复杂数学问题时可以先查文档，再编写并运行 SageMath Python 代码，最后给出经过验证的数学结论。

## Skill 功能

`sagemath-skill` 面向需要精确数学计算的任务，包括代数、数论、组合数学、图论、矩阵计算、多项式环、数域、流形、微积分和符号计算等。

核心能力包括：

- 把 SageMath 作为 Python 包使用，编写可运行的 SageMath Python 代码。
- 内置完整 SageMath 文本文档，避免 agent 仅凭记忆猜 API。
- 根据用户问题生成英文 query，检索相关 SageMath API、构造器、方法和示例。
- 使用本地 SageMath 运行器执行代码，并把真实输出反馈给用户。
- 当本机没有 SageMath 时，按系统和 conda 状态进入安装确认流程。

## Skill 结构

```text
sagemath-skill/
├── SKILL.md
├── references/
│   ├── api/
│   ├── domain_index.md
│   ├── domain_index.json
│   ├── install_sagemath.md
│   └── reference_manifest.jsonl
└── scripts/
    ├── build_reference_index.py
    ├── sage_ref_search.py
    └── sagemath_runner.py
```

主要文件说明：

- `sagemath-skill/SKILL.md`：skill 主入口，定义 agent 使用 SageMath 的工作流、安装确认流程、检索流程和输出标准。
- `sagemath-skill/references/api/`：内置 SageMath 参考文档文本。
- `sagemath-skill/references/domain_index.md`：自动生成的紧凑领域索引，用于了解参考文档覆盖范围。
- `sagemath-skill/references/domain_index.json`：机器可读的领域索引。
- `sagemath-skill/references/reference_manifest.jsonl`：每个参考文档文件一条元数据记录，供搜索脚本使用。
- `sagemath-skill/references/install_sagemath.md`：SageMath 安装兜底流程，覆盖 macOS、Linux、Windows/WSL、conda 和 Miniconda 情况。
- `sagemath-skill/scripts/sage_ref_search.py`：本地参考文档搜索和聚焦查看工具。
- `sagemath-skill/scripts/sagemath_runner.py`：SageMath 运行时探测和 Python 脚本执行工具。
- `sagemath-skill/scripts/build_reference_index.py`：从参考文档生成索引和 manifest 的维护脚本。

## 如何安装这个 Skill

使用下面这段提示词，即可为你的 Agent 一键安装本 Skill。

```text
请从下面的 GitHub 仓库安装 SageMath skill：

https://github.com/VeryMath/sagemath-skill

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

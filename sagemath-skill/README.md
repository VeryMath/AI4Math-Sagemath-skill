# SageMath Skill

`sagemath-skill` 用来帮助 agent 编写经过运行验证的 SageMath Python 代码，面向精确符号计算、代数计算、数论、组合数学、图论、矩阵、多项式、数域、流形和微分几何等数学任务。

这个 skill 的核心思想是：先分析数学问题，再检索 SageMath 参考文档，最后写代码并运行验证。它不依赖手写题型路由表，而是让 agent 根据问题内容生成英文 query，在本地参考文档中搜索相关 API。

## 文件结构

- `SKILL.md`：agent 使用说明和必须遵守的工作流。
- `references/api/`：SageMath 参考文档文本。
- `references/domain_index.md`：自动生成的紧凑领域索引，用于了解文档覆盖范围。
- `references/domain_index.json`：机器可读领域索引。
- `references/reference_manifest.jsonl`：参考文档的可检索元数据，供搜索脚本使用。
- `references/install_sagemath.md`：SageMath 安装与验证流程。
- `scripts/sage_ref_search.py`：全文检索和聚焦查看参考文档。
- `scripts/sagemath_runner.py`：SageMath 运行时探测和代码执行包装器。
- `scripts/build_reference_index.py`：维护参考文档索引的生成脚本。

## Skill 功能

- 指导 agent 把 SageMath 作为 Python 包使用。
- 要求 agent 在写代码前检索相关 SageMath API，而不是凭记忆编造构造器或方法。
- 支持在完整 SageMath 文本文档中搜索构造器、方法、示例和关键词。
- 支持打开命中的 reference 文件，并按 pattern 查看局部上下文。
- 支持自动探测本地 SageMath 运行时并执行 Python 脚本。
- SageMath 不可用时，引导 agent 进入安装确认流程。

## 基本流程

1. 分析用户给出的数学内容，判断需要哪些对象、算法和操作。
2. 将分析结果改写成一个或多个英文 query。
3. 用 `sage_ref_search.py` 检索内置参考文档。
4. 打开命中的参考文档，确认构造器、方法签名、参数和示例。
5. 编写 SageMath Python 代码。
6. 用 `sagemath_runner.py` 运行并验证输出。

## 常用命令

搜索内置参考文档：

```bash
python3 scripts/sage_ref_search.py "multivariate polynomial ideal groebner basis quotient" --examples
```

查看某个命中的参考文档片段：

```bash
python3 scripts/sage_ref_search.py --show references/api/polynomial_rings/rings/polynomial/multi_polynomial_ideal.txt --pattern groebner
```

运行经过本地 SageMath 验证的 Python 代码：

```bash
python3 scripts/sagemath_runner.py /path/to/script.py
```

运行器会依次尝试 `SAGE_PYTHON`、`sage -python`、常见 conda 环境和系统 Python。只有能导入 SageMath 并完成小型精确计算的运行时才会被使用。

## 安装兜底

如果本机没有可用 SageMath，按 `references/install_sagemath.md` 处理：

- macOS/Linux：优先使用 conda-forge 安装 SageMath。
- 没有 conda：先询问用户是否允许安装 Miniconda。
- macOS：用户明确偏好时，可使用 SageMath App 二进制版本。
- Windows：不走原生 Windows SageMath，使用 WSL/Ubuntu。

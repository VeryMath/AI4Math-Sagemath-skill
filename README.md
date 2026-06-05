# sagemath-skill

这个仓库用于开发、整理和评测 SageMath Skill。这个 skill 的目标是帮助 agent 在解决数学问题时可靠地使用 SageMath：先理解用户给出的数学内容，再检索本地 SageMath 参考文档，最后编写并运行经过验证的 SageMath Python 代码。

## Skill 功能

`sagemath-skill` 面向需要精确数学计算的任务，包括代数、数论、组合数学、图论、矩阵计算、多项式环、数域、流形、微积分和符号计算等。

核心能力包括：

- 把 SageMath 作为 Python 包使用，编写可运行的 SageMath Python 代码。
- 内置完整 SageMath 文本文档，避免 agent 仅凭记忆猜 API。
- 根据用户问题生成英文 query，检索相关 SageMath API、构造器、方法和示例。
- 使用本地 SageMath 运行器执行代码，并把真实输出反馈给用户。
- 当本机没有 SageMath 时，按系统和 conda 状态进入安装确认流程。

## 项目结构

```text
.
├── README.md
├── LICENSE
├── agents/
│   ├── math-eval.md
│   └── sage-auditor.md
├── benchmarks/
│   ├── sage-*/
│   ├── sagemath-skill-50-domains/
│   └── sagemath-skill-composite-20/
└── sagemath-skill/
    ├── README.md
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
- `sagemath-skill/README.md`：skill 内部说明，面向维护者和使用者说明如何检索、运行和安装。
- `sagemath-skill/references/api/`：内置 SageMath 参考文档文本。
- `sagemath-skill/references/domain_index.md`：自动生成的紧凑领域索引，用于了解参考文档覆盖范围。
- `sagemath-skill/references/domain_index.json`：机器可读的领域索引。
- `sagemath-skill/references/reference_manifest.jsonl`：每个参考文档文件一条元数据记录，供搜索脚本使用。
- `sagemath-skill/references/install_sagemath.md`：SageMath 安装兜底流程，覆盖 macOS、Linux、Windows/WSL、conda 和 Miniconda 情况。
- `sagemath-skill/scripts/sage_ref_search.py`：本地参考文档搜索和聚焦查看工具。
- `sagemath-skill/scripts/sagemath_runner.py`：SageMath 运行时探测和 Python 脚本执行工具。
- `sagemath-skill/scripts/build_reference_index.py`：从参考文档生成索引和 manifest 的维护脚本。
- `benchmarks/`：skill 评测题、rubric 和 opencode 批量评测脚本。
- `agents/`：用于评测或审计的辅助 agent 提示词。

## 基本工作流

进入 skill 目录：

```bash
cd sagemath-skill
```

搜索参考文档：

```bash
python3 scripts/sage_ref_search.py "number field class group" --examples
```

查看某个命中文档中的局部内容：

```bash
python3 scripts/sage_ref_search.py --show references/api/number_fields/index.txt --pattern class
```

运行 SageMath Python 脚本：

```bash
python3 scripts/sagemath_runner.py /path/to/script.py
```

如果没有检测到可用 SageMath，按 `sagemath-skill/references/install_sagemath.md` 的流程处理：先检测系统、架构和 conda；没有 conda 时先询问用户是否允许安装 Miniconda；Windows 使用 WSL/Ubuntu 路线。

## 评测

`benchmarks/` 中包含两类材料：

- `benchmarks/sage-*`：早期按主题整理的 SageMath 小题和 rubric。
- `benchmarks/sagemath-skill-50-domains/`、`benchmarks/sagemath-skill-composite-20/`：用于测试新版检索式 skill 的跨领域和复合问题评测集。

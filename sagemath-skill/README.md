# SageMath Skill

`sagemath-skill` 用来帮助 agent 编写经过运行验证的 SageMath Python 代码，面向精确符号计算、代数计算、数论、组合、图论、微分几何等数学任务。

这个 skill 内置了一份 SageMath 参考手册文本，并提供一套轻量查询与运行流程：

- `SKILL.md`：agent 使用说明和必须遵守的工作流。
- `references/api/`：SageMath 参考文档文本。
- `references/domain_index.md`：自动生成的紧凑领域索引。
- `references/reference_manifest.jsonl`：参考文档的可检索元数据。
- `scripts/sage_ref_search.py`：全文检索和聚焦查看参考文档。
- `scripts/sagemath_runner.py`：SageMath 运行时探测和代码执行包装器。

## 基本流程

写 SageMath 代码之前，先检索内置参考文档：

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

运行器会优先读取 `sagemath-runtime` JSON 块；如果没有可用记录，再依次尝试 `SAGE_PYTHON`、`sage -python`、`/usr/local/bin/sage`，以及常见 conda 环境。

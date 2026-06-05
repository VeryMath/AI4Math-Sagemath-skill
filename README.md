# sagemath-skill

这个仓库的核心内容是 `sagemath-skill/`，即 SageMath skill 本体。

## Skill 结构

```text
sagemath-skill/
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

## 文件说明

- `SKILL.md`：skill 主入口，定义 agent 使用 SageMath 的方式。
- `references/api/`：SageMath 参考文档文本。
- `references/domain_index.md`：参考文档的紧凑领域索引。
- `references/domain_index.json`：机器可读领域索引。
- `references/reference_manifest.jsonl`：参考文档检索元数据。
- `references/install_sagemath.md`：SageMath 安装参考。
- `scripts/build_reference_index.py`：生成参考文档索引。
- `scripts/sage_ref_search.py`：搜索参考文档。
- `scripts/sagemath_runner.py`：探测 SageMath 运行时并执行脚本。

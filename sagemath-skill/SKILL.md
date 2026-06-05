---
name: sagemath-skill
description: 数学工具：计算机代数系统 sagemath 的全面指南，使用 sagemath 代码时必读。
trigger_keywords:
  - 数学
  - 代数
  - 微积分
  - 数论
  - 证明
  - 求出
  - 计算
---

# SageMath 使用指南
这个 Skill 包括 SageMath 的使用指南，请你充分利用本 Skill 提供的资源，严格遵守本 Skill 的要求，帮助用户开发出高质量的基于 SageMath 的代码。  
本文档包含内容目录以及基础指南，请你在本文档的目录部分查找你需要的内容，根据用户需求读取相关文档，辅助开发。

## 重要规则

在帮助用户使用 SageMath 解决问题时，一律将 SageMath 作为 Python 的一个包，编写融入了 SageMath 工具的 Python 代码。
除非用户另有要求，否则你必须时刻严格遵守这一要求。

不要凭记忆编造 SageMath API。必须先读取相关文档或搜索参考文档，确认构造器、方法签名、参数和示例，然后再写代码并运行验证。

## 本地 SageMath 访问方式

运行启用 SageMath 的 Python 代码时，优先使用本 skill 的运行器：

```bash
python3 scripts/sagemath_runner.py /path/to/script.py
```

运行器会自动尝试 `SKILL.md` 中已记录的本地运行时、`SAGE_PYTHON`、`sage -python`、`/usr/local/bin/sage` 和常见 conda 环境。如果没有找到可用 SageMath，再参考 `references/install_sagemath.md`，按安装确认流程处理。

## SageMath 不可用时的安装确认

只有在本地运行时失效，且没有搜索到可用 SageMath 时，才进入安装流程。安装前必须先检测系统、架构和 conda：

```bash
uname -s
uname -m
command -v conda || true
```

如果已经有 `conda`，询问用户是否允许使用现有 conda 创建 SageMath 环境，或在 macOS 上改用二进制 App 版本。

如果没有 `conda`，不要直接下载或安装。必须先询问用户是否允许安装 Miniconda，例如：

> 当前没有检测到 conda。是否允许我在你的用户目录安装 Miniconda，然后用 conda-forge 创建 SageMath 环境？

只有用户明确同意后，才能按 `references/install_sagemath.md` 的 Miniconda 流程安装。若用户不同意，不要安装 Miniconda；macOS 用户可以再询问是否改用 SageMath App 二进制版本。

## 参考文档查询流程

完整 SageMath 文本文档位于 `references/api/`。这些文件保留来源参考文档树中的 `.txt` 文件，同时移除了 Sage REPL 输入块和 prompt 行，保留 Python doctest 风格内容。文件按顶层领域组织，例如 `rings`、`groups`、`polynomial_rings`、`matrices`、`number_fields`、`graphs`、`manifolds`、`calculus` 等。

可使用以下生成文件导航：

- `references/domain_index.md`：紧凑的领域目录。
- `references/domain_index.json`：机器可读领域目录。
- `references/reference_manifest.jsonl`：每个参考文档文件一条元数据记录。

处理问题时按以下流程：

1. 先分析用户给出的数学内容，判断需要哪些数学对象、算法和操作。
2. 将分析结果转成一个或多个简洁的英文 query。query 应使用数学名词、已知的 SageMath 风格对象名、构造器名、方法名或操作名。用 `scripts/sage_ref_search.py` 搜索内置参考文档：

```bash
python3 scripts/sage_ref_search.py "multivariate polynomial ideal groebner basis quotient" --examples
```

3. 如果第一次 query 太宽或没找到正确 API，根据返回结果中的标题、符号、方法名和错误术语继续改写英文 query。优先发起新的全局 query，不要手选领域过滤器。
4. 打开返回的 `references/api/...` 文件，检查准确的构造器、方法、输入参数、警告和 Python 示例：

```bash
python3 scripts/sage_ref_search.py --show references/api/polynomial_rings/rings/polynomial/multi_polynomial_ideal.txt --pattern groebner
```

如果实际返回路径不同，使用实际返回路径。许多文件以 `.txt` 结尾，不要凭记忆假设路径。

5. 按文档中的 Python 调用约定编写启用 SageMath 的 Python 代码。显式构造父环、域、矩阵空间等对象，不要依赖隐式强制转换。
6. 用 `scripts/sagemath_runner.py` 执行并验证代码：

```bash
python3 scripts/sagemath_runner.py /path/to/your_script.py
```

如果执行失败，把错误信息连同相关构造器或方法名一起搜索，重读参考文档，修改代码后重新运行。

## 输出标准

回答用户时：

- 在重要处说明依赖了哪个 SageMath API 或参考文档文件。
- 给出可执行的 Python 代码，而不是 Sage prompt transcript。
- 包含真实运行得到的输出；如果无法运行，明确说明。
- 计算完成后，把结果翻译回数学语言解释。

## 禁止行为

- 不要加载大段无关参考文档文件。先使用目录、聚焦的英文搜索和 `--show --pattern` 检查。
- 不要在没有文档证据时跨领域套 API。例如，不要因为名字相似就用微积分 API 解决环论任务。
- 不要悄悄退化成纯 Python 近似来替代精确 SageMath 任务。如果 SageMath 不可用，应明确说明并在安装前询问用户。
- 不要信任失败或部分完成的计算。修复代码后重新运行，并报告最终验证结果。

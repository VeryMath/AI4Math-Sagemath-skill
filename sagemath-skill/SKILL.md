---
name: sagemath-skill
description: Use SageMath as a Python package for exact symbolic and mathematical computation, with a bundled full-text SageMath reference manual and search workflow. Use when a task needs SageMath APIs for algebra, number theory, combinatorics, polynomial rings, matrices, calculus, graphs, topology, geometry, coding theory, cryptography, manifolds, modular forms, or any nontrivial exact mathematical computation where the agent must look up correct SageMath constructors, methods, examples, or calling conventions before writing and validating code.
---

# SageMath Skill

## Core Rules

Always treat SageMath as a Python package. This preserves the original SageMath skill contract. Prefer the Sage Python namespace; most reference examples use:

```python
from sage.all import *
```

If the active environment exposes `sageall` instead of `sage.all`, use `from sageall import *` and keep the rest of the workflow unchanged.

Do not write code that depends on Sage notebook/preparser-only syntax such as `R.<x> = PolynomialRing(QQ)` unless the user explicitly asks for Sage REPL syntax. Prefer the Python examples in the reference files, for example:

```python
R = PolynomialRing(QQ, names=("x",))
(x,) = R._first_ngens(1)
```

Never invent SageMath APIs from memory. Locate the relevant reference file first, read the exact constructor or method signature, adapt the documented Python example, then execute the code.

## Reference Layout

The full SageMath text reference is bundled in `references/api/`, preserving every `.txt` file from the source reference tree. The files are organized by top-level domain such as `rings`, `groups`, `polynomial_rings`, `matrices`, `number_fields`, `graphs`, `manifolds`, and `calculus`.

Use these generated navigation files:

- `references/domain_guide.md`: task-to-domain routing table and file naming hints.
- `references/domain_index.md`: generated compact domain catalog.
- `references/domain_index.json`: machine-readable domain catalog.
- `references/reference_manifest.jsonl`: one metadata record per bundled reference file.

## Lookup Workflow

1. Classify the mathematical task. If the domain is not obvious, read `references/domain_guide.md`.
2. Search the bundled reference with `scripts/sage_ref_search.py`. Start with domain-limited search when possible:

```bash
python3 scripts/sage_ref_search.py "Groebner basis ideal quotient" --domain polynomial_rings --examples
```

3. Open the returned `references/api/...` file and inspect the exact constructor, method, input parameters, warnings, and Python examples:

```bash
python3 scripts/sage_ref_search.py --show references/api/polynomial_rings/rings/polynomial/multi_polynomial_ideal.txt --pattern groebner
```

If the exact returned path differs, use that returned path. Many files end in `.txt`; do not assume a path by memory.

4. Write SageMath-enabled Python code using the documented Python calling convention. Use explicit constructors and parent rings/fields rather than relying on hidden coercions.
5. Execute and verify the code with `scripts/sagemath_runner.py`:

```bash
python3 scripts/sagemath_runner.py /path/to/your_script.py
```

If execution fails, search the error terms together with the constructor or method name, reread the reference, and revise the code.

## Installation Check

Before running SageMath code, check whether SageMath is available as a Python package. Prefer an existing conda environment named `sage_env`; try the `sage.all` probe first and the `sageall` probe if needed:

```bash
conda env list
conda activate sage_env
conda list sagemath
python -c "from sage.all import *; print(factor(2024))"
python -c "from sageall import *; print(factor(2024))"
```

If no environment contains SageMath, ask the user before installing. For installation guidance, read `references/install_sagemath.md`.

## Search Tactics

Use concrete mathematical nouns, constructor names, and operation names. Good queries include:

- `finite field polynomial factorization`
- `matrix smith form integer`
- `number field class group`
- `elliptic curve rational points`
- `graph chromatic polynomial`
- `simplicial complex homology`
- `symbolic integrate differential equation`

When search is broad, restrict with `--domain`. When a file is promising but long, inspect only a method or term:

```bash
python3 scripts/sage_ref_search.py --show references/api/graphs/graphs/graph.txt --pattern chromatic_polynomial --context 5
```

Read `index.txt` for unfamiliar domains, `constructor.txt` for public factories, `all.txt` for exposed names, `*_element.txt` for element methods, and `*_morphism.txt` or `homset.txt` for maps and homomorphisms.

## Output Standards

When answering the user:

- State which SageMath API or reference file you relied on when it matters.
- Provide executable Python code, not Sage prompt transcripts.
- Include the verified output or clearly say if execution was not possible.
- Translate results into mathematical language after the computation.

## Prohibited Behavior

- Do not load large unrelated reference files. Use the domain guide and search script first.
- Do not cross domains without evidence from the docs; for example, do not solve a ring-theory task using calculus APIs because a name happens to match.
- Do not silently fall back to pure Python approximations for exact SageMath tasks. If SageMath is unavailable, say so and ask before installation.
- Do not trust a failed or partial computation. Rerun after fixing the code and report the final verified result.

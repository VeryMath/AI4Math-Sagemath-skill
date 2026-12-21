# Exact verification and counting

## symbolic-verification

State the coefficient ring, characteristic, variables and exclusions. Keep original denominators before reduction. In a polynomial domain compare the cross products exactly. For a quotient prove ideal membership or report the unreduced remainder. A nonzero polynomial over a finite field can still vanish as a function. Give an admissible witness before refuting a pointwise claim. For radicals, logs or inequalities keep branch and sign conditions.

> Verify (x²−1)/(x−1)=x+1 over the rationals, including the status of x=1.

The residual polynomial vanishes. The original left side is undefined at 1. The candidate x−1 fails at zero.

## combinatorial-enumeration

Define labels, order, multiplicities and equivalence. Use a canonical representative or an explicit orbit argument before deduplication. Estimate size before enumerating, stop at the user's bound and record truncation. Check every representative against the defining constraints. Cross-check a count via a different recurrence or generating function. Include the empty object.

> Enumerate unordered positive integer partitions of 5, then count ordered compositions independently.

There are 7 partitions and 16 compositions. The check expands the truncated product of geometric series and compares with the Sage iterator. Counting by cut positions gives the composition total. Both counts at zero are one.

## 中文示例

> 在有理数域验证 (x²−1)/(x−1)=x+1，指出约分会遗漏哪个输入。再分别列举将 5 写成正整数之和时计入顺序和忽略顺序的结果。

原式在 1 处无定义。按部件从大到小排列且忽略顺序时有 7 种，区分顺序时有 16 种。用生成函数系数复核前者，用四个间隔的切法复核后者。使用 SageMath 的 Python 环境，在技能目录执行以下命令。

```bash
python3 scripts/sagemath_runner.py scripts/exact_checks.py
```

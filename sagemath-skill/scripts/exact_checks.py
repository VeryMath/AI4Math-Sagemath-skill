from sage.all import Compositions, Partitions, PolynomialRing, QQ, ZZ


def rational_certificate(p, q, r, s):
    if not q or not s:
        raise ValueError("Zero denominator polynomial")
    return p*s - r*q, q*s


def counts(n):
    if n not in ZZ or not 0 <= n <= 15:
        raise ValueError("This exhaustive example covers 0 through 15")
    ring = PolynomialRing(ZZ, "z")
    z = ring.gen()
    series = ring.one()
    for k in range(1, n+1):
        factor = sum(z**j for j in range(0, n+1, k))
        series = (series * factor).truncate(n+1)
    parts = [tuple(p) for p in Partitions(n)]
    if any(sum(p) != n or any(i <= 0 for i in p) or
           list(p) != sorted(p, reverse=True) for p in parts):
        raise ArithmeticError("Invalid partition")
    if len(set(parts)) != len(parts) or len(parts) != series[n]:
        raise ArithmeticError("Multiplicity or coefficient mismatch")
    ordered = sum(1 for _ in Compositions(n))
    if ordered != (2**(n-1) if n else 1):
        raise ArithmeticError("Cut count mismatch")
    return parts, ordered


if __name__ == "__main__":
    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    residual, excluded = rational_certificate(x**2-1, x-1, x+1, ring.one())
    assert not residual and excluded(1) == 0
    wrong, domain = rational_certificate(x**2-1, x-1, x-1, ring.one())
    assert wrong(0) != 0 and domain(0) != 0
    assert counts(0) == ([()], 1)
    partitions, ordered = counts(5)
    assert (len(partitions), ordered) == (7, 16)
    print("residual", residual, "nonzero denominator required", excluded)
    print(partitions, ordered)

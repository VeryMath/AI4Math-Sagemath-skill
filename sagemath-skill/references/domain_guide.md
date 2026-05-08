# SageMath Domain Guide

Use this guide to choose the first search domain before opening full reference files.
For exact API signatures, search `references/reference_manifest.jsonl` with
`scripts/sage_ref_search.py`, then read the returned file under `references/api/`.

| User task or keywords | First domain | Also check | Avoid as first choice |
| --- | --- | --- | --- |
| groups, permutation groups, matrix groups, free groups, finitely presented groups | `groups` | `algebras`, `combinat` | `rings` |
| rings, ideals, quotient rings, fraction fields, ring homomorphisms | `rings` | `polynomial_rings`, `finite_rings` | `calculus` |
| fields, finite fields, standard rings, coercions | `rings_standard` | `finite_rings`, `rings`, `coercion` | `rings_numerical` |
| polynomial rings, multivariate polynomials, Groebner bases, roots over rings | `polynomial_rings` | `rings`, `power_series` | `functions` |
| noncommutative/skew/Ore polynomials | `noncommutative_polynomial_rings` | `oremodules`, `algebras` | `polynomial_rings` |
| matrices, eigenvalues, Hermite/Smith normal form, matrix spaces | `matrices` | `modules`, `rings_numerical` | `tensor_free_modules` |
| modules, free modules, submodules, vector spaces over rings | `modules` | `tensor_free_modules`, `matrices` | `manifolds` |
| tensors over free modules, tensor products, alternating forms | `tensor_free_modules` | `modules`, `manifolds` | `matrices` |
| symbolic calculus, differentiation, integration, limits, ODEs | `calculus` | `functions`, `rings` | `numerical` |
| special functions, Bessel, hypergeometric, orthogonal polynomials | `functions` | `calculus` | `polynomial_rings` |
| numerical optimization, linear programming, numerical solvers | `numerical` | `rings_numerical`, `stats` | `calculus` |
| number fields, class groups, Galois groups, units, ideals | `number_fields` | `rings_standard`, `function_fields` | `rings_numerical` |
| p-adics, valuations, local fields, Witt vectors | `padics` | `valuations`, `rings` | `rings_numerical` |
| modular forms, Hecke operators, modular symbols | `modfrm` | `modsym`, `hecke`, `arithgroup` | `calculus` |
| elliptic curves, arithmetic curves, hyperelliptic/genus 2 curves | `arithmetic_curves` | `curves`, `schemes`, `lfunctions` | `number_fields` |
| algebraic geometry, schemes, affine/projective spaces, morphisms | `schemes` | `curves`, `arithmetic_curves` | `plotting` |
| curves, conics, plane/projective/affine curves | `curves` | `schemes`, `arithmetic_curves` | `graphs` |
| function fields, divisors, Riemann-Roch, places | `function_fields` | `curves`, `number_fields` | `functions` |
| quadratic forms, lattices, genus symbols | `quadratic_forms` | `modules`, `number_fields` | `matrices` |
| combinatorics, partitions, tableaux, symmetric functions, crystals | `combinat` | `algebras`, `graphs` | `calculus` |
| graphs, digraphs, coloring, matching, spanning trees, graph generators | `graphs` | `combinat`, `matroids` | `topology` |
| matroids, linear/graphic matroids, matroid invariants | `matroids` | `graphs`, `combinat` | `modules` |
| coding theory, linear/cyclic codes, bounds, decoders | `coding` | `finite_rings`, `cryptography` | `graphs` |
| cryptography, ciphers, LWE, S-boxes, stream ciphers | `cryptography` | `coding`, `finite_rings` | `number_fields` |
| topology, simplicial/cubical/delta complexes, homology | `topology` | `homology`, `categories` | `manifolds` |
| homological algebra, chain complexes, resolutions | `homology` | `resolutions`, `topology` | `calculus` |
| manifolds, charts, tensor fields, differential forms | `manifolds` | `riemannian_geometry`, `tensor_free_modules` | `calculus` |
| Riemannian geometry, metrics, connections, curvature | `riemannian_geometry` | `manifolds`, `euclidean_spaces` | `topology` |
| Euclidean spaces, vector calculus in Euclidean coordinates | `euclidean_spaces` | `manifolds`, `calculus` | `matrices` |
| polyhedra, cones, fans, lattice polytopes, hyperplane arrangements | `discrete_geometry` | `combinat`, `topology` | `plot3d` |
| knots, links, braid-related invariants | `knots` | `algebras`, `topology` | `graphs` |
| quivers, path algebras, representation-oriented constructions | `quivers` | `algebras`, `modules` | `graphs` |
| probability distributions, random variables | `probability` | `stats`, `numerical` | `calculus` |
| statistics, time series, statistical distributions | `stats` | `probability`, `numerical` | `rings` |
| plotting, graphics objects, 2D plots | `plotting` | `plot3d`, `calculus` | `graphs` |
| 3D plotting, implicit/list/parametric 3D plots | `plot3d` | `plotting`, `manifolds` | `discrete_geometry` |
| dynamical systems, cellular automata, complex dynamics | `dynamics` | `arithmetic_curves`, `calculus` | `graphs` |
| game theory, normal form games, equilibria | `game_theory` | `numerical` | `games` |
| Sudoku and recreational game objects | `games` | `combinat` | `game_theory` |
| SAT, Boolean formulas, logic | `sat` | `logic`, `sets` | `calculus` |
| categories, parents, coercion, generic structure internals | `categories` | `structure`, `coercion` | domain-specific APIs |
| interfaces to GAP, PARI, Singular, Maxima, Magma, R | `interfaces` | `libs`, target domain | hand-written shell calls |

## File Naming Hints

- `index.txt`: domain overview; read first when the domain is unfamiliar.
- `all.txt`: import/catalog aggregator; useful for constructors and public names.
- `constructor.txt`: user-facing factory functions.
- `*_element.txt`: element methods after a parent object has been constructed.
- `*_morphism.txt`, `homset.txt`: maps, homomorphisms, coercions, and Hom spaces.
- `*_generic.txt`, `base.txt`: shared base classes; avoid using these as public APIs unless the docs say to.
- `genindex-all.txt` and `search.txt`: broad generated indexes; use them when script search gives too many narrow hits.

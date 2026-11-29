# FCA results baseline

Pre-update snapshot of commit `fbfd80e31201232f4d0a81ca573b45428047a293`. The results use the project's six stored CSVs, with their original bytes and current analysis labels. For Peyer, the shared-evidence rows are E1–E17 in each stored matrix. The full contexts include each account's hypothesis rows as well.

## Results

| Context | Rows × attributes | Incidences | Density | Evidence rows covered | Concepts | Height (nodes) | Width | Attribute entropy (bits) | Extent entropy (bits) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Oxygen | 8 × 6 | 19 | 0.3958 | 8/8 | 11 | 5 | 4 | 4.664 | 2.941 |
| Phlogiston | 8 × 6 | 8 | 0.1667 | 3/8 | 6 | 4 | 3 | 3.797 | 1.700 |
| Peyer guilt, full | 25 × 8 | 14 | 0.0700 | 11/17 | 10 | 3 | 8 | 2.551 | 1.805 |
| Peyer innocence, full | 26 × 9 | 15 | 0.0641 | 14/17 | 11 | 3 | 9 | 3.022 | 2.066 |
| Peyer guilt, shared evidence | 17 × 8 | 11 | 0.0809 | 11/17 | 10 | 3 | 8 | 3.046 | 2.040 |
| Peyer innocence, shared evidence | 17 × 9 | 14 | 0.0915 | 14/17 | 11 | 3 | 9 | 3.854 | 2.366 |
| Toy good | 10 × 1 | 10 | 1.0000 | 10/10 | 1 | 1 | 1 | 0.000 | 0.000 |
| Toy bad | 10 × 10 | 10 | 0.1000 | 10/10 | 12 | 3 | 10 | 4.690 | 2.661 |

[Full-precision metrics](metrics.csv) include both height conventions, cover-edge counts, and coverage across all rows. Density divides the number of 1s by the number of matrix entries. Coverage counts rows with at least one 1. Height counts the nodes in a longest chain, and width counts the concepts in a largest antichain. Attribute entropy sums the marginal binary entropies of the columns. Extent entropy normalizes extent sizes to sum to one before taking entropy, so an object in multiple extents contributes once per membership. [Concepts](concepts.csv) list extents and intents, and [cover edges](cover_edges.csv) point from the smaller to the larger extent.

## Comparison with the writeup

| Stored context | Saved attribute entropy (bits) | Recalculated (bits) |
| --- | ---: | ---: |
| Oxygen | 7.40 | 4.664 |
| Phlogiston | 2.92 | 3.797 |
| Peyer guilt, full | 7.61 | 2.551 |
| Peyer innocence, full | 7.55 | 3.022 |

The original R calculation reproduces the four saved values. In this environment, fcaR exposes the incidence matrix with attributes as rows and objects as columns. The original function reads the columns as attributes, so its result is the sum of binary entropies across the objects. For oxygen, 7.40 exceeds the six-bit maximum for the intended attribute entropy. Concept counts, rounded densities, and rounded extent entropies agree with the reference values for the four written-up contexts. The clean notebook rerun reproduces all 16 saved numbers at their displayed precision. The attribute-based calculation reverses the saved Peyer attribute-entropy order. [Numeric comparison](writeup-comparison.csv) · [Saved active notebook](writeup/active-as-saved.ipynb) · [Saved active MyST PDF](writeup/active-myst-as-saved.pdf) · [Saved early MyST PDF](writeup/early-myst-as-saved.pdf)

- **Combustion.** The manuscript's two printed matrices match the stored CSVs. Its reported concept counts (11 and 6) and example extents and intents reproduce. The historical figures and fresh Graphviz figures show the same visible node labels and connections. Under the manuscript's extent-inclusion order, the full extent is the top and the smallest extent is the bottom. The manuscript and notebook reverse these names in the prose. On these stored matrices, oxygen is higher on all the descriptors the manuscript compares. [Manuscript PDF, pp. 2–5](writeup/FCA-manuscript-as-saved.pdf) · [Fresh Graphviz figures](figures/graphviz)
- **Peyer.** Innocence covers three more shared evidence rows, has one more concept, and has higher attribute and extent entropy in both scopes. Height ties. Full-context density is higher for guilt, and shared-evidence density is higher for innocence. Both full lattices have height 3 and all their intermediate concepts are incomparable, as described by the notebook. Thagard's ECHO run favored guilt overall (§6.2). FCA here summarizes incidence structure and omits the contradiction and joint-premise structure used by ECHO. [Saved active notebook](writeup/active-as-saved.ipynb) · [Thagard (1989), §6.2](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)
- **Toy contexts.** Both cover every row. The denser context has 1 formal concept and the sparser context has 12. With fcaR 2.1.0, the original R run reported size 10 and extent entropy 3.322 bits for the all-ones context because its stored extent array was 1 × 10 and its intent array was 1 × 1. The reference enumeration gives one concept containing every object, with extent entropy 0. These runs contradict the manuscript's general claims about greater density yielding larger lattices and more concepts implying that more objects are explained. [Metrics](metrics.csv) · [Manuscript PDF, p. 5](writeup/FCA-manuscript-as-saved.pdf)
- **Other saved artifacts.** The early notebook retains a file-open error from a Downloads path, and its historical PDF prints the Downloads paths. The slide-practice notebook leads with a Peyer heading over an oxygen/phlogiston code cell. [Saved early notebook](writeup/early-as-saved.ipynb) · [Saved checklist](writeup/TODO.md)

All four lattice plots were regenerated from the active notebook. The current R plotting defaults bunch some labels in the phlogiston and innocence figures. The concept and edge CSVs provide the exact memberships and connections. [Rerun notebook](writeup/active-rerun.ipynb) ? [Rerun plots](figures/notebook)

## Stored encoding and relation utilities

- The stored oxygen matrix differs from the relation list and Thagard's Table 2 at E2 (adds OH1, OH3 and OH4), E5 (OH6 substitutes for OH5), and E8 (omits OH1). The phlogiston matrix agrees with the relation list and Table 2.
- The guilt matrix stores G1 → G1 where Table 8 lists G1 → G2. The innocence matrix stores I1 → E15 where Table 8 has I1 and E15 jointly explaining E14. The stored labels I5–I9 correspond by the recorded pattern to source labels I4A and I5–I8. The CSVs and tables here retain the original project labels and incidences. [Input IDs and checksums](inputs.csv) · [Thagard (1989), Tables 2, 7 and 8](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)
- The full relation printer drops entries from both built-in matrices. Its nonzero mode fails with an index error for both examples and a value error for an empty relation. An empty target writes into the last column, and a multiple target can construct a relation and fail when the matrix is built. With the same two-hypothesis domain and two-target codomain, the singleton scores 0.25 and the joint explanation scores 0.50. A pair present with both signs prints as positive. The 20-element example printed 20,971,520 pairs in the default mode. Nonzero mode printed 12 marked pairs and still iterated over all candidates. [Observed values](logs/relation_observations.json) · [Output excerpts](logs/relation_output_examples.txt)

## Comparing a later run

1. Compare raw input hashes and ID mappings first. With unchanged incidence matrices, expect the same extents, intents, cover edges and metrics apart from floating-point rounding. Match semantic labels and sets because each export can number the same concepts differently.
2. For source-derived contexts, compare each in parallel with its stored-matrix baseline and account for each changed incidence. Compare Peyer density within the same row scope. Check membership and coverage by evidence ID, since moving a 1 can preserve aggregate counts.
3. Judge changes to reporting and relation utilities against their stated definitions and the probes above. For example, a joint explanation and singleton with the same target in the same domain and codomain should receive the same total credit after the planned normalization. Check figure labels and topology against the corresponding concept and edge lists.

## How the baseline was produced

See [run details](reproduce/README.md) for environment, commands, and what each output records. The [SHA-256 manifest](SHA256SUMS.txt) covers the archive payload.


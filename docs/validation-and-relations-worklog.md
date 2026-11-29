# Work log: TODO §3 (validate results, revise writeup) and §4 (relation utilities, regression checks)

Roles: Claude (planner, reviewer, and sole author of the writeup revision) and Codex (implementer of code tasks). Stored CSVs stay unchanged. The scope is gentle fixes within the existing layout. Items that would mean large new work are recorded as skipped.

## Verification before changes (Claude, 2026-11-29)

Independent R recomputation (`fcaR 2.1.0`, baseline library at `/tmp/usra-baseline-fbfd80e/r-library`), using the matrix in objects × attributes orientation. Python probes of `relations.py` / `updated_relations.py`.

| TODO | Claim | Result |
| --- | --- | --- |
| 3a | Attribute entropies: OH 4.664, PH 3.797, G 2.551, I 3.022; saved 7.40 exceeds the 6-bit max | Confirmed. **Root cause:** fcaR exposes `context$I` as attributes × objects (6×8 for oxygen). `attribute_entropy()` reads `nrow`/`colnames` of it, so it sums binary entropies over *objects*. That one cause reproduces all four saved values (7.40, 2.92, 7.61, 7.55). Extent entropy is unaffected (the wrong `n` cancels in normalization). |
| 3b | Peyer coverage 11/17 vs 14/17; density 0.070 vs 0.064 (full), 0.081 vs 0.092 (shared) | Confirmed: 0.0700 / 0.0641 full, 0.0809 / 0.0915 shared rows. Direction reverses between scopes. |
| 3c | Toy contexts both cover 10/10 with 1 vs 12 concepts | Confirmed (12 for toy_bad). **New finding:** fcaR reports 10 concepts (extent entropy 3.322) for the one-column toy_good context; the correct lattice has a single concept ({E1..E10}, {G1}), extent entropy 0. Concept counts need an independent cross-check. |
| 3d | Manuscript lacks representation limits | Confirmed: the manuscript does not mention joint vs. separate explanations or contradictions. |
| 3e | Oxygen description missing; top/bottom swapped | Confirmed: `FCA_paper.tex:67` is empty. `:135` and notebook cell 6 call the full extent "bottom". `test_lattice.r:46` calls the max extent "bottom". Also: the printed `I_O` listing in the manuscript is the stored matrix (OH6 for E5, no OH1 for E8). |
| 4a | `printRelationMatrix()` broken | Confirmed: full mode prints 0 of 8 column headers; nonzero mode raises IndexError; an empty relation fails. Columns are filtered by `non_zero_rows`. |
| 4b | Empty target writes to the last column | Confirmed: `("H1","()")` sets column −1. Multiple targets raise IndexError only at matrix build. |
| 4c | Joint credit not divided | Confirmed: singleton 0.25, joint (H1,H2)→E1 0.50 (`/ 1` in place of `/ number_of_cohypotheses`). |
| 4d | Both-sign pairs, unstable order, 20M pairs | Confirmed: both-sign pair silently prints `1`; `set(subset)` ordering is hash-dependent. Baseline log: 20,971,520 pairs in default mode. |
| 4e | Diagnostics print only | Confirmed. |

## Plan (Claude)

Codex task A (Python, `codes/relations.py`, `codes/updated_relations.py`, new `codes/test_relations.py`): 4a–4d plus their regression checks (stdlib `unittest`).

Codex task B (R): new `codes/fca_metrics.r` with a BOM-aware validating loader, oriented attribute entropy with a [0, |M|] bound check, extent entropy, density, evidence coverage, and an independent concept enumerator used to cross-check fcaR. `codes/fca.r` sources it and prints one labeled metrics table (six contexts plus the two Peyer shared-row scopes). `test_fca.r` and `test_lattice.r` become `stopifnot` checks, and the lattice diagnostic is relabelled (full extent = top).

Claude: review both tasks, rerun the checks, then revise `FCA_paper/FCA_paper.tex`, the notebook markdown, and the `getScore` listing in `code_document/document.tex`. Add the check commands to the README, then tick the TODO.

Deliberately out of scope (other TODO sections): notebook code and outputs (2d/2e), Python loader and notebook loaders (2b), `hasseDiagram` removal (2c), the metrics export file with input version (2d), and figure regeneration (2f).

## Progress

- [x] Verify issues (Claude)
- [x] Task A: relation utilities + Python checks (Codex)
- [x] Task B: R loader/metrics/checks (Codex)
- [x] Review A (Claude)
- [x] Review B (Claude)
- [x] Writeup revision (Claude)
- [x] README check commands, TODO ticks (Claude)

## Task A (Codex, 2026-11-29)

`codes/relations.py`: `Relation` resolves each target to one zero-based column (`target_columns`). Empty, multiple, or unknown targets raise `ValueError`; parenthesized singletons such as `(E1)` are still accepted. `printRelationMatrix` selects rows and columns independently (nonzero mode uses `non_zero_rows`/`non_zero_cols`, sorted) and handles an empty relation. `getScore` divides joint credit by the number of members. Removed the unused `pickle` import. `codes/updated_relations.py`: one lookup; both-sign pairs and unknown subset members raise `ValueError`; members print sorted; `skip_zeros=True` emits the recorded pairs directly; `__main__` uses it. New `codes/test_relations.py` (13 unittest cases). Codex reported 13/13 OK from the repo root and from `codes/`.

## Review A (Claude, 2026-11-29)

- Read the full diff. Reran the tests from both directories (13 OK) and my own pre-change probes: the three target errors fire, `("H1","E2")` → column 1; singleton and joint both score 0.25. Nonzero printing of the built-in explanation (9 rows × 8 columns, values as Table 2) and contradiction (H3–H9, H5–H12) are correct, and the empty relation prints in both modes.
- Signed printer: the built-in example prints 12 lines in 0.2 s (was 20,971,520 lines). Output is byte-identical under `PYTHONHASHSEED=1` and `2`. The both-sign pair raises.
- Nit (accepted): in nonzero mode a pair whose target is not in `list_of_strings` is skipped silently rather than raising. That matches the default mode, which never visits it either.
- Writeup side (Claude): updated the `getScore` listing and the credit sentence in `code_document/document.tex`. Not rebuilt; it needs `-shell-escape` for minted.

## Outcome

TODO 3a–3e and 4a–4e are done within the scope above. Open items handed on: 2a (migration list for the two new files), 2b (Python and notebook loaders), 2d (metrics export file with input version and width), 2e (notebook rerun to replace the stale printed entropies), and 2f (figures and the committed PDF).

## Task B (Codex, 2026-11-29)

New `codes/fca_metrics.r`: `read_context` (BOM-aware; file-named errors for dimensions, missing, nonbinary), `attribute_entropy` (columns of the objects × attributes matrix, `[0, |M|]` bound), `enumerate_concepts` (closure of every attribute subset), `cover_edges`, `lattice_height`, `context_density`, `evidence_coverage`, `extent_entropy`, `context_metrics`. `codes/fca.r` sources it, loads all six files through `read_context`, drops the old entropy functions and trailing prints, and prints one metrics table (8 rows), with a note where fcaR's count differs. `test_fca.r` and `test_lattice.r` are now `stopifnot` checks ending in `PASS`. The lattice check labels the full extent as top. The Codex relay lost the final report; one of its file applications was reported as failed, so I reviewed every changed file directly.

## Review B (Claude, 2026-11-29)

- Read `fca_metrics.r` in full. The empty-extent concept is handled (intent = all attributes); the cover test uses a two-step path; the height recursion walks extents in size order. `test_fca.r` also asserts fcaR's transposed `I`, which pins the 3a root cause.
- Reran `Rscript codes/fca.r`, `codes/test_fca.r`, `codes/test_lattice.r` (exit 0, PASS), and `test_fca.r` under `LC_ALL=C` (PASS, BOM path). The printed table matches my independent values and `results_baseline/metrics.csv` for all 8 rows. The only fcaR note is toy_good (10 vs. 1).
- Width is not in the R table; the manuscript's widths come from `results_baseline/metrics.csv` and my own antichain count (they agree). Exporting width belongs to 2d.
- **For 2a:** `reorganize.py` moves `fca.r` and the R tests but not `fca_metrics.r` or `test_relations.py`. After migration, their `source()`/import paths would break. The migration list needs those two entries and path updates. Left for 2a.

## Writeup revision (Claude, 2026-11-29)

`FCA_paper/FCA_paper.tex` (original text kept as the baseline):
- 3e: filled in the oxygen-context bullet; noted that the stored oxygen matrix differs from Table 2 (E2, E5, E8) and what changes under the projection (the {E5,E8}/{OH6} concept disappears; 10 concepts). Top = full extent, bottom = empty extent for both lattices. Uniform IDs ({E2,E4}, {E1,...,E7}). Removed the stray `\textsuperscript{9}`.
- 3d: new subsection "What the contexts encode": hypothesis participation only; joint and separate explanations give the same row; contradictions, data priority, and simplicity are omitted. Historical cases are worked examples and the toys are metric checks. Comparisons are descriptive.
- 3c: added an evidence-coverage bullet. Lattice size no longer stands in for explained objects. The density claim is now limited to the observed examples. Attribute entropy is defined as a sum of marginal entropies in `[0, |M|]`, reported next to `|M|`. Extent entropy is defined with weights proportional to extent sizes and memberships counted once each. Height counts nodes. Added a metrics table (stored contexts, oxygen Table 2, Peyer full and shared, toys) and toy-context paragraph (with the fcaR note).
- 3b: Peyer paragraph reports both scopes, with the direction of each descriptor, and quotes Thagard (ECHO favours guilt).
- Closing argument: kept the author's "I argue..." paragraph and revised it to combine coverage with hypothesis organization. Lattice size or attribute entropy alone is ruled out by the toys, and the closing paragraph now says contradictions are needed before comparing with ECHO.
- Compiles with pdflatex (output in scratchpad; the committed PDF was not rebuilt; figures are 2f).

`Writeup/fca.ipynb`, markdown cells only (outputs untouched, regeneration is 2e): the same encoding note, the limits paragraph, top/bottom, metric definitions, OH vs. PH numbers, a note that the printed attribute entropies (7.40, 2.92, 7.61, 7.55) are stale and why, the Peyer intro (ECHO favours guilt), and the Peyer table with directions in place of "very close in all metrics".

## Comparison with `results_baseline/` (Claude, 2026-11-29)

Inputs: `sha256sum -c data/raw/SHA256SUMS` OK for all six files. Compared current output (`codes/fca_metrics.r`) with the baseline as label sets, not concept numbers.

- **Against the baseline reference values** (`metrics.csv`, `concepts.csv`, `cover_edges.csv`): identical for all 8 context/scope rows. Every extent/intent pair, every cover edge, coverage, height, density, and both entropies match (max absolute difference 0).
- **Against the baseline's legacy outputs** (`r_metrics.csv`, saved notebook): attribute entropy changes in every context except the toys (OH 7.405 → 4.664, PH 2.918 → 3.797, G 7.610 → 2.551, I 7.549 → 3.022; shared scopes 5.979 → 3.046 and 7.046 → 3.854), because the legacy function summed over objects. toy_good: fcaR 10 concepts / extent entropy 3.322 → 1 / 0. Everything else is unchanged.
- **Interpretive effect:** OH > PH on every descriptor before and after. Peyer attribute entropy reverses (legacy guilt > innocence; corrected innocence > guilt in both scopes).
- **Relation utilities against the probes in `logs/relation_observations.json`:** built-in explanation score 2.083 → 0.833 (old total credit = sum of explanation sizes, 25/12; new = one credit per explanation, 10/12). Contradiction score 0.028 unchanged (singletons only). The singleton and joint scores are now 0.25 and 0.25 (were 0.25 and 0.50). The printers' failures and the 20,971,520-line output are gone. No writeup quotes a `getScore` value.
- **Verdict:** the update is preferable. It changes only values that the baseline had already identified as wrong, and it reproduces every value the baseline marked as correct. Residual inconsistency: the notebook's printed cell outputs remain legacy values until 2e.

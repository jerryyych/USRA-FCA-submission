# FCA project presentation checklist

The research scope is complete. This checklist uses the existing cases, source tables, and toy contexts to make the project easier to run, check, and present. The writeup should describe what formal concept analysis (FCA) shows about these encodings and state the limits of the coherence interpretation.

## 1. Establish the input encodings

### 1a. Preserve and document the raw inputs

- [x] Preserve the six original files in `data/raw/` byte for byte. Include them in the reproducible project snapshot with SHA-256 checksums, dimensions, and a short source note. Record which cases come from Thagard and which are toy examples. Add row and column ID maps because the CSVs are headerless.

### 1b. Reconcile the oxygen matrix

- [x] Reconcile the oxygen matrix with the relation list and Thagard's Table 2. The stored matrix adds OH1/OH3/OH4 for E2, uses OH6 in place of OH5 for E5, and omits OH1 for E8. Document the reason for any intentional coding choice. Generate a separately labeled source-derived matrix and record how the counts change. The stored matrix gives 11 concepts and 8/8 evidence rows covered. The Table 2 projection gives 10 concepts and 7/8 covered. The phlogiston projection matches its stored matrix. [Relation list](codes/relations.py#L154) · [Thagard, Table 2](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)

### 1c. Reconcile the Peyer matrices

- [x] Reconcile the Peyer matrices with Tables 7 and 8. Check the guilt self-link G1 → G1 against the published G1 → G2 link. Map the innocence columns to their source IDs, including I4A, and check the link stored as I1 → E15. The published explanation uses I1 and E15 jointly to explain E14. Record how the binary projection handles the evidence premise and keep any derived matrix separate from the original. [Peyer inputs](codes/fca.r#L48) · [Thagard, Tables 7 and 8](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)

## 2. Set up the environment and analysis

### 2c. Record versions and lock dependencies

- [ ] Record the Python and R versions and lock the analysis dependencies. Include the Python `concepts` and NumPy packages, Graphviz `dot`, `fcaR`, Jupyter and IRkernel, and the plotting dependencies used by the pinned R version. Record MyST, LaTeX, and Biber if the release includes the corresponding builds. Remove the unused `hasseDiagram` import from the compute-only script and keep any required plotting dependencies in the plotting workflow. [Dependency list](README.md#L20) · [Plotting guide](https://concepts.readthedocs.io/en/stable/)

### 2a (setup). Update the README commands and data paths

- [ ] Update the README commands to match the released layout. The current commands expect migrated paths, while the scripts still live under `codes/` in this checkout. Replace the dependency on `reorganize.py` as a root marker with a documented data-directory argument or a stable tracked marker. [README](README.md#L16) · [Python path lookup](codes/fca.py#L25) · [R path lookup](codes/fca.r#L4)

### 2b. Unify CSV loading and validation

- [ ] Use one R input loader in the script and notebooks. Read the CSVs with `fileEncoding = "UTF-8-BOM"` and fail with a file-specific error for unexpected dimensions, missing or nonbinary values, or mismatched IDs. The default reader imported the first column of all six files as character on the review machine. Use the same ID maps and validation rules in Python. [R loader](codes/fca.r#L31) · [Python loader](codes/fca.py#L10)

### 2d. Unify metric calculation and export

- [ ] Use one implementation of the metrics in the script and the active notebook. Have the R entry point export a labeled table for all six contexts. Include the input version, dimensions, concept count, density, evidence coverage, and both entropies. If the manuscript reports height and width, export those too and specify whether height counts nodes or edges. [R metric functions](codes/fca.r#L84) · [Current R outputs](codes/fca.r#L170)

## 3. Validate results and revise the writeup

### 3a. Validate attribute entropy

- [x] Check the regenerated attribute entropies against the current stored-matrix values: oxygen **4.664**, phlogiston **3.797**, guilt **2.551**, and innocence **3.022** bits. Add a check that the sum stays between zero and the number of columns. The saved oxygen value of 7.40 exceeds the six-bit maximum. Label any values from the source-derived matrices with their encoding. [Entropy function](codes/fca.r#L84) · [Saved oxygen value](Writeup/fca.ipynb#L461)

### 3b. Report both Peyer comparisons

- [x] Report Peyer on both the 17 shared evidence rows and the full contexts that include account-specific hypothesis rows. With the stored inputs, evidence coverage is **11/17 for guilt** and **14/17 for innocence**. Density is **0.070 vs. 0.064** in the full contexts and **0.081 vs. 0.092** on the shared rows. Replace “very close in all metrics” with the observed values and the direction of each comparison. If comparing to ECHO, state that Thagard reported greater overall coherence for guilt. [Notebook interpretation](Writeup/fca.ipynb#L902) · [Thagard, `6.2](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)

### 3c. Define the lattice descriptors

- [x] Define what each descriptor measures. Report evidence coverage directly. The two toy inputs both cover 10/10 rows and yield 1 vs. 12 concepts, so revise the claim that more concepts imply more explained objects. Describe attribute entropy as a sum of marginal entropies, with the attribute count alongside it. Describe extent entropy as entropy of weights proportional to extent sizes, with overlapping memberships counted. Replace the claim that denser contexts always produce larger lattices with a description of the observed examples. [Metric discussion](FCA_paper/FCA_paper.tex#L159) · [Toy contexts](codes/fca.r#L72)

### 3d. State the limits of the FCA representation

- [x] State the representation limits in the manuscript or presentation. The incidence matrices encode hypothesis participation. Explain that separate and joint explanations can produce the same incidence row, and that the current FCA metrics omit contradictions. Present the historical cases as worked examples and the toy contexts as checks on the metrics. Keep comparisons descriptive, with evidence rows treated as parts of their respective cases. [Context definition](FCA_paper/FCA_paper.tex#L49) · [Thagard's original model](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)

### 3e. Complete the oxygen description and correct lattice labels

- [x] Fill in the missing oxygen-context description and use the same hypothesis and evidence IDs in the text, tables, and figures. Under the stated extent-inclusion order, label the full extent as the top and the minimum extent as the bottom in the writeups and lattice diagnostic. [Context description](FCA_paper/FCA_paper.tex#L63) · [Lattice interpretation](FCA_paper/FCA_paper.tex#L133) · [Diagnostic](codes/test_lattice.r#L46)

## 4. Fix relation utilities and add regression checks

The relation utility fixes can run alongside the FCA work. Finish 4e after the loader, entropy, and lattice-label changes so the regression checks can cover them.

### 4b. Validate relation targets

- [x] Require exactly one valid target when creating a `Relation` and resolve it directly to a zero-based column index. Check that empty and multiple targets produce clear errors. This prevents an empty target from writing to the final column. [Matrix construction](codes/relations.py#L51)

### 4a. Fix relation matrix display

- [x] Fix `printRelationMatrix()` so row and column selections are independent and both labels and values use the same original indices. Handle an empty relation. Check full and nonzero display with the built-in explanation and contradiction examples. [Printer](codes/relations.py#L66)

### 4c. Correct joint-explanation scoring

- [x] Bring `getScore()` into line with its documented credit distribution. Divide joint-explanation credit by the number of members so that adding a premise alone does not multiply the total credit. Check a singleton and a two-member explanation with the same target. Keep any new simplicity penalty outside this revision. [Scoring function](codes/relations.py#L128) · [Scoring rationale](code_document/document.tex#L145)

### 4d. Fix signed relation output

- [x] Make the signed relation printer handle pairs present with both signs explicitly, for example by raising a clear error if the output format requires one sign. Sort subset members for stable output across runs. In nonzero mode, emit recorded pairs directly and use that mode for the built-in example, which otherwise visits more than 20 million pairs. [Signed relation printer](codes/updated_relations.py#L53)

### 4e. Turn diagnostics into regression checks

- [x] Turn the existing R print-only diagnostics into checks for concept counts, extents, and cover edges. Add small regression checks for the BOM loader, entropy bound, relation indexing, and scoring. Record the command that runs these checks in the README. [Context diagnostic](codes/test_fca.r) · [Lattice diagnostic](codes/test_lattice.r)

## 5. Regenerate and verify the release

### 2e. Rerun the notebook and regenerate outputs

- [ ] Run the active notebook from a clean kernel and regenerate the presentation outputs from that run. Fix the stale attribute-entropy values and the saved Downloads-path error in the material shown to readers. Identify the early notebook and older exports as historical snapshots if retained. Fix the slide-practice heading that introduces Peyer above a cell that loads oxygen and phlogiston. [Active notebook](Writeup/fca.ipynb#L461) · [Early notebook](codes/FCA_writeup/fca.ipynb#L96) · [Slide notebook](codes/slide_practice.ipynb#L24)

### 2f. Align manuscript figures with the analysis

- [ ] Point the manuscript at the figures generated from the same input version as its tables. Document which command builds the figures and report, and label retained historical PDFs as such. Check the printed tables and plotted lattice labels against the generated outputs. [Figure renderer](codes/fca.py#L32) · [Manuscript figures](FCA_paper/FCA_paper.tex#L122)

### 2a (verification). Verify the README commands from a fresh checkout

- [ ] Verify from a fresh checkout that the documented commands reproduce the analysis tables, figures, and manuscript.

The checklist is complete when a fresh checkout can produce the same tables and figures, the presentation quotes those outputs, and a reader can trace each reported value to its input encoding.
